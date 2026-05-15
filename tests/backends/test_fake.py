"""Tests for fake backend declarations."""

from __future__ import annotations

from molsemble.backends import OutputMultiplicity
from molsemble.backends.fake import (
    FAKE_BACKEND_NAME,
    FAKE_GENERATE_CONFORMERS,
    FAKE_OPERATIONS,
    FAKE_OPTIMIZE,
    FAKE_SINGLE_POINT,
    create_fake_backend_registry,
)
from molsemble.core.models import StageRecord
from molsemble.core.products import ArtifactType, ProductScope, ProductType
from molsemble.workflow import StageKind


def test_fake_operations_declare_expected_stage_kinds() -> None:
    """Fake backend should declare one operation for each initial StageKind."""
    assert FAKE_BACKEND_NAME == 'fake'
    assert FAKE_GENERATE_CONFORMERS.stage_kind is StageKind.CONFORMER_GENERATION
    assert FAKE_OPTIMIZE.stage_kind is StageKind.GEOMETRY_OPTIMIZATION
    assert FAKE_SINGLE_POINT.stage_kind is StageKind.SINGLE_POINT_CALCULATION
    assert FAKE_OPERATIONS == (
        FAKE_GENERATE_CONFORMERS,
        FAKE_OPTIMIZE,
        FAKE_SINGLE_POINT,
    )


def test_fake_operations_declare_target_scopes() -> None:
    """Fake operations should declare logical job target scopes."""
    assert FAKE_GENERATE_CONFORMERS.target_scope is ProductScope.SYSTEM
    assert FAKE_OPTIMIZE.target_scope is ProductScope.CONFORMER
    assert FAKE_SINGLE_POINT.target_scope is ProductScope.CONFORMER


def test_fake_operations_declare_product_contracts() -> None:
    """Fake operation declarations should expose product contracts."""
    assert FAKE_GENERATE_CONFORMERS.produces == (
        ProductType.GEOMETRY,
        ProductType.GENERATION_SUMMARY,
    )
    assert FAKE_OPTIMIZE.consumes == (ProductType.GEOMETRY,)
    assert ProductType.ENERGY in FAKE_OPTIMIZE.produces
    assert FAKE_SINGLE_POINT.produces == (
        ProductType.ENERGY,
        ProductType.RAW_OUTPUT_BUNDLE,
    )
    assert ArtifactType.ENERGY_FILE in FAKE_SINGLE_POINT.expected_artifacts


def test_fake_operations_declare_output_scopes_and_multiplicities() -> None:
    """Fake operation outputs should declare scope and multiplicity."""
    generate_geometry = FAKE_GENERATE_CONFORMERS.outputs[0]
    generate_summary = FAKE_GENERATE_CONFORMERS.outputs[1]
    optimize_geometry = FAKE_OPTIMIZE.outputs[0]
    optimize_energy = FAKE_OPTIMIZE.outputs[1]
    optimize_raw_output = FAKE_OPTIMIZE.outputs[2]
    single_point_energy = FAKE_SINGLE_POINT.outputs[0]
    single_point_raw_output = FAKE_SINGLE_POINT.outputs[1]

    assert generate_geometry.product_type is ProductType.GEOMETRY
    assert generate_geometry.scope is ProductScope.CONFORMER
    assert generate_geometry.multiplicity is OutputMultiplicity.ONE_OR_MORE
    assert generate_summary.scope is ProductScope.SYSTEM
    assert generate_summary.multiplicity is OutputMultiplicity.ONE

    assert optimize_geometry.scope is ProductScope.CONFORMER
    assert optimize_geometry.multiplicity is OutputMultiplicity.ONE
    assert optimize_energy.scope is ProductScope.CONFORMER
    assert optimize_energy.multiplicity is OutputMultiplicity.ONE
    assert optimize_raw_output.scope is ProductScope.JOB
    assert optimize_raw_output.multiplicity is OutputMultiplicity.ONE

    assert single_point_energy.scope is ProductScope.CONFORMER
    assert single_point_energy.multiplicity is OutputMultiplicity.ONE
    assert single_point_raw_output.scope is ProductScope.JOB
    assert single_point_raw_output.multiplicity is OutputMultiplicity.ONE


def test_fake_backend_registry_validates_fake_stages() -> None:
    """Fake registry should validate stages using fake operation contracts."""
    registry = create_fake_backend_registry()
    stage = StageRecord(
        stage_id='stage_001',
        workflow_id='workflow_001',
        index=0,
        kind='conformer_generation',
        backend='fake',
        operation='generate_conformers',
        produces=(ProductType.GEOMETRY, ProductType.GENERATION_SUMMARY),
    )

    assert registry.validate_stage(stage) is FAKE_GENERATE_CONFORMERS
