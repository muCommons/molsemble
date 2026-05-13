"""Filesystem run-store facade."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ValidationError

from molsemble import __version__
from molsemble.core.fingerprints import stable_fingerprint, to_json_data
from molsemble.core.models import (
    EntryRecord,
    StageRecord,
    SystemRecord,
    WorkflowRecord,
)
from molsemble.core.statuses import WorkflowStatus
from molsemble.storage.atomic import atomic_write_json
from molsemble.storage.errors import StorageError
from molsemble.storage.manifests import (
    RunManifest,
    RunStatusManifest,
    WorkflowManifest,
    utc_now_string,
)
from molsemble.storage.registry import (
    RegistryName,
    read_registry_records,
    registry_filename,
    registry_id_field,
    registry_model,
    validate_registry_records,
    write_registry_records,
)

RUN_MANIFEST_FILENAME = 'run.json'
WORKFLOW_MANIFEST_FILENAME = 'workflow.json'
STATUS_MANIFEST_FILENAME = 'status.json'
REGISTRY_DIRNAME = 'registry'


class RunStore:
    """Filesystem-backed storage facade for one molsemble run directory.

    Args:
        path: Run directory path.
    """

    def __init__(self, path: str | Path) -> None:
        """Initialize a run-store facade without validating on disk state."""
        self.path = Path(path)

    @classmethod
    def create(
        cls,
        path: str | Path,
        *,
        run_id: str,
        workflow_record: WorkflowRecord,
        stage_records: tuple[StageRecord, ...] = (),
        entry_records: tuple[EntryRecord, ...] = (),
        system_records: tuple[SystemRecord, ...] = (),
        metadata: dict[str, Any] | None = None,
    ) -> RunStore:
        """Create a new run directory and write initial manifests.

        Args:
            path: Run directory path.
            run_id: Local identifier of this concrete run directory.
            workflow_record: Workflow snapshot record.
            stage_records: Stage snapshot records.
            entry_records: Initial entry records.
            system_records: Initial system records.
            metadata: JSON-serializable run metadata.

        Returns:
            Created run-store facade.

        Raises:
            StorageError: If the target path is not usable or records are
                inconsistent.
        """
        store = cls(path)
        try:
            workflow_manifest = _workflow_manifest(
                workflow_record=workflow_record,
                stage_records=stage_records,
            )
            registry_records = _initial_registry_records(
                stage_records=stage_records,
                entry_records=entry_records,
                system_records=system_records,
            )
            _validate_entry_system_consistency(entry_records, system_records)
            _validate_initial_registry_records(registry_records)
            timestamp = utc_now_string()
            run_manifest = RunManifest(
                run_id=run_id,
                workflow_id=workflow_record.workflow_id,
                molsemble_version=__version__,
                created_at=timestamp,
                updated_at=timestamp,
                status=WorkflowStatus.PLANNED,
                metadata=metadata or {},
            )
            status_manifest = RunStatusManifest(
                run_id=run_id,
                workflow_id=workflow_record.workflow_id,
                status=WorkflowStatus.PLANNED,
                updated_at=timestamp,
                registry_counts=_registry_counts(registry_records),
            )
            store._create_empty_run_directory()
            store._registry_dir.mkdir(parents=True, exist_ok=True)
            store.write_run_manifest(run_manifest)
            store.write_workflow_manifest(workflow_manifest)
            for registry_name, records in registry_records.items():
                store.write_registry(registry_name, records)
            store.write_status_manifest(status_manifest)
        except StorageError:
            raise
        except (OSError, TypeError, ValueError) as exc:
            raise StorageError(f'cannot create run store: {store.path}') from exc
        return store

    @classmethod
    def open(cls, path: str | Path) -> RunStore:
        """Open and validate an existing run directory.

        Args:
            path: Run directory path.

        Returns:
            Opened run-store facade.

        Raises:
            StorageError: If the path is not a valid run directory.
        """
        store = cls(path)
        if not store.path.is_dir():
            raise StorageError(f'run directory does not exist: {store.path}')
        if not store._registry_dir.is_dir():
            raise StorageError(f'missing registry directory: {store._registry_dir}')
        for registry_name in RegistryName:
            registry_path = store.registry_path(registry_name)
            if not registry_path.is_file():
                raise StorageError(f'missing registry file: {registry_path}')
        store.read_run_manifest()
        store.read_workflow_manifest()
        store.read_status_manifest()
        return store

    @property
    def _registry_dir(self) -> Path:
        """Return the registry directory path."""
        return self.path / REGISTRY_DIRNAME

    def manifest_path(self, filename: str) -> Path:
        """Return a top-level manifest path.

        Args:
            filename: Manifest filename.

        Returns:
            Path under the run directory.
        """
        return self.path / filename

    def registry_path(self, name: RegistryName | str) -> Path:
        """Return the path for a named registry file.

        Args:
            name: Registry name.

        Returns:
            Registry JSONL file path.
        """
        return self._registry_dir / registry_filename(name)

    def write_run_manifest(self, manifest: RunManifest) -> None:
        """Write `run.json`.

        Args:
            manifest: Run manifest to write.
        """
        atomic_write_json(self.manifest_path(RUN_MANIFEST_FILENAME), manifest)

    def read_run_manifest(self) -> RunManifest:
        """Read `run.json`.

        Returns:
            Validated run manifest.

        Raises:
            StorageError: If the manifest cannot be read or validated.
        """
        return _read_manifest(
            self.manifest_path(RUN_MANIFEST_FILENAME),
            model_type=RunManifest,
        )

    def write_workflow_manifest(self, manifest: WorkflowManifest) -> None:
        """Write `workflow.json`.

        Args:
            manifest: Workflow manifest to write.
        """
        atomic_write_json(self.manifest_path(WORKFLOW_MANIFEST_FILENAME), manifest)

    def read_workflow_manifest(self) -> WorkflowManifest:
        """Read `workflow.json`.

        Returns:
            Validated workflow manifest.

        Raises:
            StorageError: If the manifest cannot be read or validated.
        """
        return _read_manifest(
            self.manifest_path(WORKFLOW_MANIFEST_FILENAME),
            model_type=WorkflowManifest,
        )

    def write_status_manifest(self, manifest: RunStatusManifest) -> None:
        """Write `status.json`.

        Args:
            manifest: Status manifest to write.
        """
        atomic_write_json(self.manifest_path(STATUS_MANIFEST_FILENAME), manifest)

    def read_status_manifest(self) -> RunStatusManifest:
        """Read `status.json`.

        Returns:
            Validated status manifest.

        Raises:
            StorageError: If the manifest cannot be read or validated.
        """
        return _read_manifest(
            self.manifest_path(STATUS_MANIFEST_FILENAME),
            model_type=RunStatusManifest,
        )

    def write_registry(
        self,
        name: RegistryName | str,
        records: tuple[BaseModel, ...] | list[BaseModel],
    ) -> None:
        """Write a named registry.

        Args:
            name: Registry name.
            records: Records matching the registry model.

        Raises:
            StorageError: If the registry name is unknown or a record has the
                wrong type.
        """
        registry_name = RegistryName(name)
        write_registry_records(
            self.registry_path(registry_name),
            records,
            record_type=registry_model(registry_name),
            id_field=registry_id_field(registry_name),
        )

    def read_registry(self, name: RegistryName | str) -> tuple[BaseModel, ...]:
        """Read a named registry.

        Args:
            name: Registry name.

        Returns:
            Tuple of validated registry records.

        Raises:
            StorageError: If the registry cannot be read or parsed.
        """
        registry_name = RegistryName(name)
        return read_registry_records(
            self.registry_path(registry_name),
            record_type=registry_model(registry_name),
        )

    def registry_counts(self) -> dict[str, int]:
        """Return current record counts for all known registries.

        Returns:
            Mapping from registry name to current number of records.

        Raises:
            StorageError: If any registry cannot be read.
        """
        return {
            registry_name.value: len(self.read_registry(registry_name))
            for registry_name in RegistryName
        }

    def _create_empty_run_directory(self) -> None:
        """Create the target directory if it is absent or empty."""
        if self.path.exists() and not self.path.is_dir():
            raise StorageError(f'run path is not a directory: {self.path}')
        if self.path.exists() and any(self.path.iterdir()):
            raise StorageError(f'run directory is not empty: {self.path}')
        self.path.mkdir(parents=True, exist_ok=True)


def _workflow_manifest(
    *,
    workflow_record: WorkflowRecord,
    stage_records: tuple[StageRecord, ...],
) -> WorkflowManifest:
    """Build a workflow manifest from workflow and stage records."""
    fingerprint = stable_fingerprint(
        {
            'workflow': to_json_data(workflow_record),
            'stages': [to_json_data(stage) for stage in stage_records],
        }
    )
    return WorkflowManifest(
        workflow_id=workflow_record.workflow_id,
        workflow_fingerprint=fingerprint,
        workflow_record=workflow_record,
        stage_records=stage_records,
    )


def _initial_registry_records(
    *,
    stage_records: tuple[StageRecord, ...],
    entry_records: tuple[EntryRecord, ...],
    system_records: tuple[SystemRecord, ...],
) -> dict[RegistryName, tuple[BaseModel, ...]]:
    """Return initial records for all known registries."""
    return {
        RegistryName.ENTRIES: entry_records,
        RegistryName.SYSTEMS: system_records,
        RegistryName.CONFORMERS: (),
        RegistryName.STAGES: stage_records,
        RegistryName.JOBS: (),
        RegistryName.ATTEMPTS: (),
        RegistryName.PRODUCTS: (),
        RegistryName.ARTIFACTS: (),
        RegistryName.VALIDATIONS: (),
    }


def _registry_counts(
    registry_records: dict[RegistryName, tuple[BaseModel, ...]],
) -> dict[str, int]:
    """Return record counts for a registry mapping."""
    return {
        registry_name.value: len(records)
        for registry_name, records in registry_records.items()
    }


def _validate_initial_registry_records(
    registry_records: dict[RegistryName, tuple[BaseModel, ...]],
) -> None:
    """Validate initial registry records before writing any files."""
    for registry_name, records in registry_records.items():
        validate_registry_records(
            records,
            record_type=registry_model(registry_name),
            id_field=registry_id_field(registry_name),
        )


def _validate_entry_system_consistency(
    entries: tuple[EntryRecord, ...],
    systems: tuple[SystemRecord, ...],
) -> None:
    """Validate that provided systems reference provided entries."""
    entry_ids = {entry.entry_id for entry in entries}
    missing_entry_ids = sorted(
        {system.entry_id for system in systems} - entry_ids
    )
    if missing_entry_ids:
        joined_ids = ', '.join(missing_entry_ids)
        raise StorageError(f'systems reference unknown entries: {joined_ids}')


def _read_manifest(path: Path, *, model_type: type[BaseModel]) -> Any:
    """Read a JSON manifest into a Pydantic model."""
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
    except OSError as exc:
        raise StorageError(f'cannot read manifest: {path}') from exc
    except json.JSONDecodeError as exc:
        raise StorageError(f'invalid JSON manifest: {path}') from exc
    try:
        return model_type.model_validate(data)
    except ValidationError as exc:
        raise StorageError(f'invalid manifest: {path}: {exc}') from exc


__all__ = [
    'REGISTRY_DIRNAME',
    'RUN_MANIFEST_FILENAME',
    'STATUS_MANIFEST_FILENAME',
    'WORKFLOW_MANIFEST_FILENAME',
    'RunStore',
]
