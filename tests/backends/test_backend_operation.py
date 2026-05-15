"""Tests for backend operation contracts."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from molsemble.backends import BackendOperation
from molsemble.core.products import ArtifactType, ProductScope, ProductType
from molsemble.workflow import StageKind


def test_backend_operation_accepts_string_vocab_values() -> None:
    """Operation contracts should validate strings into shared vocab enums."""
    operation = BackendOperation(
        backend='fake',
        operation='optimize',
        stage_kind='geometry_optimization',
        target_scope='conformer',
        consumes=('geometry',),
        produces=('geometry', 'energy'),
        required_settings=('method',),
        fingerprint_settings=('method', 'basis'),
        execution_settings=('scratch_dir',),
        expected_artifacts=('input_file', 'output_file'),
    )

    assert operation.operation_key == 'fake.optimize'
    assert operation.stage_kind is StageKind.GEOMETRY_OPTIMIZATION
    assert operation.target_scope is ProductScope.CONFORMER
    assert operation.consumes == (ProductType.GEOMETRY,)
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
            produces=(ProductType.GEOMETRY,),
        )


def test_backend_operation_requires_target_scope() -> None:
    """Operation contracts should declare their logical job target scope."""
    with pytest.raises(ValidationError):
        BackendOperation(
            backend='fake',
            operation='optimize',
            stage_kind=StageKind.GEOMETRY_OPTIMIZATION,
            produces=(ProductType.GEOMETRY,),
        )


def test_backend_operation_requires_produced_products() -> None:
    """Operation contracts should declare at least one produced product."""
    with pytest.raises(ValidationError):
        BackendOperation(
            backend='fake',
            operation='empty',
            stage_kind=StageKind.CONFORMER_GENERATION,
            target_scope=ProductScope.SYSTEM,
            produces=(),
        )


def test_backend_operation_rejects_duplicate_settings() -> None:
    """Setting-name tuples should not contain duplicates."""
    with pytest.raises(ValidationError, match='duplicate fingerprint_settings'):
        BackendOperation(
            backend='fake',
            operation='optimize',
            stage_kind=StageKind.GEOMETRY_OPTIMIZATION,
            target_scope=ProductScope.CONFORMER,
            produces=(ProductType.GEOMETRY,),
            fingerprint_settings=('method', 'method'),
        )


def test_backend_operation_rejects_duplicate_products() -> None:
    """Product and artifact tuples should not contain duplicate values."""
    with pytest.raises(ValidationError, match='duplicate produces'):
        BackendOperation(
            backend='fake',
            operation='optimize',
            stage_kind=StageKind.GEOMETRY_OPTIMIZATION,
            target_scope=ProductScope.CONFORMER,
            produces=(ProductType.GEOMETRY, ProductType.GEOMETRY),
        )


def test_backend_operation_rejects_non_json_metadata() -> None:
    """Backend operation metadata should be JSON-compatible."""
    with pytest.raises(ValidationError, match='metadata'):
        BackendOperation(
            backend='fake',
            operation='optimize',
            stage_kind=StageKind.GEOMETRY_OPTIMIZATION,
            target_scope=ProductScope.CONFORMER,
            produces=(ProductType.GEOMETRY,),
            metadata={'bad': object()},
        )
