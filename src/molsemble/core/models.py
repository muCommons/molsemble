"""Backend-neutral core record models for molsemble."""

from __future__ import annotations

import json
from typing import Annotated, Any, Literal, TypeAlias

from pydantic import BaseModel, ConfigDict, Field, field_validator

from molsemble.core.ids import validate_id
from molsemble.core.products import ArtifactType, ProductScope, ProductType
from molsemble.core.statuses import (
    ArtifactStatus,
    ExecutionStatus,
    FailureCategory,
    ProductStatus,
    WorkflowStatus,
)

JsonValue: TypeAlias = Any
JsonObject: TypeAlias = dict[str, Any]
IdString = Annotated[str, Field(min_length=1)]


def validate_json_compatible(value: Any, *, field_name: str) -> Any:
    """Validate that a value can be serialized as JSON.

    Args:
        value: Value to validate.
        field_name: Field name used in error messages.

    Returns:
        The original value.

    Raises:
        ValueError: If the value cannot be serialized as JSON.
    """
    try:
        json.dumps(value, allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise ValueError(f'{field_name} must be JSON-serializable') from exc
    return value


def validate_json_object(value: Any, *, field_name: str) -> JsonObject:
    """Validate a JSON-serializable object field.

    Args:
        value: Value to validate.
        field_name: Field name used in error messages.

    Returns:
        The validated object.

    Raises:
        ValueError: If the value is not a dictionary with string keys or cannot
            be serialized as JSON.
    """
    if not isinstance(value, dict):
        raise ValueError(f'{field_name} must be a dictionary')
    if not all(isinstance(key, str) for key in value):
        raise ValueError(f'{field_name} keys must be strings')
    validate_json_compatible(value, field_name=field_name)
    return value


class CoreRecord(BaseModel):
    """Base class for immutable backend-neutral records."""

    model_config = ConfigDict(
        frozen=True,
        extra='forbid',
        use_enum_values=False,
    )

    @field_validator('*', mode='after')
    @classmethod
    def _validate_id_fields(cls, value: Any, info: Any) -> Any:
        """Validate non-empty string fields whose names end with `_id`."""
        if isinstance(value, str) and info.field_name.endswith('_id'):
            return validate_id(value, field_name=info.field_name)
        if info.field_name in {'metadata', 'method', 'details'}:
            return validate_json_object(value, field_name=info.field_name)
        if info.field_name == 'value':
            return validate_json_compatible(value, field_name=info.field_name)
        return value


class EntryRecord(CoreRecord):
    """User-facing dataset or input grouping record.

    Args:
        entry_id: Stable entry identifier.
        label: Optional human-readable label.
        metadata: JSON-serializable user or import metadata.
    """

    entry_id: IdString
    label: str | None = None
    metadata: JsonObject = Field(default_factory=dict)


class SystemRecord(CoreRecord):
    """Concrete computational chemical state record.

    Args:
        system_id: Stable system identifier.
        entry_id: Parent entry identifier.
        charge: Total charge for the computational target.
        multiplicity: Spin multiplicity for the computational target.
        representation: Optional backend-neutral representation, such as SMILES.
        representation_type: Representation type label.
        variant: Optional variant label, such as protonation or spin state.
        metadata: JSON-serializable metadata.
    """

    system_id: IdString
    entry_id: IdString
    charge: int
    multiplicity: int = Field(ge=1)
    representation: str | None = None
    representation_type: str | None = None
    variant: str | None = None
    metadata: JsonObject = Field(default_factory=dict)


class ConformerRecord(CoreRecord):
    """Conformer track record.

    Geometry is represented by products, not by mutating this record.
    """

    conformer_id: IdString
    system_id: IdString
    entry_id: IdString | None = None
    parent_conformer_id: IdString | None = None
    source_product_id: IdString | None = None
    metadata: JsonObject = Field(default_factory=dict)


class WorkflowRecord(CoreRecord):
    """Workflow snapshot record."""

    workflow_id: IdString
    name: str | None = None
    status: WorkflowStatus = WorkflowStatus.PLANNED
    schema_version: str = '0.1'
    settings_fingerprint: str | None = None
    metadata: JsonObject = Field(default_factory=dict)


class StageRecord(CoreRecord):
    """Explicit workflow stage record.

    `kind` remains a string in this core layer. StageKind validation belongs to
    the later workflow layer.
    """

    stage_id: IdString
    workflow_id: IdString
    index: int = Field(ge=0)
    kind: IdString
    backend: str | None = None
    operation: str | None = None
    name: str | None = None
    consumes: tuple[ProductType, ...] = ()
    produces: tuple[ProductType, ...] = ()
    settings_fingerprint: str | None = None
    metadata: JsonObject = Field(default_factory=dict)


class JobRecord(CoreRecord):
    """Logical execution and restart unit."""

    job_id: IdString
    workflow_id: IdString
    stage_id: IdString
    target_type: ProductScope
    target_id: IdString
    status: ExecutionStatus = ExecutionStatus.PLANNED
    backend: str | None = None
    operation: str | None = None
    settings_fingerprint: str | None = None
    input_product_fingerprints: tuple[str, ...] = ()
    required_artifact_types: tuple[ArtifactType, ...] = ()
    metadata: JsonObject = Field(default_factory=dict)


class AttemptRecord(CoreRecord):
    """One actual attempt to execute a job."""

    attempt_id: IdString
    job_id: IdString
    attempt_index: int = Field(ge=1)
    status: ExecutionStatus = ExecutionStatus.PLANNED
    failure_category: FailureCategory = FailureCategory.NONE
    failure_message: str | None = None
    started_at: str | None = None
    finished_at: str | None = None
    metadata: JsonObject = Field(default_factory=dict)


class ProductRecord(CoreRecord):
    """Typed semantic product record."""

    product_id: IdString
    product_type: ProductType
    scope: ProductScope
    status: ProductStatus = ProductStatus.PLANNED
    entry_id: IdString | None = None
    system_id: IdString | None = None
    conformer_id: IdString | None = None
    workflow_id: IdString | None = None
    stage_id: IdString | None = None
    job_id: IdString | None = None
    attempt_id: IdString | None = None
    producer: str | None = None
    method: JsonObject = Field(default_factory=dict)
    units: str | None = None
    value: JsonValue = None
    artifact_ids: tuple[str, ...] = ()
    input_product_fingerprints: tuple[str, ...] = ()
    product_fingerprint: str | None = None
    metadata: JsonObject = Field(default_factory=dict)


class ArtifactRecord(CoreRecord):
    """Physical artifact record backing one or more semantic products."""

    artifact_id: IdString
    artifact_type: ArtifactType
    status: ArtifactStatus = ArtifactStatus.EXPECTED
    relative_path: str
    product_id: IdString | None = None
    job_id: IdString | None = None
    attempt_id: IdString | None = None
    checksum_sha256: str | None = None
    size_bytes: int | None = Field(default=None, ge=0)
    metadata: JsonObject = Field(default_factory=dict)


RegistryRecordType: TypeAlias = Literal[
    'entry',
    'system',
    'conformer',
    'workflow',
    'stage',
    'job',
    'attempt',
    'product',
    'artifact',
]
