"""Tests for CSV and TSV systems table loading."""

from __future__ import annotations

from pathlib import Path

import pytest

from molsemble.config import ConfigError, load_systems_table, loads_systems_table

VALID_SYSTEMS_CSV = """entry_id,system_id,smiles,charge,multiplicity,label,note
water,water_neutral,O,0,1,water,small
ethanol,ethanol_neutral,CCO,0,1,ethanol,alcohol
"""


def test_load_valid_systems_csv() -> None:
    """Valid systems CSV should load into entry and system records."""
    table = loads_systems_table(VALID_SYSTEMS_CSV)

    assert [entry.entry_id for entry in table.entries] == ['water', 'ethanol']
    assert table.entries[0].label == 'water'
    assert table.systems[0].system_id == 'water_neutral'
    assert table.systems[0].representation == 'O'
    assert table.systems[0].representation_type == 'smiles'
    assert table.systems[0].charge == 0
    assert table.systems[0].multiplicity == 1
    assert table.systems[0].metadata == {
        'input_columns': {
            'label': 'water',
            'note': 'small',
        }
    }


def test_load_valid_systems_tsv_from_path(tmp_path: Path) -> None:
    """TSV files should be inferred from file suffix."""
    path = tmp_path / 'systems.tsv'
    path.write_text(
        'entry_id\tsystem_id\tsmiles\tcharge\tmultiplicity\n'
        'water\twater_neutral\tO\t0\t1\n',
        encoding='utf-8',
    )

    table = load_systems_table(path)

    assert table.source_path == str(path)
    assert table.systems[0].system_id == 'water_neutral'


def test_repeated_entry_id_is_allowed() -> None:
    """One entry may define several systems."""
    table = loads_systems_table(
        """entry_id,system_id,smiles,charge,multiplicity,label
water,water_neutral,O,0,1,water
water,water_cation,[OH3+],1,1,water
"""
    )

    assert len(table.entries) == 1
    assert len(table.systems) == 2
    assert table.systems[1].entry_id == 'water'


def test_missing_required_columns_are_rejected() -> None:
    """Systems tables should contain all alpha-required columns."""
    with pytest.raises(ConfigError, match='missing required columns'):
        loads_systems_table('entry_id,system_id,smiles\nwater,water,O\n')


def test_duplicate_system_id_is_rejected() -> None:
    """System identifiers should be unique within a table."""
    with pytest.raises(ConfigError, match='duplicate system_id'):
        loads_systems_table(
            """entry_id,system_id,smiles,charge,multiplicity
water,sys,O,0,1
ethanol,sys,CCO,0,1
"""
        )


def test_invalid_charge_is_rejected() -> None:
    """Charge should parse as an integer."""
    with pytest.raises(ConfigError, match='invalid integer value'):
        loads_systems_table(
            """entry_id,system_id,smiles,charge,multiplicity
water,water,O,neutral,1
"""
        )


def test_invalid_multiplicity_is_rejected() -> None:
    """Multiplicity should be positive."""
    with pytest.raises(ConfigError, match='invalid system'):
        loads_systems_table(
            """entry_id,system_id,smiles,charge,multiplicity
water,water,O,0,0
"""
        )


def test_missing_smiles_is_rejected() -> None:
    """SMILES is a required representation string in alpha tables."""
    with pytest.raises(ConfigError, match='missing SMILES'):
        loads_systems_table(
            """entry_id,system_id,smiles,charge,multiplicity
water,water,,0,1
"""
        )


def test_conflicting_entry_labels_are_rejected() -> None:
    """Repeated entries should not use conflicting labels."""
    with pytest.raises(ConfigError, match='conflicting label'):
        loads_systems_table(
            """entry_id,system_id,smiles,charge,multiplicity,label
water,water_1,O,0,1,water
water,water_2,O,0,1,other
"""
        )


def test_smiles_are_not_chemically_parsed() -> None:
    """The generic config loader should not validate SMILES chemistry."""
    table = loads_systems_table(
        """entry_id,system_id,smiles,charge,multiplicity
bad,bad_system,not a valid smiles,0,1
"""
    )

    assert table.systems[0].representation == 'not a valid smiles'


def test_empty_table_is_rejected() -> None:
    """A table with only headers should be rejected."""
    with pytest.raises(ConfigError, match='contains no data rows'):
        loads_systems_table('entry_id,system_id,smiles,charge,multiplicity\n')
