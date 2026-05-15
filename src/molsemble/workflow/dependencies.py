"""Stage-level dependency resolution for workflow plans."""

from __future__ import annotations

from enum import StrEnum
from typing import Any, Self

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from molsemble.core.ids import validate_id
from molsemble.core.products import ProductType
from molsemble.workflow.errors import WorkflowPlanningError
from molsemble.workflow.planner import ResolvedStage, WorkflowPlan


class DependencyResolutionMode(StrEnum):
    """Policies for inferring stage-level product dependencies."""

    STRICT = 'strict'
    PIPELINE = 'pipeline'


class StageDependency(BaseModel):
    """Resolved stage-level dependency for one consumed ProductType.

    Args:
        consumer_stage_id: Stage identifier of the consuming stage.
        consumer_stage_index: Canonical index of the consuming stage.
        product_type: Product type consumed through this dependency.
        producer_stage_id: Stage identifier of the selected producing stage.
        producer_stage_index: Canonical index of the selected producing stage.
        resolution_mode: Dependency-resolution policy that selected the
            producer.
        candidate_producer_stage_ids: Earlier stage identifiers that produced
            this product type and were available as candidate producers.
        candidate_producer_stage_indexes: Canonical indexes corresponding to
            ``candidate_producer_stage_ids``.
    """

    model_config = ConfigDict(
        frozen=True,
        extra='forbid',
        use_enum_values=False,
    )

    consumer_stage_id: str
    consumer_stage_index: int = Field(ge=0)
    product_type: ProductType
    producer_stage_id: str
    producer_stage_index: int = Field(ge=0)
    resolution_mode: DependencyResolutionMode
    candidate_producer_stage_ids: tuple[str, ...] = Field(min_length=1)
    candidate_producer_stage_indexes: tuple[int, ...] = Field(min_length=1)

    @field_validator('consumer_stage_id', 'producer_stage_id', mode='after')
    @classmethod
    def _validate_stage_id(cls, value: str, info: Any) -> str:
        """Validate selected stage identifiers."""
        return validate_id(value, field_name=info.field_name)

    @field_validator('candidate_producer_stage_ids', mode='after')
    @classmethod
    def _validate_candidate_stage_ids(cls, values: tuple[str, ...]) -> tuple[str, ...]:
        """Validate candidate producer stage identifiers."""
        for value in values:
            validate_id(value, field_name='candidate_producer_stage_ids item')
        return values

    @field_validator('candidate_producer_stage_indexes', mode='after')
    @classmethod
    def _validate_candidate_stage_indexes(
        cls,
        values: tuple[int, ...],
    ) -> tuple[int, ...]:
        """Validate candidate producer stage indexes."""
        for value in values:
            if value < 0:
                raise ValueError(
                    'candidate_producer_stage_indexes values must be non-negative'
                )
        return values

    @model_validator(mode='after')
    def _validate_candidate_consistency(self) -> Self:
        """Validate that selected producer is present among candidates."""
        if len(self.candidate_producer_stage_ids) != len(
            self.candidate_producer_stage_indexes
        ):
            raise ValueError(
                'candidate producer stage IDs and indexes must have equal lengths'
            )

        candidate_pairs = tuple(
            zip(
                self.candidate_producer_stage_ids,
                self.candidate_producer_stage_indexes,
                strict=True,
            )
        )
        selected_pair = (self.producer_stage_id, self.producer_stage_index)
        if selected_pair not in candidate_pairs:
            raise ValueError('selected producer stage must be one of the candidates')
        return self


class WorkflowDependencyPlan(BaseModel):
    """Workflow plan with resolved stage-level dependencies.

    Args:
        workflow_plan: Backend-resolved workflow plan.
        resolution_mode: Dependency-resolution policy used for this plan.
        dependencies: Resolved product dependencies between stages.
    """

    model_config = ConfigDict(
        frozen=True,
        extra='forbid',
        use_enum_values=False,
    )

    workflow_plan: WorkflowPlan
    resolution_mode: DependencyResolutionMode
    dependencies: tuple[StageDependency, ...]


def resolve_stage_dependencies(
    workflow_plan: WorkflowPlan,
    *,
    mode: DependencyResolutionMode | str = DependencyResolutionMode.STRICT,
) -> WorkflowDependencyPlan:
    """Resolve stage-level product dependencies for a workflow plan.

    ``STRICT`` mode infers a dependency only when exactly one earlier stage
    produced the consumed product type. ``PIPELINE`` mode treats the ordered
    stage list as a linear refinement pipeline and selects the latest earlier
    producer, while preserving all candidate producer stages for inspection.

    Args:
        workflow_plan: Workflow plan produced by ``build_workflow_plan``.
        mode: Dependency-resolution policy.

    Returns:
        Workflow dependency plan containing resolved stage-level dependencies.

    Raises:
        WorkflowPlanningError: If dependencies cannot be resolved under the
            selected policy.
    """
    resolution_mode = _normalize_resolution_mode(mode)
    previous_producers: dict[ProductType, list[ResolvedStage]] = {}
    dependencies: list[StageDependency] = []

    for resolved_stage in workflow_plan.stages:
        for product_type in resolved_stage.consumes:
            candidate_stages = tuple(previous_producers.get(product_type, ()))
            producer = _select_producer(
                consumer=resolved_stage,
                product_type=product_type,
                candidate_stages=candidate_stages,
                resolution_mode=resolution_mode,
            )
            dependencies.append(
                _build_stage_dependency(
                    consumer=resolved_stage,
                    producer=producer,
                    product_type=product_type,
                    candidate_stages=candidate_stages,
                    resolution_mode=resolution_mode,
                )
            )

        for product_type in resolved_stage.produces:
            previous_producers.setdefault(product_type, []).append(resolved_stage)

    return WorkflowDependencyPlan(
        workflow_plan=workflow_plan,
        resolution_mode=resolution_mode,
        dependencies=tuple(dependencies),
    )


def _select_producer(
    *,
    consumer: ResolvedStage,
    product_type: ProductType,
    candidate_stages: tuple[ResolvedStage, ...],
    resolution_mode: DependencyResolutionMode,
) -> ResolvedStage:
    """Select a producer stage according to the resolution policy."""
    if not candidate_stages:
        raise WorkflowPlanningError(
            f'stage {consumer.stage.stage_id} consumes product type '
            f'{product_type.value!r}, but no earlier stage produces it'
        )

    if resolution_mode is DependencyResolutionMode.STRICT:
        if len(candidate_stages) > 1:
            joined_candidates = ', '.join(
                stage.stage.stage_id for stage in candidate_stages
            )
            raise WorkflowPlanningError(
                f'stage {consumer.stage.stage_id} consumes product type '
                f'{product_type.value!r}, but multiple earlier stages produce it: '
                f'{joined_candidates}; use pipeline resolution or explicit '
                f'dependency wiring when available'
            )
        return candidate_stages[0]

    if resolution_mode is DependencyResolutionMode.PIPELINE:
        return candidate_stages[-1]

    raise WorkflowPlanningError(
        f'unsupported dependency resolution mode: {resolution_mode}'
    )


def _build_stage_dependency(
    *,
    consumer: ResolvedStage,
    producer: ResolvedStage,
    product_type: ProductType,
    candidate_stages: tuple[ResolvedStage, ...],
    resolution_mode: DependencyResolutionMode,
) -> StageDependency:
    """Build a stage dependency record from resolved stages."""
    return StageDependency(
        consumer_stage_id=consumer.stage.stage_id,
        consumer_stage_index=consumer.stage.index,
        product_type=product_type,
        producer_stage_id=producer.stage.stage_id,
        producer_stage_index=producer.stage.index,
        resolution_mode=resolution_mode,
        candidate_producer_stage_ids=tuple(
            stage.stage.stage_id for stage in candidate_stages
        ),
        candidate_producer_stage_indexes=tuple(
            stage.stage.index for stage in candidate_stages
        ),
    )


def _normalize_resolution_mode(
    mode: DependencyResolutionMode | str,
) -> DependencyResolutionMode:
    """Normalize a dependency-resolution mode value."""
    try:
        return DependencyResolutionMode(mode)
    except ValueError as exc:
        raise WorkflowPlanningError(
            f'unknown dependency resolution mode: {mode!r}'
        ) from exc


__all__ = [
    'DependencyResolutionMode',
    'StageDependency',
    'WorkflowDependencyPlan',
    'resolve_stage_dependencies',
]
