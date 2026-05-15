"""Target-aware workflow readiness frontier calculation."""

from __future__ import annotations

from typing import Any, Self

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from molsemble.core.ids import validate_id
from molsemble.core.models import ProductRecord
from molsemble.core.products import ProductScope, ProductType
from molsemble.core.statuses import ProductStatus
from molsemble.workflow.availability import ProductAvailabilityIndex
from molsemble.workflow.dependencies import StageDependency, WorkflowDependencyPlan
from molsemble.workflow.errors import WorkflowPlanningError
from molsemble.workflow.planner import ResolvedStage
from molsemble.workflow.targets import ExecutionTarget, TargetCatalog


class InputProductRequirement(BaseModel):
    """Available-input requirement for one consumed product type.

    Args:
        product_type: Product type required by the consuming stage.
        producer_stage_id: Selected producer stage identifier.
        producer_stage_index: Canonical index of the selected producer stage.
        candidate_producer_stage_ids: Candidate producer stages considered by
            dependency resolution.
        candidate_producer_stage_indexes: Canonical indexes corresponding to
            ``candidate_producer_stage_ids``.
        available_products: Available products matching the exact execution
            target, product type, and selected producer stage.
    """

    model_config = ConfigDict(
        frozen=True,
        extra='forbid',
        use_enum_values=False,
    )

    product_type: ProductType
    producer_stage_id: str
    producer_stage_index: int = Field(ge=0)
    candidate_producer_stage_ids: tuple[str, ...] = Field(min_length=1)
    candidate_producer_stage_indexes: tuple[int, ...] = Field(min_length=1)
    available_products: tuple[ProductRecord, ...] = ()

    @field_validator('producer_stage_id', mode='after')
    @classmethod
    def _validate_producer_stage_id(cls, value: str) -> str:
        """Validate the selected producer stage identifier."""
        return validate_id(value, field_name='producer_stage_id')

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
        """Validate candidate producer consistency."""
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

        for product in self.available_products:
            if product.status is not ProductStatus.AVAILABLE:
                raise ValueError('available products must have available status')
            if product.product_type is not self.product_type:
                raise ValueError(
                    'available products must match the required product type'
                )
            if product.stage_id != self.producer_stage_id:
                raise ValueError(
                    'available products must match the selected producer stage'
                )
        return self

    @property
    def is_satisfied(self) -> bool:
        """Return whether at least one matching input product is available.

        Returns:
            ``True`` when the requirement has one or more matching products.
        """
        return bool(self.available_products)

    @property
    def available_product_ids(self) -> tuple[str, ...]:
        """Return IDs of matching available input products.

        Returns:
            Product identifiers preserving availability-index order.
        """
        return tuple(product.product_id for product in self.available_products)


class StageTargetReadiness(BaseModel):
    """Input-readiness state for one stage-target pair.

    Args:
        stage: Resolved workflow stage being considered.
        stage_id: Stage identifier copied for direct querying.
        stage_index: Canonical stage index copied for direct querying.
        target: Execution target considered for this stage.
        target_scope: Target scope copied for direct querying.
        target_id: Target identifier copied for direct querying.
        requirements: Product-input requirements for this stage-target pair.
    """

    model_config = ConfigDict(
        frozen=True,
        extra='forbid',
        use_enum_values=False,
    )

    stage: ResolvedStage
    stage_id: str
    stage_index: int = Field(ge=0)
    target: ExecutionTarget
    target_scope: ProductScope
    target_id: str
    requirements: tuple[InputProductRequirement, ...] = ()

    @field_validator('stage_id', 'target_id', mode='after')
    @classmethod
    def _validate_ids(cls, value: str, info: Any) -> str:
        """Validate copied stage and target identifiers."""
        return validate_id(value, field_name=info.field_name)

    @model_validator(mode='after')
    def _validate_stage_and_target_copies(self) -> Self:
        """Validate copied stage and target identity fields."""
        if self.stage_id != self.stage.stage.stage_id:
            raise ValueError('stage_id must match stage.stage.stage_id')
        if self.stage_index != self.stage.stage.index:
            raise ValueError('stage_index must match stage.stage.index')
        if self.target_scope is not self.target.scope:
            raise ValueError('target_scope must match target.scope')
        if self.target_id != self.target.target_id:
            raise ValueError('target_id must match target.target_id')
        if self.target_scope is not self.stage.operation.target_scope:
            raise ValueError('target_scope must match stage operation target_scope')

        requirement_types = tuple(
            requirement.product_type for requirement in self.requirements
        )
        if requirement_types != self.stage.consumes:
            raise ValueError('requirements must match stage consumed product types')
        return self

    @property
    def is_ready(self) -> bool:
        """Return whether all consumed-input requirements are satisfied.

        Returns:
            ``True`` for no-input stages or when every required product type has
            at least one matching available input product.
        """
        return all(requirement.is_satisfied for requirement in self.requirements)

    @property
    def missing_product_types(self) -> tuple[ProductType, ...]:
        """Return consumed product types that have no available input product.

        Returns:
            Product types with unsatisfied input requirements, preserving stage
            consume-contract order.
        """
        return tuple(
            requirement.product_type
            for requirement in self.requirements
            if not requirement.is_satisfied
        )


class WorkflowReadinessFrontier(BaseModel):
    """Input-readiness frontier for a workflow snapshot.

    Args:
        dependency_plan: Stage-level dependency plan used to select producers.
        availability_index: Product availability snapshot used for input lookup.
        stage_targets: Readiness records for all currently known stage-target
            pairs covered by this frontier.
    """

    model_config = ConfigDict(
        frozen=True,
        extra='forbid',
        use_enum_values=False,
    )

    dependency_plan: WorkflowDependencyPlan
    availability_index: ProductAvailabilityIndex
    stage_targets: tuple[StageTargetReadiness, ...] = ()

    @model_validator(mode='after')
    def _validate_stage_target_consistency(self) -> Self:
        """Validate frontier stage-target records against supplied snapshots."""
        plan_stages = {
            stage.stage.stage_id: stage
            for stage in self.dependency_plan.workflow_plan.stages
        }
        catalog_targets = {
            (target.scope, target.target_id): target
            for target in self.availability_index.target_catalog.targets
        }
        pairs: list[tuple[str, ProductScope, str]] = []

        for stage_target in self.stage_targets:
            if plan_stages.get(stage_target.stage_id) != stage_target.stage:
                raise ValueError(
                    'stage_targets contain a stage absent from the plan'
                )

            target_key = (stage_target.target_scope, stage_target.target_id)
            if catalog_targets.get(target_key) != stage_target.target:
                raise ValueError(
                    'stage_targets contain a target absent from the catalog'
                )

            pairs.append(
                (
                    stage_target.stage_id,
                    stage_target.target_scope,
                    stage_target.target_id,
                )
            )

        duplicates = _duplicates(tuple(pairs))
        if duplicates:
            joined_pairs = ', '.join(
                f'{stage_id}:{scope.value}:{target_id}'
                for stage_id, scope, target_id in duplicates
            )
            raise ValueError(
                'duplicate stage-target readiness records: '
                f'{joined_pairs}'
            )
        return self

    def ready_stage_targets(self) -> tuple[StageTargetReadiness, ...]:
        """Return stage-target pairs whose input requirements are satisfied.

        Returns:
            Ready stage-target records in canonical frontier order.
        """
        return tuple(
            stage_target
            for stage_target in self.stage_targets
            if stage_target.is_ready
        )

    def blocked_stage_targets(self) -> tuple[StageTargetReadiness, ...]:
        """Return stage-target pairs missing one or more input products.

        Returns:
            Blocked stage-target records in canonical frontier order.
        """
        return tuple(
            stage_target
            for stage_target in self.stage_targets
            if not stage_target.is_ready
        )

    def readiness_for_stage(self, stage_id: str) -> tuple[StageTargetReadiness, ...]:
        """Return readiness records for one stage.

        Args:
            stage_id: Stage identifier to filter by.

        Returns:
            Matching readiness records in target-catalog order.

        Raises:
            WorkflowPlanningError: If ``stage_id`` is invalid or absent from the
                workflow plan.
        """
        valid_stage_id = validate_id(stage_id, field_name='stage_id')
        if not any(
            stage.stage.stage_id == valid_stage_id
            for stage in self.dependency_plan.workflow_plan.stages
        ):
            raise WorkflowPlanningError(
                f'stage {valid_stage_id!r} is not present in the workflow plan'
            )
        return tuple(
            stage_target
            for stage_target in self.stage_targets
            if stage_target.stage_id == valid_stage_id
        )

    def readiness_for_target(
        self,
        target: ExecutionTarget,
    ) -> tuple[StageTargetReadiness, ...]:
        """Return readiness records for one execution target.

        Args:
            target: Execution target to filter by.

        Returns:
            Matching readiness records in workflow stage order.

        Raises:
            WorkflowPlanningError: If ``target`` is not present in the target
                catalog or its context differs from the catalog snapshot.
        """
        catalog_target = _require_catalog_target(
            target,
            self.availability_index.target_catalog,
        )
        return tuple(
            stage_target
            for stage_target in self.stage_targets
            if stage_target.target == catalog_target
        )

    def readiness_for_target_id(
        self,
        scope: ProductScope | str,
        target_id: str,
    ) -> tuple[StageTargetReadiness, ...]:
        """Return readiness records for one target scope and identifier.

        Args:
            scope: Execution target scope.
            target_id: Target identifier within ``scope``.

        Returns:
            Matching readiness records in workflow stage order.

        Raises:
            WorkflowPlanningError: If the target is invalid or absent from the
                catalog snapshot.
        """
        target = _require_catalog_target_by_id(
            scope,
            target_id,
            self.availability_index.target_catalog,
        )
        return self.readiness_for_target(target)


def build_workflow_readiness_frontier(
    dependency_plan: WorkflowDependencyPlan,
    availability_index: ProductAvailabilityIndex,
) -> WorkflowReadinessFrontier:
    """Build a target-aware workflow input-readiness frontier.

    Args:
        dependency_plan: Stage-level dependency plan selecting producer stages
            for consumed product types.
        availability_index: Target-aware product availability snapshot.

    Returns:
        Input-readiness frontier for all current stage-target pairs.

    Raises:
        WorkflowPlanningError: If a consuming stage lacks a resolved dependency
            for one of its consumed product types, or if a stage targets an
            unsupported target-catalog scope.
    """
    dependency_by_stage_and_product = _index_dependencies(dependency_plan)
    stage_targets: list[StageTargetReadiness] = []

    for stage in dependency_plan.workflow_plan.stages:
        targets = _targets_for_stage(stage, availability_index.target_catalog)
        for target in targets:
            requirements = _requirements_for_stage_target(
                stage=stage,
                target=target,
                dependency_by_stage_and_product=dependency_by_stage_and_product,
                availability_index=availability_index,
            )
            stage_targets.append(
                StageTargetReadiness(
                    stage=stage,
                    stage_id=stage.stage.stage_id,
                    stage_index=stage.stage.index,
                    target=target,
                    target_scope=target.scope,
                    target_id=target.target_id,
                    requirements=requirements,
                )
            )

    return WorkflowReadinessFrontier(
        dependency_plan=dependency_plan,
        availability_index=availability_index,
        stage_targets=tuple(stage_targets),
    )


def _targets_for_stage(
    stage: ResolvedStage,
    target_catalog: TargetCatalog,
) -> tuple[ExecutionTarget, ...]:
    """Return current execution targets for a stage."""
    try:
        return target_catalog.targets_for_scope(stage.operation.target_scope)
    except WorkflowPlanningError as exc:
        raise WorkflowPlanningError(
            f'stage {stage.stage.stage_id} targets unsupported scope '
            f'{stage.operation.target_scope.value!r}'
        ) from exc


def _requirements_for_stage_target(
    *,
    stage: ResolvedStage,
    target: ExecutionTarget,
    dependency_by_stage_and_product: dict[tuple[str, ProductType], StageDependency],
    availability_index: ProductAvailabilityIndex,
) -> tuple[InputProductRequirement, ...]:
    """Build input requirements for one stage-target pair."""
    requirements: list[InputProductRequirement] = []
    for product_type in stage.consumes:
        dependency = _require_stage_dependency(
            stage=stage,
            product_type=product_type,
            dependency_by_stage_and_product=dependency_by_stage_and_product,
        )
        matching_products = availability_index.available_products_for_target(
            target,
            product_type=product_type,
            producer_stage_id=dependency.producer_stage_id,
        )
        requirements.append(
            InputProductRequirement(
                product_type=product_type,
                producer_stage_id=dependency.producer_stage_id,
                producer_stage_index=dependency.producer_stage_index,
                candidate_producer_stage_ids=dependency.candidate_producer_stage_ids,
                candidate_producer_stage_indexes=(
                    dependency.candidate_producer_stage_indexes
                ),
                available_products=matching_products,
            )
        )
    return tuple(requirements)


def _index_dependencies(
    dependency_plan: WorkflowDependencyPlan,
) -> dict[tuple[str, ProductType], StageDependency]:
    """Index dependencies by consumer stage and product type."""
    indexed: dict[tuple[str, ProductType], StageDependency] = {}
    for dependency in dependency_plan.dependencies:
        key = (dependency.consumer_stage_id, dependency.product_type)
        if key in indexed:
            raise WorkflowPlanningError(
                f'duplicate dependency for stage {dependency.consumer_stage_id} '
                f'and product type {dependency.product_type.value!r}'
            )
        indexed[key] = dependency
    return indexed


def _require_stage_dependency(
    *,
    stage: ResolvedStage,
    product_type: ProductType,
    dependency_by_stage_and_product: dict[tuple[str, ProductType], StageDependency],
) -> StageDependency:
    """Return the dependency selected for a consumed product type."""
    key = (stage.stage.stage_id, product_type)
    dependency = dependency_by_stage_and_product.get(key)
    if dependency is None:
        raise WorkflowPlanningError(
            f'stage {stage.stage.stage_id} consumes product type '
            f'{product_type.value!r}, but no dependency was resolved for it'
        )
    return dependency


def _require_catalog_target(
    target: ExecutionTarget,
    target_catalog: TargetCatalog,
) -> ExecutionTarget:
    """Return a catalog target matching ``target`` exactly."""
    catalog_target = _find_catalog_target(
        target.scope,
        target.target_id,
        target_catalog,
    )
    if catalog_target is None:
        raise WorkflowPlanningError(
            f'target {target.scope.value}:{target.target_id} is not present in '
            'the target catalog'
        )
    if catalog_target != target:
        raise WorkflowPlanningError(
            f'target {target.scope.value}:{target.target_id} context does not '
            'match the target catalog'
        )
    return catalog_target


def _require_catalog_target_by_id(
    scope: ProductScope | str,
    target_id: str,
    target_catalog: TargetCatalog,
) -> ExecutionTarget:
    """Return a catalog target by scope and target identifier."""
    target_scope = _normalize_target_scope(scope, target_catalog)
    valid_target_id = validate_id(target_id, field_name='target_id')
    catalog_target = _find_catalog_target(
        target_scope,
        valid_target_id,
        target_catalog,
    )
    if catalog_target is None:
        raise WorkflowPlanningError(
            f'target {target_scope.value}:{valid_target_id} is not present in '
            'the target catalog'
        )
    return catalog_target


def _find_catalog_target(
    scope: ProductScope,
    target_id: str,
    target_catalog: TargetCatalog,
) -> ExecutionTarget | None:
    """Find a target in the target catalog by identity."""
    for target in target_catalog.targets:
        if target.scope is scope and target.target_id == target_id:
            return target
    return None


def _normalize_target_scope(
    scope: ProductScope | str,
    target_catalog: TargetCatalog,
) -> ProductScope:
    """Normalize target-catalog scope values for readiness lookup."""
    try:
        target_scope = ProductScope(scope)
    except ValueError as exc:
        raise WorkflowPlanningError(f'unknown target scope: {scope!r}') from exc

    target_catalog.targets_for_scope(target_scope)
    return target_scope


def _duplicates(values: tuple[Any, ...]) -> tuple[Any, ...]:
    """Return duplicate values sorted by their string representation."""
    duplicates = {value for value in values if values.count(value) > 1}
    return tuple(sorted(duplicates, key=str))


__all__ = [
    'InputProductRequirement',
    'StageTargetReadiness',
    'WorkflowReadinessFrontier',
    'build_workflow_readiness_frontier',
]
