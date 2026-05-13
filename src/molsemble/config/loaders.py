"""Loaders for user-authored molsemble workflow and systems inputs."""

from __future__ import annotations

import csv
import io
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from molsemble.config.errors import ConfigError
from molsemble.config.models import SystemsTable, WorkflowConfig
from molsemble.core.models import EntryRecord, SystemRecord

REQUIRED_SYSTEM_COLUMNS = frozenset(
    {
        'entry_id',
        'system_id',
        'smiles',
        'charge',
        'multiplicity',
    }
)
TSV_SUFFIXES = frozenset({'.tsv', '.tab'})


def load_workflow_config(path: str | Path) -> WorkflowConfig:
    """Load a workflow config from a YAML file.

    Args:
        path: Path to a workflow YAML file.

    Returns:
        Validated workflow config.

    Raises:
        ConfigError: If the file cannot be read or contains invalid config.
    """
    config_path = Path(path)
    try:
        source = config_path.read_text(encoding='utf-8')
    except OSError as exc:
        raise ConfigError(f'cannot read workflow config: {config_path}') from exc
    return loads_workflow_config(source, source_path=config_path)


def loads_workflow_config(
    source: str,
    *,
    source_path: str | Path | None = None,
) -> WorkflowConfig:
    """Load a workflow config from YAML text.

    Args:
        source: YAML source text.
        source_path: Optional source path for diagnostics.

    Returns:
        Validated workflow config.

    Raises:
        ConfigError: If the YAML source is invalid or does not match the config
            schema.
    """
    source_name = _source_name(source_path)
    try:
        data = yaml.safe_load(source)
    except yaml.YAMLError as exc:
        raise ConfigError(f'invalid YAML workflow config: {source_name}') from exc
    if not isinstance(data, Mapping):
        raise ConfigError(f'workflow config root must be a mapping: {source_name}')
    try:
        return WorkflowConfig.model_validate(dict(data))
    except ValidationError as exc:
        raise ConfigError(f'invalid workflow config: {source_name}: {exc}') from exc


def load_systems_table(
    path: str | Path,
    *,
    delimiter: str | None = None,
) -> SystemsTable:
    """Load systems from a CSV or TSV table.

    Args:
        path: Path to a CSV or TSV systems table.
        delimiter: Optional delimiter override. If omitted, TSV is inferred from
            `.tsv` and `.tab` suffixes; comma is used otherwise.

    Returns:
        Loaded systems-table records.

    Raises:
        ConfigError: If the file cannot be read or contains invalid systems
            data.
    """
    table_path = Path(path)
    try:
        source = table_path.read_text(encoding='utf-8')
    except OSError as exc:
        raise ConfigError(f'cannot read systems table: {table_path}') from exc
    table_delimiter = (
        delimiter if delimiter is not None else _infer_delimiter(table_path)
    )
    return loads_systems_table(
        source,
        delimiter=table_delimiter,
        source_path=table_path,
    )


def loads_systems_table(
    source: str,
    *,
    delimiter: str = ',',
    source_path: str | Path | None = None,
) -> SystemsTable:
    """Load systems from CSV or TSV text.

    Args:
        source: Table source text.
        delimiter: CSV delimiter.
        source_path: Optional source path for diagnostics.

    Returns:
        Loaded systems-table records.

    Raises:
        ConfigError: If the table is malformed or contains invalid systems
            data.
    """
    source_name = _source_name(source_path)
    try:
        reader = csv.DictReader(io.StringIO(source), delimiter=delimiter)
    except csv.Error as exc:
        raise ConfigError(f'invalid systems table: {source_name}') from exc

    fieldnames = _normalize_fieldnames(reader.fieldnames, source_name=source_name)
    reader.fieldnames = fieldnames
    _validate_required_columns(fieldnames, source_name=source_name)

    extra_columns = tuple(
        name for name in fieldnames if name not in REQUIRED_SYSTEM_COLUMNS
    )
    entries_by_id: dict[str, EntryRecord] = {}
    systems: list[SystemRecord] = []
    seen_system_ids: set[str] = set()

    try:
        for row_index, row in enumerate(reader, start=2):
            normalized_row = _normalize_row(row, fieldnames=fieldnames)
            if _is_empty_row(normalized_row):
                continue
            entry = _entry_from_row(
                normalized_row,
                entries_by_id=entries_by_id,
                row_index=row_index,
                source_name=source_name,
            )
            entries_by_id[entry.entry_id] = entry
            system = _system_from_row(
                normalized_row,
                extra_columns=extra_columns,
                row_index=row_index,
                source_name=source_name,
            )
            if system.system_id in seen_system_ids:
                raise ConfigError(
                    'duplicate system_id value '
                    f'{system.system_id!r} at row {row_index}: {source_name}'
                )
            seen_system_ids.add(system.system_id)
            systems.append(system)
    except csv.Error as exc:
        raise ConfigError(f'invalid systems table: {source_name}') from exc

    if not systems:
        raise ConfigError(f'systems table contains no data rows: {source_name}')

    return SystemsTable.from_records(
        entries=tuple(entries_by_id.values()),
        systems=tuple(systems),
        source_path=source_path,
    )


def _source_name(source_path: str | Path | None) -> str:
    """Return a diagnostic source name."""
    if source_path is None:
        return '<string>'
    return str(source_path)


def _infer_delimiter(path: Path) -> str:
    """Infer table delimiter from file suffix."""
    if path.suffix.lower() in TSV_SUFFIXES:
        return '\t'
    return ','


def _normalize_fieldnames(
    fieldnames: list[str] | None,
    *,
    source_name: str,
) -> list[str]:
    """Normalize and validate table header names."""
    if fieldnames is None:
        raise ConfigError(f'systems table is missing a header row: {source_name}')
    normalized = [name.strip() for name in fieldnames]
    if any(not name for name in normalized):
        raise ConfigError(f'systems table contains an empty column name: {source_name}')
    duplicate_headers = sorted(
        name for name in set(normalized) if normalized.count(name) > 1
    )
    if duplicate_headers:
        joined_headers = ', '.join(duplicate_headers)
        raise ConfigError(
            f'duplicate systems table columns: {joined_headers}: {source_name}'
        )
    return normalized


def _validate_required_columns(
    fieldnames: list[str],
    *,
    source_name: str,
) -> None:
    """Validate that required systems-table columns are present."""
    missing = sorted(REQUIRED_SYSTEM_COLUMNS - set(fieldnames))
    if missing:
        joined_columns = ', '.join(missing)
        raise ConfigError(
            f'systems table is missing required columns: '
            f'{joined_columns}: {source_name}'
        )


def _normalize_row(row: dict[str, Any], *, fieldnames: list[str]) -> dict[str, str]:
    """Normalize one CSV row to stripped string values."""
    return {
        fieldname: '' if row.get(fieldname) is None else str(row[fieldname]).strip()
        for fieldname in fieldnames
    }


def _is_empty_row(row: dict[str, str]) -> bool:
    """Return whether a normalized row contains no values."""
    return all(not value for value in row.values())


def _entry_from_row(
    row: dict[str, str],
    *,
    entries_by_id: dict[str, EntryRecord],
    row_index: int,
    source_name: str,
) -> EntryRecord:
    """Build or validate an entry record from one systems-table row."""
    entry_id = row['entry_id']
    label = row.get('label') or None
    if entry_id in entries_by_id:
        entry = entries_by_id[entry_id]
        if label is not None and entry.label not in {None, label}:
            raise ConfigError(
                'conflicting label values for entry_id '
                f'{entry_id!r} at row {row_index}: {source_name}'
            )
        if entry.label is None and label is not None:
            return EntryRecord(entry_id=entry.entry_id, label=label)
        return entry
    try:
        return EntryRecord(entry_id=entry_id, label=label)
    except ValidationError as exc:
        raise ConfigError(
            f'invalid entry at row {row_index}: {source_name}: {exc}'
        ) from exc


def _system_from_row(
    row: dict[str, str],
    *,
    extra_columns: tuple[str, ...],
    row_index: int,
    source_name: str,
) -> SystemRecord:
    """Build a system record from one systems-table row."""
    smiles = row['smiles']
    if not smiles:
        raise ConfigError(f'missing SMILES at row {row_index}: {source_name}')
    metadata = _system_metadata(row, extra_columns=extra_columns)
    try:
        return SystemRecord(
            entry_id=row['entry_id'],
            system_id=row['system_id'],
            charge=_parse_int(
                row['charge'],
                column='charge',
                row_index=row_index,
                source_name=source_name,
            ),
            multiplicity=_parse_int(
                row['multiplicity'],
                column='multiplicity',
                row_index=row_index,
                source_name=source_name,
            ),
            representation=smiles,
            representation_type='smiles',
            metadata=metadata,
        )
    except ValidationError as exc:
        raise ConfigError(
            f'invalid system at row {row_index}: {source_name}: {exc}'
        ) from exc


def _system_metadata(
    row: dict[str, str],
    *,
    extra_columns: tuple[str, ...],
) -> dict[str, Any]:
    """Build system metadata from non-schema table columns."""
    if not extra_columns:
        return {}
    return {
        'input_columns': {
            column: row[column]
            for column in extra_columns
        }
    }


def _parse_int(
    value: str,
    *,
    column: str,
    row_index: int,
    source_name: str,
) -> int:
    """Parse an integer table field with user-facing diagnostics."""
    try:
        return int(value)
    except ValueError as exc:
        raise ConfigError(
            f'invalid integer value for {column!r} '
            f'at row {row_index}: {source_name}: {value!r}'
        ) from exc


__all__ = [
    'REQUIRED_SYSTEM_COLUMNS',
    'load_systems_table',
    'load_workflow_config',
    'loads_systems_table',
    'loads_workflow_config',
]
