"""Backend operation registry."""

from __future__ import annotations

from collections.abc import Iterable

from molsemble.backends.base import BackendOperation
from molsemble.core.ids import validate_id
from molsemble.core.models import StageRecord
from molsemble.workflow.stage_kinds import StageKind


class BackendRegistryError(ValueError):
    """Raised when backend operation registration or lookup fails."""


class BackendOperationRegistry:
    """In-memory registry of declarative backend operation contracts.

    Args:
        operations: Optional operations to register during construction.

    Raises:
        BackendRegistryError: If duplicate operation keys are provided.
    """

    def __init__(self, operations: Iterable[BackendOperation] = ()) -> None:
        self._operations: dict[tuple[str, str], BackendOperation] = {}
        for operation in operations:
            self.register(operation)

    def register(self, operation: BackendOperation) -> None:
        """Register one backend operation.

        Args:
            operation: Operation contract to register.

        Raises:
            BackendRegistryError: If the operation key is already registered.
        """
        key = (operation.backend, operation.operation)
        if key in self._operations:
            raise BackendRegistryError(
                f'duplicate backend operation: {operation.operation_key}'
            )
        self._operations[key] = operation

    def get(self, backend: str, operation: str) -> BackendOperation | None:
        """Return a registered backend operation if present.

        Args:
            backend: Backend name.
            operation: Backend-local operation name.

        Returns:
            Matching operation contract, or `None` when absent.
        """
        backend_name = validate_id(backend, field_name='backend')
        operation_name = validate_id(operation, field_name='operation')
        return self._operations.get((backend_name, operation_name))

    def require(self, backend: str, operation: str) -> BackendOperation:
        """Return a registered backend operation or raise a registry error.

        Args:
            backend: Backend name.
            operation: Backend-local operation name.

        Returns:
            Matching operation contract.

        Raises:
            BackendRegistryError: If the operation is not registered.
        """
        registered_operation = self.get(backend, operation)
        if registered_operation is None:
            raise BackendRegistryError(
                f'unknown backend operation: {backend}.{operation}'
            )
        return registered_operation

    def operations(self) -> tuple[BackendOperation, ...]:
        """Return all registered operations in registration order.

        Returns:
            Tuple of registered operation contracts.
        """
        return tuple(self._operations.values())

    def operations_for_stage_kind(
        self,
        stage_kind: StageKind | str,
    ) -> tuple[BackendOperation, ...]:
        """Return registered operations implementing a StageKind.

        Args:
            stage_kind: StageKind enum member or value string.

        Returns:
            Operations whose declared StageKind matches `stage_kind`.

        Raises:
            BackendRegistryError: If `stage_kind` is unknown.
        """
        normalized_stage_kind = _normalize_stage_kind(stage_kind)
        return tuple(
            operation
            for operation in self._operations.values()
            if operation.stage_kind is normalized_stage_kind
        )

    def validate_stage(self, stage: StageRecord) -> BackendOperation:
        """Validate a stage against a registered backend operation.

        Args:
            stage: Stage record to validate.

        Returns:
            Matching backend operation contract.

        Raises:
            BackendRegistryError: If backend/operation are missing, the
                operation is unknown, or the stage contract conflicts with the
                registered operation.
        """
        if stage.backend is None:
            raise BackendRegistryError(
                f'stage {stage.stage_id} does not declare a backend'
            )
        if stage.operation is None:
            raise BackendRegistryError(
                f'stage {stage.stage_id} does not declare an operation'
            )

        operation = self.require(stage.backend, stage.operation)
        if stage.kind != operation.stage_kind.value:
            raise BackendRegistryError(
                f'stage {stage.stage_id} kind {stage.kind!r} does not match '
                f'{operation.operation_key} StageKind '
                f'{operation.stage_kind.value!r}'
            )
        if stage.consumes and not _same_product_contract(
            stage.consumes,
            operation.consumes,
        ):
            raise BackendRegistryError(
                f'stage {stage.stage_id} consumes {stage.consumes!r} do not '
                f'match {operation.operation_key} consumes '
                f'{operation.consumes!r}'
            )
        if stage.produces and not _same_product_contract(
            stage.produces,
            operation.produces,
        ):
            raise BackendRegistryError(
                f'stage {stage.stage_id} produces {stage.produces!r} do not '
                f'match {operation.operation_key} produces '
                f'{operation.produces!r}'
            )
        return operation


def _same_product_contract(
    stage_products: tuple[object, ...],
    operation_products: tuple[object, ...],
) -> bool:
    """Return whether explicit stage products match operation products."""
    if len(stage_products) != len(set(stage_products)):
        return False
    return set(stage_products) == set(operation_products)


def _normalize_stage_kind(stage_kind: StageKind | str) -> StageKind:
    """Normalize a StageKind value.

    Args:
        stage_kind: StageKind enum member or value string.

    Returns:
        StageKind enum member.

    Raises:
        BackendRegistryError: If the value is not an accepted StageKind.
    """
    try:
        return StageKind(stage_kind)
    except ValueError as exc:
        raise BackendRegistryError(f'unknown StageKind: {stage_kind}') from exc


__all__ = ['BackendOperationRegistry', 'BackendRegistryError']
