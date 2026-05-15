"""Backend operation contracts for molsemble."""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from molsemble.core.ids import validate_id
from molsemble.core.models import JsonObject, validate_json_object
from molsemble.core.products import ArtifactType, ProductScope, ProductType
from molsemble.workflow.stage_kinds import StageKind


class OutputMultiplicity(StrEnum):
    """Multiplicity of products declared by backend operations."""

    ONE = 'one'
    ONE_OR_MORE = 'one_or_more'


class ProductOutputSpec(BaseModel):
    """Declarative product output produced by a backend operation.

    Args:
        product_type: Semantic type of the produced product.
        scope: Scope at which produced products apply.
        multiplicity: Expected number of products per logical job.
    """

    model_config = ConfigDict(
        frozen=True,
        extra='forbid',
        use_enum_values=False,
    )

    product_type: ProductType
    scope: ProductScope
    multiplicity: OutputMultiplicity


class BackendOperation(BaseModel):
    """Declarative contract for a backend operation.

    Args:
        backend: Backend name, such as `fake`, `rdkit`, or `orca`.
        operation: Backend-local operation name.
        stage_kind: Abstract workflow StageKind implemented by the operation.
        target_scope: Scope of the record/object targeted by one logical job.
        consumes: Product types consumed by the operation.
        outputs: Products produced by the operation.
        required_settings: Settings that must be present before execution.
        fingerprint_settings: Settings that affect operation/job identity.
        execution_settings: Settings that affect execution logistics only.
        expected_artifacts: Artifact types expected from successful execution.
        metadata: JSON-compatible metadata for backend-specific notes.
    """

    model_config = ConfigDict(
        frozen=True,
        extra='forbid',
        use_enum_values=False,
    )

    backend: str
    operation: str
    stage_kind: StageKind
    target_scope: ProductScope
    consumes: tuple[ProductType, ...] = ()
    outputs: tuple[ProductOutputSpec, ...] = Field(min_length=1)
    required_settings: tuple[str, ...] = ()
    fingerprint_settings: tuple[str, ...] = ()
    execution_settings: tuple[str, ...] = ()
    expected_artifacts: tuple[ArtifactType, ...] = ()
    metadata: JsonObject = Field(default_factory=dict)

    @property
    def operation_key(self) -> str:
        """Return the stable `backend.operation` key.

        Returns:
            Dot-separated backend operation key.
        """
        return f'{self.backend}.{self.operation}'

    @property
    def produces(self) -> tuple[ProductType, ...]:
        """Return produced product types in backend-output order.

        Returns:
            Product types declared by ``outputs``.
        """
        return tuple(output.product_type for output in self.outputs)

    @field_validator('backend', 'operation', mode='after')
    @classmethod
    def _validate_operation_name(cls, value: str, info: Any) -> str:
        """Validate backend and operation labels."""
        return validate_id(value, field_name=info.field_name)

    @field_validator(
        'required_settings',
        'fingerprint_settings',
        'execution_settings',
        mode='after',
    )
    @classmethod
    def _validate_setting_names(
        cls,
        values: tuple[str, ...],
        info: Any,
    ) -> tuple[str, ...]:
        """Validate setting-name tuples."""
        for value in values:
            validate_id(value, field_name=f'{info.field_name} item')
        _reject_duplicates(values, field_name=info.field_name)
        return values

    @field_validator('consumes', 'expected_artifacts', mode='after')
    @classmethod
    def _validate_unique_vocab_items(
        cls,
        values: tuple[ProductType, ...] | tuple[ArtifactType, ...],
        info: Any,
    ) -> tuple[ProductType, ...] | tuple[ArtifactType, ...]:
        """Validate vocabulary tuples do not repeat values."""
        serialized_values = tuple(str(value) for value in values)
        _reject_duplicates(serialized_values, field_name=info.field_name)
        return values

    @field_validator('outputs', mode='after')
    @classmethod
    def _validate_unique_output_product_types(
        cls,
        values: tuple[ProductOutputSpec, ...],
    ) -> tuple[ProductOutputSpec, ...]:
        """Validate operation outputs do not repeat product types."""
        product_types = tuple(str(output.product_type) for output in values)
        _reject_duplicates(product_types, field_name='outputs product_type')
        return values

    @field_validator('metadata', mode='after')
    @classmethod
    def _validate_metadata(cls, value: JsonObject) -> JsonObject:
        """Validate backend operation metadata."""
        return validate_json_object(value, field_name='metadata')


def _reject_duplicates(values: tuple[str, ...], *, field_name: str) -> None:
    """Reject duplicate string values in a tuple.

    Args:
        values: Tuple values to inspect.
        field_name: Field name used in error messages.

    Raises:
        ValueError: If one or more duplicate values are present.
    """
    duplicate_values = sorted({value for value in values if values.count(value) > 1})
    if duplicate_values:
        joined_values = ', '.join(duplicate_values)
        raise ValueError(f'duplicate {field_name} values: {joined_values}')


__all__ = [
    'BackendOperation',
    'OutputMultiplicity',
    'ProductOutputSpec',
]
