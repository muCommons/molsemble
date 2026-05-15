"""Tests for stage-level workflow dependency resolution."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from molsemble.backends.fake import (
    FAKE_GENERATE_CONFORMERS,
    FAKE_SINGLE_POINT,
    create_fake_backend_registry,
)
from molsemble.core.models import StageRecord, WorkflowRecord
from molsemble.core.products import ProductType
from molsemble.workflow.dependencies import (
    DependencyResolutionMode,
    StageDependency,
    WorkflowDependencyPlan,
    resolve_stage_dependencies,
)
from molsemble.workflow.errors import WorkflowPlanningError
from molsemble.workflow.planner import ResolvedStage, WorkflowPlan, build_workflow_plan


def _workflow() -> WorkflowRecord:
    """Return a test workflow record."""
    return WorkflowRecord(workflow_id='workflow_001')


def _stage(
    *,
    stage_id: str,
    index: int,
    kind: str,
    operation: str,
) -> StageRecord:
    """Return a fake-backend stage record."""
    return StageRecord(
        stage_id=stage_id,
        workflow_id='workflow_001',
        index=index,
        kind=kind,
        backend='fake',
        operation=operation,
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


def _plan(stages: tuple[StageRecord, ...]) -> WorkflowPlan:
    """Build a fake-backend workflow plan."""
    return build_workflow_plan(
        _workflow(),
        stages,
        create_fake_backend_registry(),
    )


def test_strict_resolution_infers_unique_previous_producer() -> None:
    """Strict mode should infer dependencies when the producer is unique."""
    dependency_plan = resolve_stage_dependencies(
        _plan((_generate_stage(), _optimize_stage()))
    )

    assert dependency_plan.resolution_mode is DependencyResolutionMode.STRICT
    assert len(dependency_plan.dependencies) == 1

    dependency = dependency_plan.dependencies[0]
    assert dependency.consumer_stage_id == 'stage_002'
    assert dependency.consumer_stage_index == 1
    assert dependency.product_type is ProductType.GEOMETRY
    assert dependency.producer_stage_id == 'stage_001'
    assert dependency.producer_stage_index == 0
    assert dependency.candidate_producer_stage_ids == ('stage_001',)
    assert dependency.candidate_producer_stage_indexes == (0,)


def test_strict_resolution_rejects_ambiguous_previous_producers() -> None:
    """Strict mode should reject multiple candidate producer stages."""
    plan = _plan((_generate_stage(), _optimize_stage(), _single_point_stage()))

    with pytest.raises(WorkflowPlanningError, match='multiple earlier stages'):
        resolve_stage_dependencies(plan)


def test_pipeline_resolution_selects_latest_previous_producer() -> None:
    """Pipeline mode should select the latest previous product producer."""
    dependency_plan = resolve_stage_dependencies(
        _plan((_generate_stage(), _optimize_stage(), _single_point_stage())),
        mode=DependencyResolutionMode.PIPELINE,
    )

    assert dependency_plan.resolution_mode is DependencyResolutionMode.PIPELINE
    assert len(dependency_plan.dependencies) == 2

    optimize_dependency = dependency_plan.dependencies[0]
    assert optimize_dependency.consumer_stage_id == 'stage_002'
    assert optimize_dependency.producer_stage_id == 'stage_001'
    assert optimize_dependency.candidate_producer_stage_ids == ('stage_001',)

    single_point_dependency = dependency_plan.dependencies[1]
    assert single_point_dependency.consumer_stage_id == 'stage_003'
    assert single_point_dependency.producer_stage_id == 'stage_002'
    assert single_point_dependency.producer_stage_index == 1
    assert single_point_dependency.candidate_producer_stage_ids == (
        'stage_001',
        'stage_002',
    )
    assert single_point_dependency.candidate_producer_stage_indexes == (0, 1)


def test_pipeline_resolution_accepts_string_mode() -> None:
    """Resolution mode may be passed as a value string."""
    dependency_plan = resolve_stage_dependencies(
        _plan((_generate_stage(), _optimize_stage(), _single_point_stage())),
        mode='pipeline',
    )

    assert dependency_plan.resolution_mode is DependencyResolutionMode.PIPELINE


def test_dependency_resolution_rejects_unknown_mode() -> None:
    """Unknown dependency-resolution modes should fail explicitly."""
    plan = _plan((_generate_stage(), _optimize_stage()))

    with pytest.raises(WorkflowPlanningError, match='unknown dependency'):
        resolve_stage_dependencies(plan, mode='latest')


def test_dependency_resolution_detects_missing_previous_producer() -> None:
    """Dependency resolver should still reject missing producer stages."""
    stage = _single_point_stage(stage_id='stage_001', index=0)
    resolved_stage = ResolvedStage(
        stage=stage,
        operation=FAKE_SINGLE_POINT,
        consumes=(ProductType.GEOMETRY,),
        produces=FAKE_SINGLE_POINT.produces,
    )
    plan = WorkflowPlan(workflow=_workflow(), stages=(resolved_stage,))

    with pytest.raises(WorkflowPlanningError, match='no earlier stage'):
        resolve_stage_dependencies(plan)


def test_dependency_resolution_respects_canonical_plan_order() -> None:
    """Dependency resolution should use the plan order canonicalized by index."""
    dependency_plan = resolve_stage_dependencies(
        _plan((_optimize_stage(), _generate_stage())),
    )

    assert dependency_plan.dependencies[0].producer_stage_id == 'stage_001'
    assert dependency_plan.dependencies[0].consumer_stage_id == 'stage_002'


def test_stage_dependency_requires_selected_producer_among_candidates() -> None:
    """StageDependency should validate selected-producer consistency."""
    with pytest.raises(ValidationError):
        StageDependency(
            consumer_stage_id='stage_002',
            consumer_stage_index=1,
            product_type=ProductType.GEOMETRY,
            producer_stage_id='stage_missing',
            producer_stage_index=3,
            resolution_mode=DependencyResolutionMode.STRICT,
            candidate_producer_stage_ids=('stage_001',),
            candidate_producer_stage_indexes=(0,),
        )


def test_workflow_dependency_plan_is_frozen() -> None:
    """WorkflowDependencyPlan should be an immutable data container."""
    dependency_plan = resolve_stage_dependencies(
        _plan((_generate_stage(), _optimize_stage()))
    )

    assert isinstance(dependency_plan, WorkflowDependencyPlan)
    with pytest.raises(ValidationError):
        dependency_plan.dependencies = ()  # type: ignore[misc]


def test_stage_dependency_is_frozen() -> None:
    """StageDependency should be an immutable data container."""
    dependency_plan = resolve_stage_dependencies(
        _plan((_generate_stage(), _optimize_stage()))
    )

    dependency = dependency_plan.dependencies[0]
    with pytest.raises(ValidationError):
        dependency.producer_stage_id = 'stage_other'  # type: ignore[misc]


def test_first_stage_without_consumes_has_no_dependencies() -> None:
    """Stages without consumed products should not create dependencies."""
    dependency_plan = resolve_stage_dependencies(_plan((_generate_stage(),)))

    assert dependency_plan.dependencies == ()
    assert dependency_plan.workflow_plan.stages[0].operation is FAKE_GENERATE_CONFORMERS
