"""Tests for the filesystem RunStore facade."""

from __future__ import annotations

import pytest

from molsemble.core.models import (
    EntryRecord,
    StageRecord,
    SystemRecord,
    WorkflowRecord,
)
from molsemble.core.products import ProductType
from molsemble.storage import (
    RUN_MANIFEST_FILENAME,
    STATUS_MANIFEST_FILENAME,
    WORKFLOW_MANIFEST_FILENAME,
    RegistryName,
    RunStore,
    StorageError,
)


def _workflow_record() -> WorkflowRecord:
    """Return a minimal workflow record for storage tests."""
    return WorkflowRecord(workflow_id='workflow_001', name='demo')


def _stage_records() -> tuple[StageRecord, ...]:
    """Return minimal stage records for storage tests."""
    return (
        StageRecord(
            stage_id='stage_001',
            workflow_id='workflow_001',
            index=0,
            kind='conformer_generation',
            backend='fake',
            operation='generate',
            produces=(ProductType.GEOMETRY,),
        ),
    )


def _entry_records() -> tuple[EntryRecord, ...]:
    """Return minimal entry records for storage tests."""
    return (EntryRecord(entry_id='entry_000001', label='water'),)


def _system_records() -> tuple[SystemRecord, ...]:
    """Return minimal system records for storage tests."""
    return (
        SystemRecord(
            entry_id='entry_000001',
            system_id='system_000001',
            charge=0,
            multiplicity=1,
            representation='O',
            representation_type='smiles',
        ),
    )


def test_run_store_create_writes_top_level_manifests_and_registries(tmp_path):
    """RunStore.create should initialize manifests and JSONL registries."""
    store = RunStore.create(
        tmp_path / 'run-001',
        run_id='run_001',
        workflow_record=_workflow_record(),
        stage_records=_stage_records(),
        entry_records=_entry_records(),
        system_records=_system_records(),
    )

    assert store.manifest_path(RUN_MANIFEST_FILENAME).is_file()
    assert store.manifest_path(WORKFLOW_MANIFEST_FILENAME).is_file()
    assert store.manifest_path(STATUS_MANIFEST_FILENAME).is_file()
    for registry_name in RegistryName:
        assert store.registry_path(registry_name).is_file()

    run_manifest = store.read_run_manifest()
    workflow_manifest = store.read_workflow_manifest()
    status_manifest = store.read_status_manifest()

    assert run_manifest.run_id == 'run_001'
    assert run_manifest.workflow_id == 'workflow_001'
    assert workflow_manifest.workflow_record == _workflow_record()
    assert workflow_manifest.stage_records == _stage_records()
    assert status_manifest.registry_counts['entries'] == 1
    assert status_manifest.registry_counts['systems'] == 1
    assert status_manifest.registry_counts['stages'] == 1
    assert store.registry_counts()['entries'] == 1


def test_run_store_open_validates_existing_run_directory(tmp_path):
    """RunStore.open should accept directories created by RunStore.create."""
    created = RunStore.create(
        tmp_path / 'run-001',
        run_id='run_001',
        workflow_record=_workflow_record(),
        stage_records=_stage_records(),
        entry_records=_entry_records(),
        system_records=_system_records(),
    )

    opened = RunStore.open(created.path)

    assert opened.path == created.path
    assert opened.read_run_manifest().run_id == 'run_001'


def test_run_store_read_and_write_named_registry(tmp_path):
    """RunStore should read and write named registries."""
    store = RunStore.create(
        tmp_path / 'run-001',
        run_id='run_001',
        workflow_record=_workflow_record(),
    )
    entries = _entry_records()

    store.write_registry(RegistryName.ENTRIES, entries)

    assert store.read_registry(RegistryName.ENTRIES) == entries


def test_run_store_rejects_non_empty_directory(tmp_path):
    """RunStore.create should not overwrite existing content."""
    run_path = tmp_path / 'run-001'
    run_path.mkdir()
    (run_path / 'existing.txt').write_text('do not overwrite', encoding='utf-8')

    with pytest.raises(StorageError, match='not empty'):
        RunStore.create(
            run_path,
            run_id='run_001',
            workflow_record=_workflow_record(),
        )


def test_run_store_open_rejects_missing_run_directory(tmp_path):
    """RunStore.open should reject absent directories."""
    with pytest.raises(StorageError, match='does not exist'):
        RunStore.open(tmp_path / 'missing')


def test_run_store_open_rejects_malformed_manifest(tmp_path):
    """RunStore.open should reject invalid top-level manifests."""
    store = RunStore.create(
        tmp_path / 'run-001',
        run_id='run_001',
        workflow_record=_workflow_record(),
    )
    store.manifest_path(RUN_MANIFEST_FILENAME).write_text(
        '{not valid json}',
        encoding='utf-8',
    )

    with pytest.raises(StorageError, match='invalid JSON manifest'):
        RunStore.open(store.path)




def test_run_store_open_rejects_missing_registry_file(tmp_path):
    """RunStore.open should reject runs missing expected registry files."""
    store = RunStore.create(
        tmp_path / 'run-001',
        run_id='run_001',
        workflow_record=_workflow_record(),
    )
    store.registry_path(RegistryName.ENTRIES).unlink()

    with pytest.raises(StorageError, match='missing registry file'):
        RunStore.open(store.path)


def test_run_store_rejects_duplicate_initial_registry_ids(tmp_path):
    """RunStore.create should validate initial registry ID uniqueness."""
    entries = (
        EntryRecord(entry_id='entry_000001'),
        EntryRecord(entry_id='entry_000001'),
    )

    with pytest.raises(StorageError, match='duplicate registry IDs'):
        RunStore.create(
            tmp_path / 'run-001',
            run_id='run_001',
            workflow_record=_workflow_record(),
            entry_records=entries,
        )


def test_run_store_rejects_systems_referencing_missing_entries(tmp_path):
    """Initial systems should reference entries present in the run store."""
    systems = (
        SystemRecord(
            entry_id='missing_entry',
            system_id='system_000001',
            charge=0,
            multiplicity=1,
        ),
    )

    with pytest.raises(StorageError, match='unknown entries'):
        RunStore.create(
            tmp_path / 'run-001',
            run_id='run_001',
            workflow_record=_workflow_record(),
            system_records=systems,
        )
