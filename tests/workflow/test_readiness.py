"""Tests for target-aware workflow readiness frontier calculation."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from molsemble.backends.fake import create_fake_backend_registry
from molsemble.core.models import (
    ConformerRecord,
    EntryRecord,
    ProductRecord,
    StageRecord,
    SystemRecord,
    WorkflowRecord,
)
from molsemble.core.products import ProductScope, ProductType
from molsemble.core.statuses import ProductStatus
from molsemble.workflow.availability import (
    ProductAvailabilityIndex,
    build_product_availability_index,
)
from molsemble.workflow.dependencies import (
    DependencyResolutionMode,
    resolve_stage_dependencies,
)
from molsemble.workflow.errors import WorkflowPlanningError
from molsemble.workflow.planner import WorkflowPlan, build_workflow_plan
from molsemble.workflow.readiness import (
    InputProductRequirement,
    StageTargetReadiness,
    WorkflowReadinessFrontier,
    build_workflow_readiness_frontier,
)
from molsemble.workflow.targets import ExecutionTarget, build_target_catalog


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


def _entry(entry_id: str = 'entry_001') -> EntryRecord:
    """Return a test entry record."""
    return EntryRecord(entry_id=entry_id)


def _system(
    system_id: str = 'system_001',
    *,
    entry_id: str = 'entry_001',
) -> SystemRecord:
    """Return a test system record."""
    return SystemRecord(
        system_id=system_id,
        entry_id=entry_id,
        charge=0,
        multiplicity=1,
    )


def _conformer(
    conformer_id: str = 'conf_0001',
    *,
    system_id: str = 'system_001',
    entry_id: str | None = None,
) -> ConformerRecord:
    """Return a test conformer record."""
    return ConformerRecord(
        conformer_id=conformer_id,
        system_id=system_id,
        entry_id=entry_id,
    )


def _availability(
    products: tuple[ProductRecord, ...] = (),
) -> ProductAvailabilityIndex:
    """Return a product availability index with one entry/system/conformer."""
    catalog = build_target_catalog((_entry(),), (_system(),), (_conformer(),))
    return build_product_availability_index(products, catalog)


def _geometry_product(
    product_id: str = 'product_001',
    *,
    stage_id: str = 'stage_001',
    conformer_id: str = 'conf_0001',
    system_id: str = 'system_001',
    status: ProductStatus = ProductStatus.AVAILABLE,
) -> ProductRecord:
    """Return an available conformer-scoped geometry product."""
    return ProductRecord(
        product_id=product_id,
        product_type=ProductType.GEOMETRY,
        scope=ProductScope.CONFORMER,
        status=status,
        entry_id='entry_001',
        system_id=system_id,
        conformer_id=conformer_id,
        stage_id=stage_id,
    )


def _frontier(
    plan: WorkflowPlan,
    products: tuple[ProductRecord, ...] = (),
    *,
    mode: DependencyResolutionMode | str = DependencyResolutionMode.STRICT,
) -> WorkflowReadinessFrontier:
    """Build a readiness frontier for a test plan and product snapshot."""
    dependency_plan = resolve_stage_dependencies(plan, mode=mode)
    return build_workflow_readiness_frontier(
        dependency_plan,
        _availability(products),
    )


def test_readiness_marks_no_input_system_stage_ready() -> None:
    """Stages without consumed products should be ready for current targets."""
    frontier = _frontier(_plan((_generate_stage(),)))

    assert len(frontier.stage_targets) == 1

    stage_target = frontier.stage_targets[0]
    assert stage_target.stage_id == 'stage_001'
    assert stage_target.stage_index == 0
    assert stage_target.target_scope is ProductScope.SYSTEM
    assert stage_target.target_id == 'system_001'
    assert stage_target.requirements == ()
    assert stage_target.missing_product_types == ()
    assert stage_target.is_ready is True
    assert frontier.ready_stage_targets() == (stage_target,)
    assert frontier.blocked_stage_targets() == ()


def test_readiness_marks_consuming_stage_ready_when_input_is_available() -> None:
    """A consuming stage should be ready when selected input products exist."""
    product = _geometry_product()
    frontier = _frontier(_plan((_generate_stage(), _optimize_stage())), (product,))

    optimize_readiness = frontier.readiness_for_stage('stage_002')

    assert len(optimize_readiness) == 1
    stage_target = optimize_readiness[0]
    assert stage_target.is_ready is True
    assert stage_target.missing_product_types == ()
    assert len(stage_target.requirements) == 1

    requirement = stage_target.requirements[0]
    assert requirement.product_type is ProductType.GEOMETRY
    assert requirement.producer_stage_id == 'stage_001'
    assert requirement.producer_stage_index == 0
    assert requirement.candidate_producer_stage_ids == ('stage_001',)
    assert requirement.available_products == (product,)
    assert requirement.available_product_ids == ('product_001',)
    assert requirement.is_satisfied is True


def test_readiness_blocks_consuming_stage_when_input_is_missing() -> None:
    """A consuming stage should be blocked when selected inputs are absent."""
    frontier = _frontier(_plan((_generate_stage(), _optimize_stage())))

    ready_ids = tuple(item.stage_id for item in frontier.ready_stage_targets())
    blocked = frontier.blocked_stage_targets()

    assert ready_ids == ('stage_001',)
    assert len(blocked) == 1
    assert blocked[0].stage_id == 'stage_002'
    assert blocked[0].target_id == 'conf_0001'
    assert blocked[0].is_ready is False
    assert blocked[0].missing_product_types == (ProductType.GEOMETRY,)
    assert blocked[0].requirements[0].available_products == ()


def test_readiness_uses_selected_pipeline_producer_stage() -> None:
    """Pipeline readiness should use the selected latest producer stage."""
    stage_001_product = _geometry_product('product_from_generate', stage_id='stage_001')
    stage_002_product = _geometry_product('product_from_optimize', stage_id='stage_002')
    frontier = _frontier(
        _plan((_generate_stage(), _optimize_stage(), _single_point_stage())),
        (stage_001_product, stage_002_product),
        mode=DependencyResolutionMode.PIPELINE,
    )

    single_point_readiness = frontier.readiness_for_stage('stage_003')

    assert len(single_point_readiness) == 1
    requirement = single_point_readiness[0].requirements[0]
    assert single_point_readiness[0].is_ready is True
    assert requirement.producer_stage_id == 'stage_002'
    assert requirement.candidate_producer_stage_ids == ('stage_001', 'stage_002')
    assert requirement.available_products == (stage_002_product,)
    assert requirement.available_product_ids == ('product_from_optimize',)


def test_readiness_pipeline_blocks_when_selected_producer_output_is_missing() -> None:
    """Products from non-selected producers should not satisfy readiness."""
    stage_001_product = _geometry_product('product_from_generate', stage_id='stage_001')
    frontier = _frontier(
        _plan((_generate_stage(), _optimize_stage(), _single_point_stage())),
        (stage_001_product,),
        mode='pipeline',
    )

    single_point_readiness = frontier.readiness_for_stage('stage_003')[0]

    assert single_point_readiness.is_ready is False
    assert single_point_readiness.missing_product_types == (ProductType.GEOMETRY,)
    assert single_point_readiness.requirements[0].producer_stage_id == 'stage_002'
    assert single_point_readiness.requirements[0].available_products == ()


def test_readiness_preserves_stage_then_target_order() -> None:
    """Frontier ordering should be stage-major and target-catalog ordered."""
    entry = _entry()
    system_001 = _system('system_001')
    system_002 = _system('system_002')
    conformer_001 = _conformer('conf_0001', system_id='system_001')
    conformer_002 = _conformer('conf_0002', system_id='system_002')
    catalog = build_target_catalog(
        (entry,),
        (system_001, system_002),
        (conformer_001, conformer_002),
    )
    availability = build_product_availability_index(
        (
            _geometry_product('product_001', conformer_id='conf_0001'),
            _geometry_product(
                'product_002',
                conformer_id='conf_0002',
                system_id='system_002',
            ),
        ),
        catalog,
    )
    dependency_plan = resolve_stage_dependencies(
        _plan((_generate_stage(), _optimize_stage()))
    )

    frontier = build_workflow_readiness_frontier(dependency_plan, availability)

    assert tuple(
        (item.stage_id, item.target_scope, item.target_id)
        for item in frontier.stage_targets
    ) == (
        ('stage_001', ProductScope.SYSTEM, 'system_001'),
        ('stage_001', ProductScope.SYSTEM, 'system_002'),
        ('stage_002', ProductScope.CONFORMER, 'conf_0001'),
        ('stage_002', ProductScope.CONFORMER, 'conf_0002'),
    )


def test_readiness_query_helpers_filter_by_stage_and_target() -> None:
    """Frontier should support direct stage and target readiness queries."""
    product = _geometry_product()
    frontier = _frontier(_plan((_generate_stage(), _optimize_stage())), (product,))
    conformer_target = frontier.availability_index.target_catalog.targets_for_scope(
        ProductScope.CONFORMER
    )[0]

    assert frontier.readiness_for_stage('stage_002')[0].target == conformer_target
    assert tuple(
        item.stage_id for item in frontier.readiness_for_target(conformer_target)
    ) == ('stage_002',)
    assert tuple(
        item.stage_id
        for item in frontier.readiness_for_target_id('conformer', 'conf_0001')
    ) == ('stage_002',)

    with pytest.raises(WorkflowPlanningError, match='not present'):
        frontier.readiness_for_stage('stage_missing')

    with pytest.raises(WorkflowPlanningError, match='not present'):
        frontier.readiness_for_target_id('conformer', 'conf_missing')


def test_readiness_query_rejects_target_context_mismatch() -> None:
    """Target queries should reject targets that disagree with the catalog."""
    frontier = _frontier(_plan((_generate_stage(), _optimize_stage())))
    target = ExecutionTarget(
        scope=ProductScope.CONFORMER,
        target_id='conf_0001',
        entry_id='entry_001',
        system_id='system_other',
        conformer_id='conf_0001',
    )

    with pytest.raises(WorkflowPlanningError, match='context does not match'):
        frontier.readiness_for_target(target)


def test_readiness_builder_rejects_missing_dependency_for_consumed_product() -> None:
    """Readiness should require dependency records for consumed products."""
    plan = _plan((_generate_stage(), _optimize_stage()))
    dependency_plan = resolve_stage_dependencies(plan)
    malformed_dependency_plan = dependency_plan.model_copy(update={'dependencies': ()})

    with pytest.raises(WorkflowPlanningError, match='no dependency was resolved'):
        build_workflow_readiness_frontier(
            malformed_dependency_plan,
            _availability((_geometry_product(),)),
        )


def test_readiness_models_are_frozen() -> None:
    """Readiness models should be immutable data containers."""
    frontier = _frontier(
        _plan((_generate_stage(), _optimize_stage())),
        (_geometry_product(),),
    )
    stage_target = frontier.readiness_for_stage('stage_002')[0]
    requirement = stage_target.requirements[0]

    assert isinstance(frontier, WorkflowReadinessFrontier)
    assert isinstance(stage_target, StageTargetReadiness)
    assert isinstance(requirement, InputProductRequirement)

    with pytest.raises(ValidationError):
        frontier.stage_targets = ()  # type: ignore[misc]
    with pytest.raises(ValidationError):
        stage_target.target_id = 'conf_other'  # type: ignore[misc]
    with pytest.raises(ValidationError):
        requirement.producer_stage_id = 'stage_other'  # type: ignore[misc]


def test_readiness_model_validates_copied_identity_fields() -> None:
    """Manual readiness records should validate copied stage/target identity."""
    frontier = _frontier(_plan((_generate_stage(),)))
    stage_target = frontier.stage_targets[0]

    with pytest.raises(ValidationError, match='stage_id must match'):
        StageTargetReadiness(
            stage=stage_target.stage,
            stage_id='stage_other',
            stage_index=stage_target.stage_index,
            target=stage_target.target,
            target_scope=stage_target.target_scope,
            target_id=stage_target.target_id,
            requirements=stage_target.requirements,
        )
