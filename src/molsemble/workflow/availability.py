"""Product-instance availability lookup for workflow planning."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any, Self

from pydantic import BaseModel, ConfigDict, field_validator, model_validator

from molsemble.core.ids import validate_id
from molsemble.core.models import ProductRecord
from molsemble.core.products import ProductScope, ProductType
from molsemble.core.statuses import ProductStatus
from molsemble.workflow.errors import WorkflowPlanningError
from molsemble.workflow.targets import ExecutionTarget, TargetCatalog

_TARGET_AWARE_SCOPES = frozenset(
    {
        ProductScope.ENTRY,
        ProductScope.SYSTEM,
        ProductScope.CONFORMER,
    }
)


class ProductAvailabilityIndex(BaseModel):
    """Traversal-neutral lookup over known product records.

    The index answers whether already-known product instances are available for
    exact entry, system, or conformer execution targets. It does not expand jobs,
    choose between multiple matching inputs, mutate storage, or implement
    readiness policy.

    Args:
        target_catalog: Catalog of known execution targets.
        products: Product records known to the current workflow/run snapshot.
    """

    model_config = ConfigDict(
        frozen=True,
        extra='forbid',
        use_enum_values=False,
    )

    target_catalog: TargetCatalog
    products: tuple[ProductRecord, ...] = ()

    @field_validator('products', mode='after')
    @classmethod
    def _validate_unique_product_ids(
        cls,
        products: tuple[ProductRecord, ...],
    ) -> tuple[ProductRecord, ...]:
        """Validate that product identifiers are unique within the index."""
        product_ids = tuple(product.product_id for product in products)
        duplicates = _duplicates(product_ids)
        if duplicates:
            joined_ids = ', '.join(duplicates)
            raise ValueError(f'duplicate product_id values: {joined_ids}')
        return products

    @model_validator(mode='after')
    def _validate_available_product_targets(self) -> Self:
        """Validate target context for available target-scoped products."""
        for product in self.products:
            if product.status is not ProductStatus.AVAILABLE:
                continue
            if product.scope not in _TARGET_AWARE_SCOPES:
                continue
            _validate_target_scoped_product_context(product)
            _validate_product_target_membership(product, self.target_catalog)
        return self

    def available_products_for_target(
        self,
        target: ExecutionTarget,
        *,
        product_type: ProductType | str | None = None,
        producer_stage_id: str | None = None,
    ) -> tuple[ProductRecord, ...]:
        """Return available products that exactly match an execution target.

        Args:
            target: Execution target to match exactly by scope and identifiers.
            product_type: Optional semantic product type filter.
            producer_stage_id: Optional producer stage identifier filter.

        Returns:
            Available product records matching ``target`` and optional filters,
            preserving the order in which products were supplied to the index.

        Raises:
            WorkflowPlanningError: If ``target`` is not present in the target
                catalog or if a filter value is unknown/invalid.
        """
        catalog_target = _require_catalog_target(target, self.target_catalog)
        normalized_product_type = _normalize_product_type(product_type)
        normalized_stage_id = _normalize_optional_stage_id(producer_stage_id)

        return tuple(
            product
            for product in self.products
            if _is_available_target_product(product)
            and _product_matches_target(product, catalog_target)
            and _product_matches_type(product, normalized_product_type)
            and _product_matches_stage(product, normalized_stage_id)
        )

    def available_products_for_target_id(
        self,
        scope: ProductScope | str,
        target_id: str,
        *,
        product_type: ProductType | str | None = None,
        producer_stage_id: str | None = None,
    ) -> tuple[ProductRecord, ...]:
        """Return available products for a target identified by scope and ID.

        Args:
            scope: Execution target scope.
            target_id: Target identifier within ``scope``.
            product_type: Optional semantic product type filter.
            producer_stage_id: Optional producer stage identifier filter.

        Returns:
            Available product records matching the catalog target and optional
            filters.

        Raises:
            WorkflowPlanningError: If the target or filter values are invalid.
        """
        target = _require_catalog_target_by_id(scope, target_id, self.target_catalog)
        return self.available_products_for_target(
            target,
            product_type=product_type,
            producer_stage_id=producer_stage_id,
        )

    def has_available_product(
        self,
        target: ExecutionTarget,
        *,
        product_type: ProductType | str | None = None,
        producer_stage_id: str | None = None,
    ) -> bool:
        """Return whether at least one available product matches a target.

        Args:
            target: Execution target to match exactly by scope and identifiers.
            product_type: Optional semantic product type filter.
            producer_stage_id: Optional producer stage identifier filter.

        Returns:
            ``True`` when at least one matching product is available.

        Raises:
            WorkflowPlanningError: If ``target`` is not present in the target
                catalog or if a filter value is unknown/invalid.
        """
        return bool(
            self.available_products_for_target(
                target,
                product_type=product_type,
                producer_stage_id=producer_stage_id,
            )
        )


def build_product_availability_index(
    products: Iterable[ProductRecord],
    target_catalog: TargetCatalog,
) -> ProductAvailabilityIndex:
    """Build an in-memory product availability index.

    Args:
        products: Product records known to the current workflow/run snapshot.
        target_catalog: Catalog of known execution targets.

    Returns:
        Product availability index for target-aware workflow queries.
    """
    return ProductAvailabilityIndex(
        target_catalog=target_catalog,
        products=tuple(products),
    )


def _is_available_target_product(product: ProductRecord) -> bool:
    """Return whether a product can participate in target-aware lookup."""
    return (
        product.status is ProductStatus.AVAILABLE
        and product.scope in _TARGET_AWARE_SCOPES
    )


def _product_matches_target(
    product: ProductRecord,
    target: ExecutionTarget,
) -> bool:
    """Return whether a product exactly matches a target."""
    if product.scope is not target.scope:
        return False

    if target.scope is ProductScope.ENTRY:
        return product.entry_id == target.entry_id

    if target.scope is ProductScope.SYSTEM:
        return (
            product.entry_id == target.entry_id
            and product.system_id == target.system_id
        )

    if target.scope is ProductScope.CONFORMER:
        return (
            product.entry_id == target.entry_id
            and product.system_id == target.system_id
            and product.conformer_id == target.conformer_id
        )

    return False


def _product_matches_type(
    product: ProductRecord,
    product_type: ProductType | None,
) -> bool:
    """Return whether a product matches an optional product-type filter."""
    return product_type is None or product.product_type is product_type


def _product_matches_stage(
    product: ProductRecord,
    producer_stage_id: str | None,
) -> bool:
    """Return whether a product matches an optional producer-stage filter."""
    return producer_stage_id is None or product.stage_id == producer_stage_id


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
    target_scope = _normalize_target_scope(scope)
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


def _validate_target_scoped_product_context(product: ProductRecord) -> None:
    """Validate identifier context for an available target-scoped product."""
    if product.scope is ProductScope.ENTRY:
        if product.entry_id is None:
            raise WorkflowPlanningError(
                f'available product {product.product_id} with entry scope must '
                'define entry_id'
            )
        if product.system_id is not None or product.conformer_id is not None:
            raise WorkflowPlanningError(
                f'available product {product.product_id} with entry scope must '
                'not define system_id or conformer_id'
            )
        return

    if product.scope is ProductScope.SYSTEM:
        if product.entry_id is None or product.system_id is None:
            raise WorkflowPlanningError(
                f'available product {product.product_id} with system scope must '
                'define entry_id and system_id'
            )
        if product.conformer_id is not None:
            raise WorkflowPlanningError(
                f'available product {product.product_id} with system scope must '
                'not define conformer_id'
            )
        return

    if product.scope is ProductScope.CONFORMER:
        if (
            product.entry_id is None
            or product.system_id is None
            or product.conformer_id is None
        ):
            raise WorkflowPlanningError(
                f'available product {product.product_id} with conformer scope '
                'must define entry_id, system_id, and conformer_id'
            )


def _validate_product_target_membership(
    product: ProductRecord,
    target_catalog: TargetCatalog,
) -> None:
    """Validate that a target-scoped product references a catalog target."""
    target_id = _target_id_for_product(product)
    catalog_target = _find_catalog_target(product.scope, target_id, target_catalog)
    if catalog_target is None:
        raise WorkflowPlanningError(
            f'available product {product.product_id} references unknown target '
            f'{product.scope.value}:{target_id}'
        )

    if not _product_matches_target(product, catalog_target):
        raise WorkflowPlanningError(
            f'available product {product.product_id} context does not match '
            f'catalog target {product.scope.value}:{target_id}'
        )


def _target_id_for_product(product: ProductRecord) -> str:
    """Return the target identifier implied by product scope."""
    if product.scope is ProductScope.ENTRY:
        assert product.entry_id is not None
        return product.entry_id
    if product.scope is ProductScope.SYSTEM:
        assert product.system_id is not None
        return product.system_id
    if product.scope is ProductScope.CONFORMER:
        assert product.conformer_id is not None
        return product.conformer_id
    raise WorkflowPlanningError(
        f'product {product.product_id} has unsupported target scope '
        f'{product.scope.value!r}'
    )


def _normalize_product_type(
    product_type: ProductType | str | None,
) -> ProductType | None:
    """Normalize optional product-type filters."""
    if product_type is None:
        return None
    try:
        return ProductType(product_type)
    except ValueError as exc:
        raise WorkflowPlanningError(
            f'unknown product type: {product_type!r}'
        ) from exc


def _normalize_target_scope(scope: ProductScope | str) -> ProductScope:
    """Normalize and validate target-aware product scopes."""
    try:
        target_scope = ProductScope(scope)
    except ValueError as exc:
        raise WorkflowPlanningError(f'unknown target scope: {scope!r}') from exc

    if target_scope not in _TARGET_AWARE_SCOPES:
        raise WorkflowPlanningError(
            f'product availability lookup does not support {target_scope.value!r} '
            'targets'
        )
    return target_scope


def _normalize_optional_stage_id(stage_id: str | None) -> str | None:
    """Validate an optional producer stage identifier."""
    if stage_id is None:
        return None
    return validate_id(stage_id, field_name='producer_stage_id')


def _duplicates(values: tuple[Any, ...]) -> tuple[Any, ...]:
    """Return duplicate values sorted by their string representation."""
    duplicates = {value for value in values if values.count(value) > 1}
    return tuple(sorted(duplicates, key=str))


__all__ = [
    'ProductAvailabilityIndex',
    'build_product_availability_index',
]
