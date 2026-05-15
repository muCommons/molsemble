"""Tests for target-aware product availability lookup."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from molsemble.core.models import (
    ConformerRecord,
    EntryRecord,
    ProductRecord,
    SystemRecord,
)
from molsemble.core.products import ProductScope, ProductType
from molsemble.core.statuses import ProductStatus
from molsemble.workflow.availability import (
    ProductAvailabilityIndex,
    build_product_availability_index,
)
from molsemble.workflow.errors import WorkflowPlanningError
from molsemble.workflow.targets import ExecutionTarget, build_target_catalog


def _entry(entry_id: str = 'entry_001') -> EntryRecord:
    """Return a test entry record."""
    return EntryRecord(entry_id=entry_id)


def _system(
    system_id: str = 'system_001',
    *,
    entry_id: str = 'entry_001',
) -> SystemRecord:
    """Return a test system record."""
    return SystemRecord(
        system_id=system_id,
        entry_id=entry_id,
        charge=0,
        multiplicity=1,
    )


def _conformer(
    conformer_id: str = 'conf_0001',
    *,
    system_id: str = 'system_001',
    entry_id: str | None = None,
) -> ConformerRecord:
    """Return a test conformer record."""
    return ConformerRecord(
        conformer_id=conformer_id,
        system_id=system_id,
        entry_id=entry_id,
    )


def _catalog():
    """Return a target catalog with entry, system, and conformer targets."""
    return build_target_catalog((_entry(),), (_system(),), (_conformer(),))


def _product(
    product_id: str = 'product_001',
    *,
    product_type: ProductType = ProductType.GEOMETRY,
    scope: ProductScope = ProductScope.CONFORMER,
    status: ProductStatus = ProductStatus.AVAILABLE,
    entry_id: str | None = 'entry_001',
    system_id: str | None = 'system_001',
    conformer_id: str | None = 'conf_0001',
    stage_id: str | None = 'stage_001',
) -> ProductRecord:
    """Return a test product record."""
    return ProductRecord(
        product_id=product_id,
        product_type=product_type,
        scope=scope,
        status=status,
        entry_id=entry_id,
        system_id=system_id,
        conformer_id=conformer_id,
        stage_id=stage_id,
    )


def test_availability_index_finds_available_products_for_target() -> None:
    """Index should return available products matching a target exactly."""
    catalog = _catalog()
    conformer_target = catalog.targets_for_scope(ProductScope.CONFORMER)[0]
    product = _product()

    index = build_product_availability_index((product,), catalog)

    assert index.available_products_for_target(conformer_target) == (product,)
    assert index.available_products_for_target(
        conformer_target,
        product_type=ProductType.GEOMETRY,
    ) == (product,)
    assert index.has_available_product(
        conformer_target,
        product_type='geometry',
    ) is True


def test_availability_index_preserves_product_order() -> None:
    """Lookup should preserve supplied product order for matching products."""
    catalog = _catalog()
    conformer_target = catalog.targets_for_scope(ProductScope.CONFORMER)[0]
    product_1 = _product('product_001', stage_id='stage_001')
    product_2 = _product('product_002', stage_id='stage_002')

    index = build_product_availability_index((product_1, product_2), catalog)

    assert index.available_products_for_target(conformer_target) == (
        product_1,
        product_2,
    )


def test_availability_index_filters_by_product_type_and_stage() -> None:
    """Lookup should support product type and producer stage filters."""
    catalog = _catalog()
    conformer_target = catalog.targets_for_scope('conformer')[0]
    geometry = _product('geometry_product', stage_id='stage_001')
    energy = _product(
        'energy_product',
        product_type=ProductType.ENERGY,
        stage_id='stage_002',
    )

    index = build_product_availability_index((geometry, energy), catalog)

    assert index.available_products_for_target(
        conformer_target,
        product_type='energy',
    ) == (energy,)
    assert index.available_products_for_target(
        conformer_target,
        producer_stage_id='stage_001',
    ) == (geometry,)
    assert index.available_products_for_target(
        conformer_target,
        product_type=ProductType.GEOMETRY,
        producer_stage_id='stage_002',
    ) == ()


def test_availability_index_ignores_unavailable_products() -> None:
    """Only available products should participate in availability lookup."""
    catalog = _catalog()
    conformer_target = catalog.targets_for_scope(ProductScope.CONFORMER)[0]
    unavailable_products = tuple(
        _product(f'product_{status.value}', status=status)
        for status in ProductStatus
        if status is not ProductStatus.AVAILABLE
    )

    index = build_product_availability_index(unavailable_products, catalog)

    assert index.available_products_for_target(conformer_target) == ()
    assert index.has_available_product(conformer_target) is False


def test_availability_index_uses_exact_target_scope_matching() -> None:
    """Products should not match ancestor or descendant target scopes."""
    catalog = _catalog()
    entry_target = catalog.targets_for_scope(ProductScope.ENTRY)[0]
    system_target = catalog.targets_for_scope(ProductScope.SYSTEM)[0]
    conformer_target = catalog.targets_for_scope(ProductScope.CONFORMER)[0]
    entry_product = _product(
        'entry_product',
        scope=ProductScope.ENTRY,
        entry_id='entry_001',
        system_id=None,
        conformer_id=None,
    )
    system_product = _product(
        'system_product',
        scope=ProductScope.SYSTEM,
        entry_id='entry_001',
        system_id='system_001',
        conformer_id=None,
    )
    conformer_product = _product('conformer_product')

    index = build_product_availability_index(
        (entry_product, system_product, conformer_product),
        catalog,
    )

    assert index.available_products_for_target(entry_target) == (entry_product,)
    assert index.available_products_for_target(system_target) == (system_product,)
    assert index.available_products_for_target(conformer_target) == (
        conformer_product,
    )


def test_availability_index_can_lookup_target_by_scope_and_id() -> None:
    """Lookup can resolve a target from catalog scope and identifier."""
    catalog = _catalog()
    product = _product()
    index = build_product_availability_index((product,), catalog)

    assert index.available_products_for_target_id(
        'conformer',
        'conf_0001',
        product_type='geometry',
    ) == (product,)


def test_availability_index_ignores_unsupported_product_scopes() -> None:
    """Job-scoped products should not participate in target-aware lookup."""
    catalog = _catalog()
    conformer_target = catalog.targets_for_scope(ProductScope.CONFORMER)[0]
    job_product = _product(
        'job_product',
        scope=ProductScope.JOB,
        entry_id=None,
        system_id=None,
        conformer_id=None,
    )

    index = build_product_availability_index((job_product,), catalog)

    assert index.available_products_for_target(conformer_target) == ()


def test_availability_index_rejects_duplicate_product_ids() -> None:
    """Product identifiers should be unique within the index."""
    product = _product()

    with pytest.raises(ValidationError, match='duplicate product_id'):
        build_product_availability_index((product, product), _catalog())


def test_availability_index_rejects_missing_target_context() -> None:
    """Available target-scoped products should include required context IDs."""
    product = _product(conformer_id=None)

    with pytest.raises(ValidationError, match='must define entry_id'):
        build_product_availability_index((product,), _catalog())


def test_availability_index_rejects_inconsistent_target_context() -> None:
    """Available product context should match the target catalog."""
    product = _product(system_id='system_other')

    with pytest.raises(ValidationError, match='context does not match'):
        build_product_availability_index((product,), _catalog())


def test_availability_index_rejects_unknown_filter_values() -> None:
    """Unknown target and product filters should fail explicitly."""
    catalog = _catalog()
    target = catalog.targets_for_scope(ProductScope.CONFORMER)[0]
    index = build_product_availability_index((_product(),), catalog)

    with pytest.raises(WorkflowPlanningError, match='unknown product type'):
        index.available_products_for_target(target, product_type='dipole')

    with pytest.raises(WorkflowPlanningError, match='does not support'):
        index.available_products_for_target_id(ProductScope.JOB, 'job_001')

    with pytest.raises(WorkflowPlanningError, match='not present'):
        index.available_products_for_target_id(ProductScope.CONFORMER, 'conf_other')


def test_availability_index_rejects_target_not_in_catalog() -> None:
    """Lookup should reject execution targets absent from the catalog."""
    target = ExecutionTarget(
        scope=ProductScope.CONFORMER,
        target_id='conf_other',
        entry_id='entry_001',
        system_id='system_001',
        conformer_id='conf_other',
    )
    index = build_product_availability_index((), _catalog())

    with pytest.raises(WorkflowPlanningError, match='not present'):
        index.available_products_for_target(target)


def test_availability_index_rejects_target_context_mismatch() -> None:
    """Lookup should reject target objects that disagree with the catalog."""
    target = ExecutionTarget(
        scope=ProductScope.CONFORMER,
        target_id='conf_0001',
        entry_id='entry_001',
        system_id='system_other',
        conformer_id='conf_0001',
    )
    index = build_product_availability_index((), _catalog())

    with pytest.raises(WorkflowPlanningError, match='context does not match'):
        index.available_products_for_target(target)


def test_availability_index_is_frozen() -> None:
    """Availability index should be an immutable data container."""
    index = build_product_availability_index((), _catalog())

    with pytest.raises(ValidationError):
        index.products = ()  # type: ignore[misc]

    assert isinstance(index, ProductAvailabilityIndex)
