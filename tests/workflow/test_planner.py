"""Tests for workflow plan construction."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from molsemble.backends import (
    BackendOperation,
    BackendOperationRegistry,
    OutputMultiplicity,
    ProductOutputSpec,
)
from molsemble.backends.fake import (
    FAKE_GENERATE_CONFORMERS,
    FAKE_OPTIMIZE,
    FAKE_SINGLE_POINT,
    create_fake_backend_registry,
)
from molsemble.core.models import StageRecord, WorkflowRecord
from molsemble.core.products import ProductScope, ProductType
from molsemble.workflow import StageKind
from molsemble.workflow.errors import WorkflowPlanningError
from molsemble.workflow.planner import ResolvedStage, build_workflow_plan


def _workflow() -> WorkflowRecord:
    """Return a test workflow record."""
    return WorkflowRecord(workflow_id='workflow_001')


def _stage(
    *,
    stage_id: str,
    index: int,
    kind: str,
    operation: str,
    workflow_id: str = 'workflow_001',
    consumes: tuple[ProductType, ...] = (),
    produces: tuple[ProductType, ...] = (),
) -> StageRecord:
    """Return a fake-backend stage record."""
    return StageRecord(
        stage_id=stage_id,
        workflow_id=workflow_id,
        index=index,
        kind=kind,
        backend='fake',
        operation=operation,
        consumes=consumes,
        produces=produces,
    )


def _generate_stage(**overrides: object) -> StageRecord:
    """Return a fake conformer-generation stage."""
    values = {
        'stage_id': 'stage_001',
        'index': 0,
        'kind': 'conformer_generation',
        'operation': 'generate_conformers',
    }
    values.update(overrides)
    return _stage(**values)


def _optimize_stage(**overrides: object) -> StageRecord:
    """Return a fake optimization stage."""
    values = {
        'stage_id': 'stage_002',
        'index': 1,
        'kind': 'geometry_optimization',
        'operation': 'optimize',
    }
    values.update(overrides)
    return _stage(**values)


def _single_point_stage(**overrides: object) -> StageRecord:
    """Return a fake single-point stage."""
    values = {
        'stage_id': 'stage_003',
        'index': 2,
        'kind': 'single_point_calculation',
        'operation': 'single_point',
    }
    values.update(overrides)
    return _stage(**values)


def test_build_workflow_plan_resolves_fake_workflow() -> None:
    """Planner should resolve a coherent fake workflow."""
    workflow = _workflow()
    plan = build_workflow_plan(
        workflow,
        (
            _generate_stage(),
            _optimize_stage(),
            _single_point_stage(),
        ),
        create_fake_backend_registry(),
    )

    assert plan.workflow is workflow
    assert [resolved.stage.stage_id for resolved in plan.stages] == [
        'stage_001',
        'stage_002',
        'stage_003',
    ]
    assert plan.stages[0].operation is FAKE_GENERATE_CONFORMERS
    assert plan.stages[1].operation is FAKE_OPTIMIZE
    assert plan.stages[2].operation is FAKE_SINGLE_POINT
    assert plan.stages[0].operation.target_scope is ProductScope.SYSTEM
    assert plan.stages[1].operation.target_scope is ProductScope.CONFORMER


def test_build_workflow_plan_fills_omitted_product_contracts() -> None:
    """Omitted stage consumes/produces should be resolved from operations."""
    plan = build_workflow_plan(
        _workflow(),
        (_generate_stage(), _optimize_stage()),
        create_fake_backend_registry(),
    )

    assert plan.stages[0].consumes == ()
    assert plan.stages[0].produces == FAKE_GENERATE_CONFORMERS.produces
    assert plan.stages[1].consumes == FAKE_OPTIMIZE.consumes
    assert plan.stages[1].produces == FAKE_OPTIMIZE.produces


def test_build_workflow_plan_preserves_valid_explicit_product_contracts() -> None:
    """Explicit stage product contracts should be preserved when valid."""
    generate_stage = _generate_stage(
        produces=(ProductType.GEOMETRY, ProductType.GENERATION_SUMMARY),
    )
    optimize_stage = _optimize_stage(
        consumes=(ProductType.GEOMETRY,),
        produces=(
            ProductType.GEOMETRY,
            ProductType.ENERGY,
            ProductType.RAW_OUTPUT_BUNDLE,
        ),
    )

    plan = build_workflow_plan(
        _workflow(),
        (generate_stage, optimize_stage),
        create_fake_backend_registry(),
    )

    assert plan.stages[0].produces == generate_stage.produces
    assert plan.stages[1].consumes == optimize_stage.consumes
    assert plan.stages[1].produces == optimize_stage.produces


def test_build_workflow_plan_sorts_stages_by_index() -> None:
    """Planner should canonicalize stage order by StageRecord.index."""
    plan = build_workflow_plan(
        _workflow(),
        (_single_point_stage(), _generate_stage(), _optimize_stage()),
        create_fake_backend_registry(),
    )

    assert [resolved.stage.index for resolved in plan.stages] == [0, 1, 2]
    assert [resolved.stage.stage_id for resolved in plan.stages] == [
        'stage_001',
        'stage_002',
        'stage_003',
    ]


def test_build_workflow_plan_rejects_empty_stage_list() -> None:
    """A workflow plan should contain at least one stage."""
    with pytest.raises(WorkflowPlanningError, match='at least one stage'):
        build_workflow_plan(_workflow(), (), create_fake_backend_registry())


def test_build_workflow_plan_rejects_stages_from_other_workflows() -> None:
    """Stages should belong to the planned workflow."""
    with pytest.raises(WorkflowPlanningError, match='not .workflow_001.'):
        build_workflow_plan(
            _workflow(),
            (_generate_stage(workflow_id='workflow_other'),),
            create_fake_backend_registry(),
        )


def test_build_workflow_plan_rejects_duplicate_stage_ids() -> None:
    """Stage IDs should be unique within a workflow plan."""
    with pytest.raises(WorkflowPlanningError, match='duplicate stage_id'):
        build_workflow_plan(
            _workflow(),
            (
                _generate_stage(stage_id='stage_duplicate'),
                _optimize_stage(stage_id='stage_duplicate'),
            ),
            create_fake_backend_registry(),
        )


def test_build_workflow_plan_rejects_duplicate_indexes() -> None:
    """Stage indexes should be unique within a workflow plan."""
    with pytest.raises(WorkflowPlanningError, match='duplicate stage index'):
        build_workflow_plan(
            _workflow(),
            (_generate_stage(), _optimize_stage(index=0)),
            create_fake_backend_registry(),
        )


def test_build_workflow_plan_rejects_non_contiguous_indexes() -> None:
    """Stage indexes should be zero-based and contiguous."""
    with pytest.raises(WorkflowPlanningError, match='contiguous from 0'):
        build_workflow_plan(
            _workflow(),
            (_generate_stage(), _optimize_stage(index=2)),
            create_fake_backend_registry(),
        )


def test_build_workflow_plan_rejects_unknown_backend_operation() -> None:
    """Unknown backend operations should fail during planning."""
    with pytest.raises(WorkflowPlanningError, match='unknown backend operation'):
        build_workflow_plan(
            _workflow(),
            (
                _generate_stage(),
                _optimize_stage(operation='missing_optimize'),
            ),
            create_fake_backend_registry(),
        )


def test_build_workflow_plan_rejects_stage_kind_mismatch() -> None:
    """Stage kind should match the registered backend operation."""
    with pytest.raises(WorkflowPlanningError, match='does not match'):
        build_workflow_plan(
            _workflow(),
            (
                _generate_stage(),
                _optimize_stage(kind='conformer_generation'),
            ),
            create_fake_backend_registry(),
        )


def test_build_workflow_plan_rejects_unavailable_consumed_products() -> None:
    """Consumed products should be produced by earlier stages."""
    with pytest.raises(WorkflowPlanningError, match='not produced by earlier stages'):
        build_workflow_plan(
            _workflow(),
            (_optimize_stage(stage_id='stage_001', index=0),),
            create_fake_backend_registry(),
        )


def test_build_workflow_plan_checks_effective_consumes() -> None:
    """Availability checks should use operation contracts for omitted fields."""
    operation = BackendOperation(
        backend='fake',
        operation='use_energy',
        stage_kind=StageKind.SINGLE_POINT_CALCULATION,
        target_scope=ProductScope.CONFORMER,
        consumes=(ProductType.ENERGY,),
        outputs=(
            ProductOutputSpec(
                product_type=ProductType.RAW_OUTPUT_BUNDLE,
                scope=ProductScope.JOB,
                multiplicity=OutputMultiplicity.ONE,
            ),
        ),
    )
    registry = BackendOperationRegistry((FAKE_GENERATE_CONFORMERS, operation))
    stage = _stage(
        stage_id='stage_002',
        index=1,
        kind='single_point_calculation',
        operation='use_energy',
    )

    with pytest.raises(WorkflowPlanningError, match='energy'):
        build_workflow_plan(_workflow(), (_generate_stage(), stage), registry)


def test_resolved_stage_is_a_frozen_data_container() -> None:
    """ResolvedStage should be immutable and behavior-light."""
    resolved_stage = build_workflow_plan(
        _workflow(),
        (_generate_stage(),),
        create_fake_backend_registry(),
    ).stages[0]

    assert isinstance(resolved_stage, ResolvedStage)
    with pytest.raises(ValidationError):
        resolved_stage.consumes = (ProductType.ENERGY,)  # type: ignore[misc]


def test_build_workflow_plan_normalizes_explicit_product_contract_order() -> None:
    """Explicit product contracts should use backend-operation order in plans."""
    optimize_stage = _optimize_stage(
        produces=(
            ProductType.RAW_OUTPUT_BUNDLE,
            ProductType.ENERGY,
            ProductType.GEOMETRY,
        ),
    )

    plan = build_workflow_plan(
        _workflow(),
        (_generate_stage(), optimize_stage),
        create_fake_backend_registry(),
    )

    assert plan.stages[1].produces == FAKE_OPTIMIZE.produces
