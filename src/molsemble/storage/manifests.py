"""Manifest models for filesystem run storage."""

from __future__ import annotations

from datetime import UTC, datetime

from pydantic import Field, model_validator

from molsemble.core.models import (
    CoreRecord,
    IdString,
    JsonObject,
    StageRecord,
    WorkflowRecord,
)
from molsemble.core.statuses import WorkflowStatus

STORAGE_SCHEMA_VERSION = '0.1'


def utc_now_string() -> str:
    """Return the current UTC time as an ISO-8601 string."""
    return datetime.now(UTC).isoformat().replace('+00:00', 'Z')


class RunManifest(CoreRecord):
    """Top-level manifest for one stored run directory.

    Args:
        run_id: Local identifier of the concrete run directory.
        workflow_id: Local workflow identifier used by the stored workflow.
        storage_schema_version: Storage schema version.
        molsemble_version: molsemble package version used to create the run.
        created_at: UTC creation timestamp.
        updated_at: UTC last-update timestamp.
        status: Overall run/workflow status.
        metadata: JSON-serializable run metadata.
    """

    run_id: IdString
    workflow_id: IdString
    storage_schema_version: str = STORAGE_SCHEMA_VERSION
    molsemble_version: str
    created_at: str
    updated_at: str
    status: WorkflowStatus = WorkflowStatus.PLANNED
    metadata: JsonObject = Field(default_factory=dict)


class WorkflowManifest(CoreRecord):
    """Stored workflow snapshot manifest.

    Args:
        workflow_id: Local workflow identifier.
        workflow_fingerprint: Fingerprint of the normalized workflow record and
            stage records.
        workflow_record: Stored workflow record snapshot.
        stage_records: Stored stage record snapshots.
        metadata: JSON-serializable workflow manifest metadata.
    """

    workflow_id: IdString
    workflow_fingerprint: str
    workflow_record: WorkflowRecord
    stage_records: tuple[StageRecord, ...] = ()
    metadata: JsonObject = Field(default_factory=dict)

    @model_validator(mode='after')
    def _validate_workflow_ids(self) -> WorkflowManifest:
        """Validate consistency between workflow and stage records."""
        if self.workflow_record.workflow_id != self.workflow_id:
            raise ValueError('workflow_record.workflow_id does not match workflow_id')
        mismatched_stage_ids = sorted(
            stage.stage_id
            for stage in self.stage_records
            if stage.workflow_id != self.workflow_id
        )
        if mismatched_stage_ids:
            joined_ids = ', '.join(mismatched_stage_ids)
            raise ValueError(f'stages reference another workflow: {joined_ids}')
        return self


class RunStatusManifest(CoreRecord):
    """Mutable status manifest for one stored run directory.

    Args:
        run_id: Local identifier of the concrete run directory.
        workflow_id: Local workflow identifier used by the stored workflow.
        status: Overall run/workflow status.
        updated_at: UTC last-update timestamp.
        message: Optional human-readable status message.
        registry_counts: Number of records in each registry.
        metadata: JSON-serializable status metadata.
    """

    run_id: IdString
    workflow_id: IdString
    status: WorkflowStatus = WorkflowStatus.PLANNED
    updated_at: str
    message: str | None = None
    registry_counts: dict[str, int] = Field(default_factory=dict)
    metadata: JsonObject = Field(default_factory=dict)

    @model_validator(mode='after')
    def _validate_registry_counts(self) -> RunStatusManifest:
        """Validate registry count values."""
        negative_names = sorted(
            name for name, count in self.registry_counts.items() if count < 0
        )
        if negative_names:
            joined_names = ', '.join(negative_names)
            raise ValueError(f'negative registry counts: {joined_names}')
        return self


__all__ = [
    'STORAGE_SCHEMA_VERSION',
    'RunManifest',
    'RunStatusManifest',
    'WorkflowManifest',
    'utc_now_string',
]
