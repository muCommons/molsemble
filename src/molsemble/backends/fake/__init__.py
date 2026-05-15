"""Declarative fake backend operation contracts."""

from __future__ import annotations

from molsemble.backends.base import (
    BackendOperation,
    OutputMultiplicity,
    ProductOutputSpec,
)
from molsemble.backends.registry import BackendOperationRegistry
from molsemble.core.products import ArtifactType, ProductScope, ProductType
from molsemble.workflow.stage_kinds import StageKind

FAKE_BACKEND_NAME = 'fake'

FAKE_GENERATE_CONFORMERS = BackendOperation(
    backend=FAKE_BACKEND_NAME,
    operation='generate_conformers',
    stage_kind=StageKind.CONFORMER_GENERATION,
    target_scope=ProductScope.SYSTEM,
    consumes=(),
    outputs=(
        ProductOutputSpec(
            product_type=ProductType.GEOMETRY,
            scope=ProductScope.CONFORMER,
            multiplicity=OutputMultiplicity.ONE_OR_MORE,
        ),
        ProductOutputSpec(
            product_type=ProductType.GENERATION_SUMMARY,
            scope=ProductScope.SYSTEM,
            multiplicity=OutputMultiplicity.ONE,
        ),
    ),
    expected_artifacts=(ArtifactType.GEOMETRY_FILE, ArtifactType.JSON_RECORD),
)
FAKE_OPTIMIZE = BackendOperation(
    backend=FAKE_BACKEND_NAME,
    operation='optimize',
    stage_kind=StageKind.GEOMETRY_OPTIMIZATION,
    target_scope=ProductScope.CONFORMER,
    consumes=(ProductType.GEOMETRY,),
    outputs=(
        ProductOutputSpec(
            product_type=ProductType.GEOMETRY,
            scope=ProductScope.CONFORMER,
            multiplicity=OutputMultiplicity.ONE,
        ),
        ProductOutputSpec(
            product_type=ProductType.ENERGY,
            scope=ProductScope.CONFORMER,
            multiplicity=OutputMultiplicity.ONE,
        ),
        ProductOutputSpec(
            product_type=ProductType.RAW_OUTPUT_BUNDLE,
            scope=ProductScope.JOB,
            multiplicity=OutputMultiplicity.ONE,
        ),
    ),
    expected_artifacts=(
        ArtifactType.INPUT_FILE,
        ArtifactType.OUTPUT_FILE,
        ArtifactType.GEOMETRY_FILE,
        ArtifactType.ENERGY_FILE,
    ),
)
FAKE_SINGLE_POINT = BackendOperation(
    backend=FAKE_BACKEND_NAME,
    operation='single_point',
    stage_kind=StageKind.SINGLE_POINT_CALCULATION,
    target_scope=ProductScope.CONFORMER,
    consumes=(ProductType.GEOMETRY,),
    outputs=(
        ProductOutputSpec(
            product_type=ProductType.ENERGY,
            scope=ProductScope.CONFORMER,
            multiplicity=OutputMultiplicity.ONE,
        ),
        ProductOutputSpec(
            product_type=ProductType.RAW_OUTPUT_BUNDLE,
            scope=ProductScope.JOB,
            multiplicity=OutputMultiplicity.ONE,
        ),
    ),
    expected_artifacts=(
        ArtifactType.INPUT_FILE,
        ArtifactType.OUTPUT_FILE,
        ArtifactType.ENERGY_FILE,
    ),
)

FAKE_OPERATIONS = (
    FAKE_GENERATE_CONFORMERS,
    FAKE_OPTIMIZE,
    FAKE_SINGLE_POINT,
)


def create_fake_backend_registry() -> BackendOperationRegistry:
    """Create a registry populated with fake backend operations.

    Returns:
        Backend operation registry containing all fake operation contracts.
    """
    return BackendOperationRegistry(FAKE_OPERATIONS)


__all__ = [
    'FAKE_BACKEND_NAME',
    'FAKE_GENERATE_CONFORMERS',
    'FAKE_OPERATIONS',
    'FAKE_OPTIMIZE',
    'FAKE_SINGLE_POINT',
    'create_fake_backend_registry',
]
