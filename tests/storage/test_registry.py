"""Tests for JSONL registry helpers."""

from __future__ import annotations

import pytest

from molsemble.core.models import EntryRecord, SystemRecord
from molsemble.storage.errors import StorageError
from molsemble.storage.registry import (
    RegistryName,
    read_registry_records,
    registry_filename,
    registry_id_field,
    registry_model,
    write_registry_records,
)


def test_registry_filename_uses_jsonl_suffix():
    """Registry filenames should use the accepted JSONL convention."""
    assert registry_filename(RegistryName.ENTRIES) == 'entries.jsonl'
    assert registry_filename('systems') == 'systems.jsonl'


def test_registry_model_returns_expected_record_model():
    """Registry names should map to their record classes."""
    assert registry_model(RegistryName.ENTRIES) is EntryRecord
    assert registry_model('systems') is SystemRecord


def test_registry_id_field_returns_primary_id_field():
    """Registry names should map to their primary ID fields."""
    assert registry_id_field(RegistryName.ENTRIES) == 'entry_id'
    assert registry_id_field('systems') == 'system_id'


def test_write_and_read_registry_records_round_trip(tmp_path):
    """JSONL registry helpers should round-trip validated records."""
    records = (
        EntryRecord(entry_id='entry_000001', label='water'),
        EntryRecord(entry_id='entry_000002', label='ethanol'),
    )
    path = tmp_path / 'entries.jsonl'

    write_registry_records(path, records, record_type=EntryRecord)
    loaded = read_registry_records(path, record_type=EntryRecord)

    assert loaded == records


def test_write_registry_rejects_wrong_record_type(tmp_path):
    """Registry writers should reject records from another registry."""
    records = (
        SystemRecord(
            entry_id='entry_000001',
            system_id='system_000001',
            charge=0,
            multiplicity=1,
        ),
    )

    with pytest.raises(StorageError, match='expected EntryRecord'):
        write_registry_records(
            tmp_path / 'entries.jsonl',
            records,
            record_type=EntryRecord,
        )


def test_read_registry_rejects_invalid_jsonl(tmp_path):
    """Registry readers should reject malformed JSONL."""
    path = tmp_path / 'entries.jsonl'
    path.write_text('{not valid json}\n', encoding='utf-8')

    with pytest.raises(StorageError, match='invalid JSON'):
        read_registry_records(path, record_type=EntryRecord)



def test_write_registry_rejects_duplicate_ids(tmp_path):
    """Registry writers should reject duplicate record IDs when requested."""
    records = (
        EntryRecord(entry_id='entry_000001'),
        EntryRecord(entry_id='entry_000001'),
    )

    with pytest.raises(StorageError, match='duplicate registry IDs'):
        write_registry_records(
            tmp_path / 'entries.jsonl',
            records,
            record_type=EntryRecord,
            id_field='entry_id',
        )
