"""Tests for backend operation contracts."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from molsemble.backends import (
    BackendOperation,
    OutputMultiplicity,
    ProductOutputSpec,
)
from molsemble.core.products import ArtifactType, ProductScope, ProductType
from molsemble.workflow import StageKind


def _geometry_output() -> ProductOutputSpec:
    """Return a conformer-level geometry output spec."""
    return ProductOutputSpec(
        product_type=ProductType.GEOMETRY,
        scope=ProductScope.CONFORMER,
        multiplicity=OutputMultiplicity.ONE,
    )


def test_product_output_spec_accepts_string_vocab_values() -> None:
    """Product output specs should normalize shared vocabulary strings."""
    output = ProductOutputSpec(
        product_type='geometry',
        scope='conformer',
        multiplicity='one_or_more',
    )

    assert output.product_type is ProductType.GEOMETRY
    assert output.scope is ProductScope.CONFORMER
    assert output.multiplicity is OutputMultiplicity.ONE_OR_MORE


def test_product_output_spec_is_frozen() -> None:
    """Product output specs should be immutable data containers."""
    output = _geometry_output()

    with pytest.raises(ValidationError):
        output.scope = ProductScope.SYSTEM  # type: ignore[misc]


def test_backend_operation_accepts_string_vocab_values() -> None:
    """Operation contracts should validate strings into shared vocab enums."""
    operation = BackendOperation(
        backend='fake',
        operation='optimize',
        stage_kind='geometry_optimization',
        target_scope='conformer',
        consumes=('geometry',),
        outputs=(
            {
                'product_type': 'geometry',
                'scope': 'conformer',
                'multiplicity': 'one',
            },
            {
                'product_type': 'energy',
                'scope': 'conformer',
                'multiplicity': 'one',
            },
        ),
        required_settings=('method',),
        fingerprint_settings=('method', 'basis'),
        execution_settings=('scratch_dir',),
        expected_artifacts=('input_file', 'output_file'),
    )

    assert operation.operation_key == 'fake.optimize'
    assert operation.stage_kind is StageKind.GEOMETRY_OPTIMIZATION
    assert operation.target_scope is ProductScope.CONFORMER
    assert operation.consumes == (ProductType.GEOMETRY,)
    assert operation.produces == (ProductType.GEOMETRY, ProductType.ENERGY)
    assert operation.outputs[0].scope is ProductScope.CONFORMER
    assert operation.outputs[0].multiplicity is OutputMultiplicity.ONE
    assert operation.expected_artifacts == (
        ArtifactType.INPUT_FILE,
        ArtifactType.OUTPUT_FILE,
    )


def test_backend_operation_rejects_empty_name() -> None:
    """Backend and operation labels should be non-empty."""
    with pytest.raises(ValidationError):
        BackendOperation(
            backend='',
            operation='optimize',
            stage_kind=StageKind.GEOMETRY_OPTIMIZATION,
            target_scope=ProductScope.CONFORMER,
            outputs=(_geometry_output(),),
        )


def test_backend_operation_requires_target_scope() -> None:
    """Operation contracts should declare their logical job target scope."""
    with pytest.raises(ValidationError):
        BackendOperation(
            backend='fake',
            operation='optimize',
            stage_kind=StageKind.GEOMETRY_OPTIMIZATION,
            outputs=(_geometry_output(),),
        )


def test_backend_operation_requires_outputs() -> None:
    """Operation contracts should declare at least one product output."""
    with pytest.raises(ValidationError):
        BackendOperation(
            backend='fake',
            operation='empty',
            stage_kind=StageKind.CONFORMER_GENERATION,
            target_scope=ProductScope.SYSTEM,
            outputs=(),
        )


def test_backend_operation_rejects_legacy_produces_field() -> None:
    """Produced product types should be derived from output specs only."""
    with pytest.raises(ValidationError):
        BackendOperation(
            backend='fake',
            operation='optimize',
            stage_kind=StageKind.GEOMETRY_OPTIMIZATION,
            target_scope=ProductScope.CONFORMER,
            produces=(ProductType.GEOMETRY,),
        )


def test_backend_operation_rejects_duplicate_settings() -> None:
    """Setting-name tuples should not contain duplicates."""
    with pytest.raises(ValidationError, match='duplicate fingerprint_settings'):
        BackendOperation(
            backend='fake',
            operation='optimize',
            stage_kind=StageKind.GEOMETRY_OPTIMIZATION,
            target_scope=ProductScope.CONFORMER,
            outputs=(_geometry_output(),),
            fingerprint_settings=('method', 'method'),
        )


def test_backend_operation_rejects_duplicate_output_product_types() -> None:
    """Operation output specs should not contain duplicate product types."""
    with pytest.raises(ValidationError, match='duplicate outputs product_type'):
        BackendOperation(
            backend='fake',
            operation='optimize',
            stage_kind=StageKind.GEOMETRY_OPTIMIZATION,
            target_scope=ProductScope.CONFORMER,
            outputs=(_geometry_output(), _geometry_output()),
        )


def test_backend_operation_rejects_duplicate_consumed_products() -> None:
    """Consumed product tuples should not contain duplicate values."""
    with pytest.raises(ValidationError, match='duplicate consumes'):
        BackendOperation(
            backend='fake',
            operation='optimize',
            stage_kind=StageKind.GEOMETRY_OPTIMIZATION,
            target_scope=ProductScope.CONFORMER,
            consumes=(ProductType.GEOMETRY, ProductType.GEOMETRY),
            outputs=(_geometry_output(),),
        )


def test_backend_operation_rejects_non_json_metadata() -> None:
    """Backend operation metadata should be JSON-compatible."""
    with pytest.raises(ValidationError, match='metadata'):
        BackendOperation(
            backend='fake',
            operation='optimize',
            stage_kind=StageKind.GEOMETRY_OPTIMIZATION,
            target_scope=ProductScope.CONFORMER,
            outputs=(_geometry_output(),),
            metadata={'bad': object()},
        )
