"""JSONL registry helpers for run storage."""

from __future__ import annotations

import json
from enum import StrEnum
from pathlib import Path
from typing import TypeAlias

from pydantic import BaseModel, ValidationError

from molsemble.core.models import (
    ArtifactRecord,
    AttemptRecord,
    ConformerRecord,
    EntryRecord,
    JobRecord,
    ProductRecord,
    StageRecord,
    SystemRecord,
)
from molsemble.core.validation_records import ValidationRecord
from molsemble.storage.atomic import atomic_write_jsonl
from molsemble.storage.errors import StorageError

RegistryModel: TypeAlias = type[BaseModel]


class RegistryName(StrEnum):
    """Known JSONL registry names."""

    ENTRIES = 'entries'
    SYSTEMS = 'systems'
    CONFORMERS = 'conformers'
    STAGES = 'stages'
    JOBS = 'jobs'
    ATTEMPTS = 'attempts'
    PRODUCTS = 'products'
    ARTIFACTS = 'artifacts'
    VALIDATIONS = 'validations'


REGISTRY_MODELS: dict[RegistryName, RegistryModel] = {
    RegistryName.ENTRIES: EntryRecord,
    RegistryName.SYSTEMS: SystemRecord,
    RegistryName.CONFORMERS: ConformerRecord,
    RegistryName.STAGES: StageRecord,
    RegistryName.JOBS: JobRecord,
    RegistryName.ATTEMPTS: AttemptRecord,
    RegistryName.PRODUCTS: ProductRecord,
    RegistryName.ARTIFACTS: ArtifactRecord,
    RegistryName.VALIDATIONS: ValidationRecord,
}

REGISTRY_ID_FIELDS: dict[RegistryName, str] = {
    RegistryName.ENTRIES: 'entry_id',
    RegistryName.SYSTEMS: 'system_id',
    RegistryName.CONFORMERS: 'conformer_id',
    RegistryName.STAGES: 'stage_id',
    RegistryName.JOBS: 'job_id',
    RegistryName.ATTEMPTS: 'attempt_id',
    RegistryName.PRODUCTS: 'product_id',
    RegistryName.ARTIFACTS: 'artifact_id',
    RegistryName.VALIDATIONS: 'validation_id',
}


def registry_filename(name: RegistryName | str) -> str:
    """Return the JSONL filename for a registry name.

    Args:
        name: Registry name.

    Returns:
        Registry filename.

    Raises:
        ValueError: If the registry name is unknown.
    """
    registry_name = RegistryName(name)
    return f'{registry_name.value}.jsonl'


def registry_model(name: RegistryName | str) -> RegistryModel:
    """Return the record model class for a registry.

    Args:
        name: Registry name.

    Returns:
        Pydantic model class for records in the registry.

    Raises:
        ValueError: If the registry name is unknown.
    """
    return REGISTRY_MODELS[RegistryName(name)]


def registry_id_field(name: RegistryName | str) -> str:
    """Return the primary ID field for a registry.

    Args:
        name: Registry name.

    Returns:
        Name of the record ID field.

    Raises:
        ValueError: If the registry name is unknown.
    """
    return REGISTRY_ID_FIELDS[RegistryName(name)]


def validate_registry_records(
    records: tuple[BaseModel, ...] | list[BaseModel],
    *,
    record_type: RegistryModel,
    id_field: str | None = None,
) -> None:
    """Validate registry record type and optional ID uniqueness.

    Args:
        records: Records to validate.
        record_type: Required Pydantic model class for all records.
        id_field: Optional ID field that must be unique across records.

    Raises:
        StorageError: If a record has the wrong type, lacks the ID field, or
            duplicates another record ID.
    """
    wrong_records = [
        type(record).__name__
        for record in records
        if not isinstance(record, record_type)
    ]
    if wrong_records:
        joined_types = ', '.join(wrong_records)
        raise StorageError(
            f'registry expected {record_type.__name__}; got {joined_types}'
        )
    if id_field is None:
        return
    seen_ids: set[str] = set()
    duplicate_ids: list[str] = []
    for record in records:
        if not hasattr(record, id_field):
            raise StorageError(
                f'{record_type.__name__} does not define {id_field!r}'
            )
        record_id = str(getattr(record, id_field))
        if record_id in seen_ids:
            duplicate_ids.append(record_id)
        seen_ids.add(record_id)
    if duplicate_ids:
        joined_ids = ', '.join(sorted(set(duplicate_ids)))
        raise StorageError(f'duplicate registry IDs for {id_field}: {joined_ids}')


def write_registry_records(
    path: str | Path,
    records: tuple[BaseModel, ...] | list[BaseModel],
    *,
    record_type: RegistryModel,
    id_field: str | None = None,
) -> None:
    """Write records to a JSONL registry file.

    Args:
        path: Target JSONL path.
        records: Records to write.
        record_type: Required Pydantic model class for all records.
        id_field: Optional ID field that must be unique across records.

    Raises:
        StorageError: If any record has the wrong type or a duplicate ID.
        OSError: If the registry cannot be written.
    """
    validate_registry_records(records, record_type=record_type, id_field=id_field)
    atomic_write_jsonl(path, records)


def read_registry_records(
    path: str | Path,
    *,
    record_type: RegistryModel,
) -> tuple[BaseModel, ...]:
    """Read records from a JSONL registry file.

    Args:
        path: Source JSONL path.
        record_type: Pydantic model class for records in the registry.

    Returns:
        Tuple of validated records.

    Raises:
        StorageError: If the file cannot be read, parsed, or validated.
    """
    registry_path = Path(path)
    records: list[BaseModel] = []
    try:
        with registry_path.open('r', encoding='utf-8') as file_obj:
            for line_number, line in enumerate(file_obj, start=1):
                stripped_line = line.strip()
                if not stripped_line:
                    continue
                try:
                    data = json.loads(stripped_line)
                except json.JSONDecodeError as exc:
                    raise StorageError(
                        f'invalid JSON at {registry_path}:{line_number}'
                    ) from exc
                try:
                    records.append(record_type.model_validate(data))
                except ValidationError as exc:
                    raise StorageError(
                        f'invalid {record_type.__name__} at '
                        f'{registry_path}:{line_number}: {exc}'
                    ) from exc
    except OSError as exc:
        raise StorageError(f'cannot read registry: {registry_path}') from exc
    return tuple(records)


__all__ = [
    'REGISTRY_ID_FIELDS',
    'REGISTRY_MODELS',
    'RegistryName',
    'read_registry_records',
    'registry_filename',
    'registry_id_field',
    'registry_model',
    'validate_registry_records',
    'write_registry_records',
]
