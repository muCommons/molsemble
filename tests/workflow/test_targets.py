"""Tests for traversal-neutral workflow target catalogs."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from molsemble.core.models import ConformerRecord, EntryRecord, SystemRecord
from molsemble.core.products import ProductScope
from molsemble.workflow.errors import WorkflowPlanningError
from molsemble.workflow.targets import (
    ExecutionTarget,
    TargetCatalog,
    build_target_catalog,
)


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
    conformer_id: str = 'entry_001_system_001_conf_0001',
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


def test_build_target_catalog_creates_entry_and_system_targets() -> None:
    """Catalog builder should create entry and system execution targets."""
    catalog = build_target_catalog((_entry(),), (_system(),))

    assert [target.scope for target in catalog.targets] == [
        ProductScope.ENTRY,
        ProductScope.SYSTEM,
    ]

    entry_target = catalog.targets[0]
    assert entry_target.target_id == 'entry_001'
    assert entry_target.entry_id == 'entry_001'
    assert entry_target.system_id is None
    assert entry_target.conformer_id is None

    system_target = catalog.targets[1]
    assert system_target.target_id == 'system_001'
    assert system_target.entry_id == 'entry_001'
    assert system_target.system_id == 'system_001'
    assert system_target.conformer_id is None


def test_build_target_catalog_creates_conformer_targets() -> None:
    """Catalog builder should create conformer targets with parent context."""
    conformer = _conformer()
    catalog = build_target_catalog((_entry(),), (_system(),), (conformer,))

    conformer_target = catalog.targets_for_scope(ProductScope.CONFORMER)[0]
    assert conformer_target.scope is ProductScope.CONFORMER
    assert conformer_target.target_id == conformer.conformer_id
    assert conformer_target.entry_id == 'entry_001'
    assert conformer_target.system_id == 'system_001'
    assert conformer_target.conformer_id == conformer.conformer_id


def test_build_target_catalog_resolves_conformer_entry_from_parent_system() -> None:
    """Conformer targets should inherit missing entry_id from parent system."""
    conformer = _conformer(entry_id=None)
    catalog = build_target_catalog((_entry(),), (_system(),), (conformer,))

    conformer_target = catalog.targets_for_scope('conformer')[0]
    assert conformer_target.entry_id == 'entry_001'


def test_build_target_catalog_accepts_matching_conformer_entry_id() -> None:
    """Explicit matching conformer entry_id should be accepted."""
    conformer = _conformer(entry_id='entry_001')
    catalog = build_target_catalog((_entry(),), (_system(),), (conformer,))

    assert catalog.targets_for_scope(ProductScope.CONFORMER)[0].entry_id == 'entry_001'


def test_build_target_catalog_rejects_duplicate_entry_ids() -> None:
    """Entry identifiers should be unique."""
    with pytest.raises(WorkflowPlanningError, match='duplicate entry_id'):
        build_target_catalog((_entry(), _entry()), ())


def test_build_target_catalog_rejects_duplicate_system_ids() -> None:
    """System identifiers should be unique."""
    with pytest.raises(WorkflowPlanningError, match='duplicate system_id'):
        build_target_catalog((_entry(),), (_system(), _system()))


def test_build_target_catalog_rejects_duplicate_conformer_ids() -> None:
    """Conformer identifiers should be unique."""
    conformer = _conformer()
    with pytest.raises(WorkflowPlanningError, match='duplicate conformer_id'):
        build_target_catalog((_entry(),), (_system(),), (conformer, conformer))


def test_build_target_catalog_rejects_system_with_missing_entry() -> None:
    """Systems should reference existing entries."""
    with pytest.raises(WorkflowPlanningError, match='missing entry'):
        build_target_catalog((), (_system(),))


def test_build_target_catalog_rejects_conformer_with_missing_system() -> None:
    """Conformers should reference existing systems."""
    with pytest.raises(WorkflowPlanningError, match='missing system'):
        build_target_catalog((_entry(),), (), (_conformer(),))


def test_build_target_catalog_rejects_conformer_entry_mismatch() -> None:
    """Conformer entry_id should match the parent system entry_id."""
    conformer = _conformer(entry_id='entry_other')

    with pytest.raises(WorkflowPlanningError, match='does not match'):
        build_target_catalog((_entry(),), (_system(),), (conformer,))


def test_target_catalog_filters_targets_by_scope_entry_and_system() -> None:
    """TargetCatalog should support traversal-neutral grouping queries."""
    entry_1 = _entry('entry_001')
    entry_2 = _entry('entry_002')
    system_1 = _system('system_001', entry_id='entry_001')
    system_2 = _system('system_002', entry_id='entry_002')
    conformer_1 = _conformer(
        'entry_001_system_001_conf_0001',
        system_id='system_001',
    )
    conformer_2 = _conformer(
        'entry_002_system_002_conf_0001',
        system_id='system_002',
    )

    catalog = build_target_catalog(
        (entry_1, entry_2),
        (system_1, system_2),
        (conformer_1, conformer_2),
    )

    assert [target.target_id for target in catalog.targets_for_scope('system')] == [
        'system_001',
        'system_002',
    ]
    assert [target.target_id for target in catalog.targets_for_entry('entry_001')] == [
        'entry_001',
        'system_001',
        'entry_001_system_001_conf_0001',
    ]
    system_2_targets = catalog.targets_for_system('system_002')
    assert [target.target_id for target in system_2_targets] == [
        'system_002',
        'entry_002_system_002_conf_0001',
    ]


def test_target_catalog_rejects_unsupported_scope_query() -> None:
    """Catalog scope queries should reject unsupported target scopes."""
    catalog = build_target_catalog((_entry(),), (_system(),))

    with pytest.raises(WorkflowPlanningError, match='does not support'):
        catalog.targets_for_scope(ProductScope.JOB)


def test_target_catalog_rejects_unknown_scope_query() -> None:
    """Catalog scope queries should reject unknown scope strings."""
    catalog = build_target_catalog((_entry(),), (_system(),))

    with pytest.raises(WorkflowPlanningError, match='unknown target scope'):
        catalog.targets_for_scope('molecule')


def test_execution_target_rejects_unsupported_scope() -> None:
    """ExecutionTarget should reject scopes outside entry/system/conformer."""
    with pytest.raises(ValidationError, match='entry, system, and conformer'):
        ExecutionTarget(
            scope=ProductScope.JOB,
            target_id='job_001',
        )


def test_execution_target_validates_scope_context() -> None:
    """ExecutionTarget should validate scope-specific identifier context."""
    with pytest.raises(ValidationError, match='entry_id equal to target_id'):
        ExecutionTarget(
            scope=ProductScope.ENTRY,
            target_id='entry_001',
            entry_id='entry_other',
        )

    with pytest.raises(ValidationError, match='system target must define entry_id'):
        ExecutionTarget(
            scope=ProductScope.SYSTEM,
            target_id='system_001',
            system_id='system_001',
        )

    with pytest.raises(ValidationError, match='conformer target must define'):
        ExecutionTarget(
            scope=ProductScope.CONFORMER,
            target_id='conf_001',
            conformer_id='conf_001',
        )


def test_target_catalog_rejects_duplicate_target_identity_pairs() -> None:
    """TargetCatalog should reject duplicate scope/target_id pairs."""
    target = ExecutionTarget(
        scope=ProductScope.ENTRY,
        target_id='entry_001',
        entry_id='entry_001',
    )

    with pytest.raises(ValidationError, match='duplicate execution targets'):
        TargetCatalog(targets=(target, target))


def test_target_models_are_frozen() -> None:
    """Target models should be immutable data containers."""
    target = ExecutionTarget(
        scope=ProductScope.ENTRY,
        target_id='entry_001',
        entry_id='entry_001',
    )
    catalog = TargetCatalog(targets=(target,))

    with pytest.raises(ValidationError):
        target.target_id = 'entry_other'  # type: ignore[misc]
    with pytest.raises(ValidationError):
        catalog.targets = ()  # type: ignore[misc]
