"""Tests for shared status and product vocabulary."""

from __future__ import annotations

from molsemble.core import (
    ArtifactStatus,
    ArtifactType,
    ExecutionStatus,
    FailureCategory,
    ParseStatus,
    ProductScope,
    ProductStatus,
    ProductType,
    ValidationStatus,
    WorkflowStatus,
)
from molsemble.core.ids import attempt_id, conformer_id, entry_id, indexed_id


def test_status_values_are_stable_strings() -> None:
    """Status enums should expose stable string values."""
    assert ExecutionStatus.COMPLETED.value == 'completed'
    assert ArtifactStatus.PRESENT.value == 'present'
    assert ParseStatus.FAILED.value == 'failed'
    assert ValidationStatus.INVALID.value == 'invalid'
    assert ProductStatus.INVALIDATED.value == 'invalidated'
    assert WorkflowStatus.COMPLETED_WITH_FAILURES.value == (
        'completed_with_failures'
    )
    assert FailureCategory.PARSE.value == 'parse'


def test_product_vocabulary_contains_alpha_and_future_terms() -> None:
    """Core vocabulary should include accepted design product terms."""
    assert ProductType.GEOMETRY.value == 'geometry'
    assert ProductType.ENERGY.value == 'energy'
    assert ProductType.GBW_FILE.value == 'gbw_file'
    assert ProductType.MOLDEN_FILE.value == 'molden_file'
    assert ProductType.ORCACOSMO_FILE.value == 'orcacosmo_file'
    assert ArtifactType.OUTPUT_FILE.value == 'output_file'
    assert ProductScope.CONFORMER.value == 'conformer'


def test_indexed_id_helpers() -> None:
    """ID helpers should build deterministic identifiers."""
    assert indexed_id('job', 7, width=3) == 'job_007'
    assert entry_id(1) == 'entry_000001'
    assert conformer_id(0) == 'conf_0000'
    assert attempt_id(2) == 'attempt_002'
