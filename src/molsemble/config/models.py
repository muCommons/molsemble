"""Validated config models for user-authored molsemble inputs."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from molsemble.config.errors import ConfigError
from molsemble.core.fingerprints import fingerprint_record, fingerprint_settings
from molsemble.core.ids import indexed_id, validate_id
from molsemble.core.models import (
    EntryRecord,
    JsonObject,
    StageRecord,
    SystemRecord,
    WorkflowRecord,
    validate_json_object,
)
from molsemble.core.products import ProductType

DEFAULT_WORKFLOW_ID = 'workflow_001'
DEFAULT_SCHEMA_VERSION = '0.1'


class ConfigModel(BaseModel):
    """Base class for immutable config models."""

    model_config = ConfigDict(
        frozen=True,
        extra='forbid',
        use_enum_values=False,
    )


class StageConfig(ConfigModel):
    """User-authored workflow stage configuration.

    Args:
        kind: Stage kind label. The config layer checks only that it is a
            non-empty string; semantic StageKind validation belongs to the
            workflow layer.
        backend: Backend label, such as `rdkit` or `orca`.
        operation: Backend operation label.
        stage_id: Local stage identifier. Parent workflow configs generate
            deterministic `stage_XXX` identifiers when users omit them.
        name: Optional human-readable stage name.
        consumes: Product types consumed by the stage.
        produces: Product types produced by the stage.
        settings: Backend or stage settings as JSON-compatible object data.
        metadata: JSON-compatible user metadata.
    """

    kind: str
    backend: str
    operation: str
    stage_id: str
    name: str | None = None
    consumes: tuple[ProductType, ...] = ()
    produces: tuple[ProductType, ...] = ()
    settings: JsonObject = Field(default_factory=dict)
    metadata: JsonObject = Field(default_factory=dict)

    @model_validator(mode='after')
    def _validate_stage(self) -> StageConfig:
        """Validate stage-level config conventions."""
        validate_id(self.kind, field_name='kind')
        validate_id(self.backend, field_name='backend')
        validate_id(self.operation, field_name='operation')
        validate_id(self.stage_id, field_name='stage_id')
        validate_json_object(self.settings, field_name='settings')
        validate_json_object(self.metadata, field_name='metadata')
        return self

    def to_stage_record(self, *, workflow_id: str, index: int) -> StageRecord:
        """Convert this config stage to a backend-neutral stage record.

        Args:
            workflow_id: Parent workflow identifier.
            index: Zero-based stage index in the parent workflow.

        Returns:
            Stage record corresponding to this config stage.
        """
        return StageRecord(
            stage_id=self.stage_id,
            workflow_id=workflow_id,
            index=index,
            kind=self.kind,
            backend=self.backend,
            operation=self.operation,
            name=self.name,
            consumes=self.consumes,
            produces=self.produces,
            settings_fingerprint=fingerprint_settings(self.settings),
            metadata=self.metadata,
        )


class WorkflowConfig(ConfigModel):
    """User-authored workflow configuration.

    Args:
        stages: Ordered workflow stages.
        workflow_id: Optional local workflow identifier. It is a local
            provenance anchor, not a globally unique run identity.
        name: Optional human-readable workflow name.
        schema_version: Config schema version label.
        metadata: JSON-compatible user metadata.
    """

    stages: tuple[StageConfig, ...] = Field(min_length=1)
    workflow_id: str = DEFAULT_WORKFLOW_ID
    name: str | None = None
    schema_version: str = DEFAULT_SCHEMA_VERSION
    metadata: JsonObject = Field(default_factory=dict)

    @model_validator(mode='before')
    @classmethod
    def _resolve_generated_stage_ids(cls, data: Any) -> Any:
        """Resolve deterministic stage IDs omitted by the user."""
        if not isinstance(data, dict):
            return data
        normalized = dict(data)
        stages = normalized.get('stages')
        if not isinstance(stages, (list, tuple)):
            return normalized
        resolved_stages = []
        for index, stage in enumerate(stages):
            if not isinstance(stage, dict):
                resolved_stages.append(stage)
                continue
            stage_data = dict(stage)
            if not stage_data.get('stage_id'):
                stage_data['stage_id'] = indexed_id('stage', index + 1, width=3)
            resolved_stages.append(stage_data)
        normalized['stages'] = tuple(resolved_stages)
        return normalized

    @model_validator(mode='after')
    def _validate_workflow(self) -> WorkflowConfig:
        """Validate workflow-level config conventions."""
        validate_id(self.workflow_id, field_name='workflow_id')
        validate_json_object(self.metadata, field_name='metadata')
        stage_ids = [stage.stage_id for stage in self.stages]
        duplicate_stage_ids = sorted(
            stage_id for stage_id in set(stage_ids) if stage_ids.count(stage_id) > 1
        )
        if duplicate_stage_ids:
            joined_ids = ', '.join(duplicate_stage_ids)
            raise ValueError(f'duplicate stage_id values: {joined_ids}')
        return self

    def to_workflow_record(self) -> WorkflowRecord:
        """Convert this config to a backend-neutral workflow record.

        Returns:
            Workflow record corresponding to this config.
        """
        return WorkflowRecord(
            workflow_id=self.workflow_id,
            name=self.name,
            schema_version=self.schema_version,
            settings_fingerprint=fingerprint_record(self),
            metadata=self.metadata,
        )

    def to_stage_records(self) -> tuple[StageRecord, ...]:
        """Convert config stages to backend-neutral stage records.

        Returns:
            Stage records in workflow order.
        """
        return tuple(
            stage.to_stage_record(
                workflow_id=self.workflow_id,
                index=index,
            )
            for index, stage in enumerate(self.stages)
        )


class SystemsTable(ConfigModel):
    """Loaded systems-table data.

    Args:
        entries: Entry records created from the systems table.
        systems: System records created from the systems table.
        source_path: Optional source path for diagnostics and provenance.
    """

    entries: tuple[EntryRecord, ...]
    systems: tuple[SystemRecord, ...]
    source_path: str | None = None

    @classmethod
    def from_records(
        cls,
        *,
        entries: tuple[EntryRecord, ...],
        systems: tuple[SystemRecord, ...],
        source_path: str | Path | None = None,
    ) -> SystemsTable:
        """Build a systems-table container from loaded records.

        Args:
            entries: Entry records.
            systems: System records.
            source_path: Optional source path.

        Returns:
            Loaded systems table model.

        Raises:
            ConfigError: If the supplied records do not form a valid table.
        """
        try:
            return cls(
                entries=entries,
                systems=systems,
                source_path=str(source_path) if source_path is not None else None,
            )
        except ValidationError as exc:
            raise ConfigError('invalid loaded systems table') from exc

    @model_validator(mode='after')
    def _validate_systems_table(self) -> SystemsTable:
        """Validate loaded systems-table consistency."""
        if not self.entries:
            raise ValueError('systems table must contain at least one entry')
        if not self.systems:
            raise ValueError('systems table must contain at least one system')
        entry_ids = {entry.entry_id for entry in self.entries}
        missing_entry_ids = sorted(
            {system.entry_id for system in self.systems} - entry_ids
        )
        if missing_entry_ids:
            joined_ids = ', '.join(missing_entry_ids)
            raise ValueError(f'systems reference unknown entries: {joined_ids}')
        system_ids = [system.system_id for system in self.systems]
        duplicate_system_ids = sorted(
            system_id
            for system_id in set(system_ids)
            if system_ids.count(system_id) > 1
        )
        if duplicate_system_ids:
            joined_ids = ', '.join(duplicate_system_ids)
            raise ValueError(f'duplicate system_id values: {joined_ids}')
        return self


__all__ = [
    'DEFAULT_SCHEMA_VERSION',
    'DEFAULT_WORKFLOW_ID',
    'ConfigModel',
    'StageConfig',
    'SystemsTable',
    'WorkflowConfig',
]
