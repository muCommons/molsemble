"""Declarative fake backend operation contracts."""

from __future__ import annotations

from molsemble.backends.base import BackendOperation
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
    produces=(ProductType.GEOMETRY, ProductType.GENERATION_SUMMARY),
    expected_artifacts=(ArtifactType.GEOMETRY_FILE, ArtifactType.JSON_RECORD),
)
FAKE_OPTIMIZE = BackendOperation(
    backend=FAKE_BACKEND_NAME,
    operation='optimize',
    stage_kind=StageKind.GEOMETRY_OPTIMIZATION,
    target_scope=ProductScope.CONFORMER,
    consumes=(ProductType.GEOMETRY,),
    produces=(
        ProductType.GEOMETRY,
        ProductType.ENERGY,
        ProductType.RAW_OUTPUT_BUNDLE,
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
    produces=(ProductType.ENERGY, ProductType.RAW_OUTPUT_BUNDLE),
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
