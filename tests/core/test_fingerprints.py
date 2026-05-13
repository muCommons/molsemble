"""Tests for deterministic fingerprint helpers."""

from __future__ import annotations

from molsemble.core import (
    EntryRecord,
    canonical_json,
    fingerprint_record,
    fingerprint_settings,
    stable_fingerprint,
)


def test_canonical_json_is_key_order_stable() -> None:
    """Canonical JSON should not depend on dictionary insertion order."""
    first = {'b': 2, 'a': {'y': 4, 'x': 3}}
    second = {'a': {'x': 3, 'y': 4}, 'b': 2}

    assert canonical_json(first) == canonical_json(second)
    assert stable_fingerprint(first) == stable_fingerprint(second)


def test_fingerprint_changes_with_meaningful_value() -> None:
    """Fingerprints should change when a value changes."""
    first = fingerprint_settings({'basis': 'def2-SVP', 'charge': 0})
    second = fingerprint_settings({'basis': 'def2-TZVP', 'charge': 0})

    assert first != second


def test_record_fingerprint_is_stable() -> None:
    """Pydantic records should be fingerprintable."""
    first = EntryRecord(entry_id='entry_000001', metadata={'b': 2, 'a': 1})
    second = EntryRecord(entry_id='entry_000001', metadata={'a': 1, 'b': 2})

    assert fingerprint_record(first) == fingerprint_record(second)
