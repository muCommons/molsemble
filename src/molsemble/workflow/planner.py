"""Workflow planning helpers for backend-resolved stage contracts."""

from __future__ import annotations

from collections.abc import Iterable

from pydantic import BaseModel, ConfigDict

from molsemble.backends.base import BackendOperation
from molsemble.backends.registry import BackendOperationRegistry, BackendRegistryError
from molsemble.core.models import StageRecord, WorkflowRecord
from molsemble.core.products import ProductType
from molsemble.workflow.errors import WorkflowPlanningError


class ResolvedStage(BaseModel):
    """Stage resolved against a registered backend operation.

    Args:
        stage: Original backend-neutral stage record.
        operation: Registered backend operation matching the stage.
        consumes: Effective product types consumed by the stage.
        produces: Effective product types produced by the stage.
    """

    model_config = ConfigDict(
        frozen=True,
        extra='forbid',
        use_enum_values=False,
    )

    stage: StageRecord
    operation: BackendOperation
    consumes: tuple[ProductType, ...] = ()
    produces: tuple[ProductType, ...] = ()


class WorkflowPlan(BaseModel):
    """Workflow record with backend-resolved stages.

    Args:
        workflow: Workflow snapshot record.
        stages: Stages resolved in canonical workflow order.
    """

    model_config = ConfigDict(
        frozen=True,
        extra='forbid',
        use_enum_values=False,
    )

    workflow: WorkflowRecord
    stages: tuple[ResolvedStage, ...]


def build_workflow_plan(
    workflow: WorkflowRecord,
    stages: Iterable[StageRecord],
    backend_registry: BackendOperationRegistry,
) -> WorkflowPlan:
    """Resolve workflow stages against registered backend operations.

    The planner canonicalizes stages by ``StageRecord.index``, validates stage
    identity and operation contracts, fills omitted consumes/produces contracts
    from backend operations, and checks that consumed product types are produced
    by earlier stages.

    Args:
        workflow: Workflow record being planned.
        stages: Stage records belonging to ``workflow``.
        backend_registry: Registry containing backend operation declarations.

    Returns:
        In-memory workflow plan with backend-resolved stages.

    Raises:
        WorkflowPlanningError: If the workflow cannot be resolved into a
            coherent plan.
    """
    stage_records = tuple(stages)
    if not stage_records:
        raise WorkflowPlanningError(
            f'workflow {workflow.workflow_id} must contain at least one stage'
        )

    _validate_stage_workflow_ids(workflow, stage_records)
    _validate_unique_stage_ids(stage_records)
    _validate_unique_stage_indexes(stage_records)

    sorted_stages = tuple(sorted(stage_records, key=lambda stage: stage.index))
    _validate_contiguous_stage_indexes(workflow, sorted_stages)

    resolved_stages = tuple(
        _resolve_stage(stage, backend_registry) for stage in sorted_stages
    )
    _validate_product_availability(resolved_stages)

    return WorkflowPlan(workflow=workflow, stages=resolved_stages)


def _resolve_stage(
    stage: StageRecord,
    backend_registry: BackendOperationRegistry,
) -> ResolvedStage:
    """Resolve one stage against the backend operation registry."""
    try:
        operation = backend_registry.validate_stage(stage)
    except BackendRegistryError as exc:
        raise WorkflowPlanningError(
            f'stage {stage.stage_id} cannot be resolved: {exc}'
        ) from exc

    consumes = _effective_product_contract(stage.consumes, operation.consumes)
    produces = _effective_product_contract(stage.produces, operation.produces)
    return ResolvedStage(
        stage=stage,
        operation=operation,
        consumes=consumes,
        produces=produces,
    )


def _effective_product_contract(
    stage_products: tuple[ProductType, ...],
    operation_products: tuple[ProductType, ...],
) -> tuple[ProductType, ...]:
    """Return effective products normalized to backend-operation order."""
    if not stage_products:
        return operation_products
    stage_product_set = set(stage_products)
    return tuple(
        product for product in operation_products if product in stage_product_set
    )


def _validate_stage_workflow_ids(
    workflow: WorkflowRecord,
    stages: tuple[StageRecord, ...],
) -> None:
    """Validate that all stages belong to the planned workflow."""
    for stage in stages:
        if stage.workflow_id != workflow.workflow_id:
            raise WorkflowPlanningError(
                f'stage {stage.stage_id} belongs to workflow '
                f'{stage.workflow_id!r}, not {workflow.workflow_id!r}'
            )


def _validate_unique_stage_ids(stages: tuple[StageRecord, ...]) -> None:
    """Validate that stage identifiers are unique."""
    stage_ids = tuple(stage.stage_id for stage in stages)
    duplicates = _duplicates(stage_ids)
    if duplicates:
        joined_ids = ', '.join(duplicates)
        raise WorkflowPlanningError(f'duplicate stage_id values: {joined_ids}')


def _validate_unique_stage_indexes(stages: tuple[StageRecord, ...]) -> None:
    """Validate that stage indexes are unique."""
    indexes = tuple(stage.index for stage in stages)
    duplicates = _duplicates(indexes)
    if duplicates:
        joined_indexes = ', '.join(str(index) for index in duplicates)
        raise WorkflowPlanningError(
            f'duplicate stage index values: {joined_indexes}'
        )


def _validate_contiguous_stage_indexes(
    workflow: WorkflowRecord,
    stages: tuple[StageRecord, ...],
) -> None:
    """Validate that stage indexes are zero-based and contiguous."""
    actual_indexes = tuple(stage.index for stage in stages)
    expected_indexes = tuple(range(len(stages)))
    if actual_indexes != expected_indexes:
        raise WorkflowPlanningError(
            f'workflow {workflow.workflow_id} stage indexes must be '
            f'contiguous from 0; got {actual_indexes!r}'
        )


def _validate_product_availability(stages: tuple[ResolvedStage, ...]) -> None:
    """Validate coarse upstream product-type availability."""
    available_products: set[ProductType] = set()
    for resolved_stage in stages:
        missing_products = tuple(
            product
            for product in resolved_stage.consumes
            if product not in available_products
        )
        if missing_products:
            joined_products = ', '.join(product.value for product in missing_products)
            raise WorkflowPlanningError(
                f'stage {resolved_stage.stage.stage_id} consumes product types '
                f'not produced by earlier stages: {joined_products}'
            )
        available_products.update(resolved_stage.produces)


def _duplicates(values: tuple[object, ...]) -> tuple[object, ...]:
    """Return duplicate values sorted by their string representation."""
    duplicates = {value for value in values if values.count(value) > 1}
    return tuple(sorted(duplicates, key=str))


__all__ = ['ResolvedStage', 'WorkflowPlan', 'build_workflow_plan']
