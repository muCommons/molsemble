"""Tests for backend operation registry."""

from __future__ import annotations

import pytest

from molsemble.backends import (
    BackendOperation,
    BackendOperationRegistry,
    BackendRegistryError,
    OutputMultiplicity,
    ProductOutputSpec,
)
from molsemble.core.models import StageRecord
from molsemble.core.products import ProductScope, ProductType
from molsemble.workflow import StageKind


def _operation() -> BackendOperation:
    """Return a minimal fake optimization operation contract."""
    return BackendOperation(
        backend='fake',
        operation='optimize',
        stage_kind=StageKind.GEOMETRY_OPTIMIZATION,
        target_scope=ProductScope.CONFORMER,
        consumes=(ProductType.GEOMETRY,),
        outputs=(
            ProductOutputSpec(
                product_type=ProductType.GEOMETRY,
                scope=ProductScope.CONFORMER,
                multiplicity=OutputMultiplicity.ONE,
            ),
            ProductOutputSpec(
                product_type=ProductType.ENERGY,
                scope=ProductScope.CONFORMER,
                multiplicity=OutputMultiplicity.ONE,
            ),
        ),
    )


def _stage(**overrides: object) -> StageRecord:
    """Return a stage record matching `_operation` by default."""
    values = {
        'stage_id': 'stage_001',
        'workflow_id': 'workflow_001',
        'index': 0,
        'kind': 'geometry_optimization',
        'backend': 'fake',
        'operation': 'optimize',
        'consumes': (ProductType.GEOMETRY,),
        'produces': (ProductType.GEOMETRY, ProductType.ENERGY),
    }
    values.update(overrides)
    return StageRecord(**values)


def test_registry_registers_and_returns_operations() -> None:
    """Backend registry should look up operations by backend and name."""
    operation = _operation()
    registry = BackendOperationRegistry((operation,))

    assert registry.get('fake', 'optimize') is operation
    assert registry.require('fake', 'optimize') is operation
    assert registry.operations() == (operation,)


def test_registry_rejects_duplicate_operations() -> None:
    """A backend.operation key should be registered only once."""
    operation = _operation()

    with pytest.raises(BackendRegistryError, match='duplicate backend operation'):
        BackendOperationRegistry((operation, operation))


def test_registry_require_rejects_unknown_operations() -> None:
    """Unknown operation lookup should raise a registry error."""
    registry = BackendOperationRegistry()

    with pytest.raises(BackendRegistryError, match='unknown backend operation'):
        registry.require('fake', 'missing')


def test_registry_filters_by_stage_kind() -> None:
    """Registry should list operations implementing a StageKind."""
    operation = _operation()
    registry = BackendOperationRegistry((operation,))

    assert registry.operations_for_stage_kind('geometry_optimization') == (operation,)
    assert registry.operations_for_stage_kind(
        StageKind.CONFORMER_GENERATION,
    ) == ()


def test_registry_rejects_unknown_stage_kind_filter() -> None:
    """Filtering by an unknown StageKind should raise a registry error."""
    registry = BackendOperationRegistry()

    with pytest.raises(BackendRegistryError, match='unknown StageKind'):
        registry.operations_for_stage_kind('geometry_generation')


def test_registry_validates_stage_against_registered_operation() -> None:
    """Stage validation should return the matching operation contract."""
    operation = _operation()
    registry = BackendOperationRegistry((operation,))

    assert registry.validate_stage(_stage()) is operation


def test_registry_rejects_stage_kind_mismatch() -> None:
    """Stage validation should catch kind/backend/operation mismatches."""
    registry = BackendOperationRegistry((_operation(),))

    with pytest.raises(BackendRegistryError, match='does not match'):
        registry.validate_stage(_stage(kind='conformer_generation'))


def test_registry_rejects_declared_product_mismatch() -> None:
    """Stage validation should catch explicit product contract mismatches."""
    registry = BackendOperationRegistry((_operation(),))

    with pytest.raises(BackendRegistryError, match='produces'):
        registry.validate_stage(_stage(produces=(ProductType.ENERGY,)))


def test_registry_allows_unresolved_stage_products() -> None:
    """Empty stage product tuples may be filled by later workflow planning."""
    operation = _operation()
    registry = BackendOperationRegistry((operation,))

    assert registry.validate_stage(_stage(consumes=(), produces=())) is operation


def test_registry_rejects_stage_without_backend() -> None:
    """A stage must declare both backend and operation for registry validation."""
    registry = BackendOperationRegistry((_operation(),))

    with pytest.raises(BackendRegistryError, match='does not declare a backend'):
        registry.validate_stage(_stage(backend=None))


def test_registry_accepts_explicit_product_contracts_in_different_order() -> None:
    """Explicit product contracts should be compared as semantic sets."""
    registry = BackendOperationRegistry((_operation(),))
    stage = _stage(produces=(ProductType.ENERGY, ProductType.GEOMETRY))

    assert registry.validate_stage(stage) is registry.require('fake', 'optimize')


def test_registry_rejects_duplicate_explicit_product_contract_items() -> None:
    """Explicit product contracts should not hide duplicate products."""
    registry = BackendOperationRegistry((_operation(),))
    stage = _stage(
        produces=(ProductType.GEOMETRY, ProductType.GEOMETRY, ProductType.ENERGY)
    )

    with pytest.raises(BackendRegistryError, match='produces'):
        registry.validate_stage(stage)
