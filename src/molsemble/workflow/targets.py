"""Traversal-neutral execution target catalog for workflow planning."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any, Self

from pydantic import BaseModel, ConfigDict, field_validator, model_validator

from molsemble.core.ids import validate_id
from molsemble.core.models import ConformerRecord, EntryRecord, SystemRecord
from molsemble.core.products import ProductScope
from molsemble.workflow.errors import WorkflowPlanningError

_SUPPORTED_TARGET_SCOPES = frozenset(
    {
        ProductScope.ENTRY,
        ProductScope.SYSTEM,
        ProductScope.CONFORMER,
    }
)


class ExecutionTarget(BaseModel):
    """Concrete object that may be used as an execution target.

    Args:
        scope: Target scope represented by this object.
        target_id: Identifier used when creating jobs for this target.
        entry_id: Parent entry identifier when known.
        system_id: Parent system identifier when applicable.
        conformer_id: Conformer identifier for conformer targets.
    """

    model_config = ConfigDict(
        frozen=True,
        extra='forbid',
        use_enum_values=False,
    )

    scope: ProductScope
    target_id: str
    entry_id: str | None = None
    system_id: str | None = None
    conformer_id: str | None = None

    @field_validator('target_id', 'entry_id', 'system_id', 'conformer_id', mode='after')
    @classmethod
    def _validate_target_ids(cls, value: str | None, info: Any) -> str | None:
        """Validate target identifier fields."""
        if value is None:
            return value
        return validate_id(value, field_name=info.field_name)

    @model_validator(mode='after')
    def _validate_scope_context(self) -> Self:
        """Validate that target context matches its scope."""
        if self.scope not in _SUPPORTED_TARGET_SCOPES:
            raise ValueError(
                'execution targets support only entry, system, and conformer scopes'
            )

        if self.scope is ProductScope.ENTRY:
            if self.entry_id != self.target_id:
                raise ValueError('entry target must have entry_id equal to target_id')
            if self.system_id is not None or self.conformer_id is not None:
                raise ValueError(
                    'entry target must not define system_id or conformer_id'
                )

        if self.scope is ProductScope.SYSTEM:
            if self.entry_id is None:
                raise ValueError('system target must define entry_id')
            if self.system_id != self.target_id:
                raise ValueError('system target must have system_id equal to target_id')
            if self.conformer_id is not None:
                raise ValueError('system target must not define conformer_id')

        if self.scope is ProductScope.CONFORMER:
            if self.entry_id is None or self.system_id is None:
                raise ValueError('conformer target must define entry_id and system_id')
            if self.conformer_id != self.target_id:
                raise ValueError(
                    'conformer target must have conformer_id equal to target_id'
                )

        return self


class TargetCatalog(BaseModel):
    """Validated, traversal-neutral catalog of execution targets.

    Args:
        targets: Execution targets with resolved parent context.
    """

    model_config = ConfigDict(
        frozen=True,
        extra='forbid',
        use_enum_values=False,
    )

    targets: tuple[ExecutionTarget, ...] = ()

    @model_validator(mode='after')
    def _validate_unique_targets(self) -> Self:
        """Validate unique target identity pairs within the catalog."""
        pairs = tuple((target.scope, target.target_id) for target in self.targets)
        duplicates = _duplicates(pairs)
        if duplicates:
            joined_targets = ', '.join(
                f'{scope.value}:{target_id}' for scope, target_id in duplicates
            )
            raise ValueError(f'duplicate execution targets: {joined_targets}')
        return self

    def targets_for_scope(
        self,
        scope: ProductScope | str,
    ) -> tuple[ExecutionTarget, ...]:
        """Return targets with a supported execution scope.

        Args:
            scope: Target scope to filter by.

        Returns:
            Targets whose ``scope`` matches ``scope``.

        Raises:
            WorkflowPlanningError: If the scope is unknown or unsupported by the
                target catalog.
        """
        target_scope = _normalize_target_scope(scope)
        return tuple(target for target in self.targets if target.scope is target_scope)

    def targets_for_entry(self, entry_id: str) -> tuple[ExecutionTarget, ...]:
        """Return targets belonging to an entry.

        Args:
            entry_id: Entry identifier used to filter targets.

        Returns:
            Entry, system, and conformer targets associated with ``entry_id``.
        """
        valid_entry_id = validate_id(entry_id, field_name='entry_id')
        return tuple(
            target for target in self.targets if target.entry_id == valid_entry_id
        )

    def targets_for_system(self, system_id: str) -> tuple[ExecutionTarget, ...]:
        """Return targets belonging to a system.

        Args:
            system_id: System identifier used to filter targets.

        Returns:
            System and conformer targets associated with ``system_id``.
        """
        valid_system_id = validate_id(system_id, field_name='system_id')
        return tuple(
            target for target in self.targets if target.system_id == valid_system_id
        )


def build_target_catalog(
    entries: Iterable[EntryRecord],
    systems: Iterable[SystemRecord],
    conformers: Iterable[ConformerRecord] = (),
) -> TargetCatalog:
    """Build a traversal-neutral catalog from known core records.

    Args:
        entries: Entry records known to the workflow/run.
        systems: System records known to the workflow/run.
        conformers: Conformer records known to the workflow/run.

    Returns:
        Target catalog containing entry, system, and conformer targets with
        resolved parent context.

    Raises:
        WorkflowPlanningError: If record identifiers are duplicated or parent
            relationships are inconsistent.
    """
    entry_records = tuple(entries)
    system_records = tuple(systems)
    conformer_records = tuple(conformers)

    _validate_unique_record_ids(
        (entry.entry_id for entry in entry_records),
        field_name='entry_id',
    )
    _validate_unique_record_ids(
        (system.system_id for system in system_records),
        field_name='system_id',
    )
    _validate_unique_record_ids(
        (conformer.conformer_id for conformer in conformer_records),
        field_name='conformer_id',
    )

    entries_by_id = {entry.entry_id: entry for entry in entry_records}
    systems_by_id = {system.system_id: system for system in system_records}

    targets: list[ExecutionTarget] = []
    targets.extend(_entry_target(entry) for entry in entry_records)

    for system in system_records:
        if system.entry_id not in entries_by_id:
            raise WorkflowPlanningError(
                f'system {system.system_id} references missing entry '
                f'{system.entry_id!r}'
            )
        targets.append(_system_target(system))

    for conformer in conformer_records:
        system = systems_by_id.get(conformer.system_id)
        if system is None:
            raise WorkflowPlanningError(
                f'conformer {conformer.conformer_id} references missing system '
                f'{conformer.system_id!r}'
            )
        if conformer.entry_id is not None and conformer.entry_id != system.entry_id:
            raise WorkflowPlanningError(
                f'conformer {conformer.conformer_id} entry_id '
                f'{conformer.entry_id!r} does not match parent system entry_id '
                f'{system.entry_id!r}'
            )
        targets.append(_conformer_target(conformer, parent_system=system))

    return TargetCatalog(targets=tuple(targets))


def _entry_target(entry: EntryRecord) -> ExecutionTarget:
    """Build an entry execution target."""
    return ExecutionTarget(
        scope=ProductScope.ENTRY,
        target_id=entry.entry_id,
        entry_id=entry.entry_id,
    )


def _system_target(system: SystemRecord) -> ExecutionTarget:
    """Build a system execution target."""
    return ExecutionTarget(
        scope=ProductScope.SYSTEM,
        target_id=system.system_id,
        entry_id=system.entry_id,
        system_id=system.system_id,
    )


def _conformer_target(
    conformer: ConformerRecord,
    *,
    parent_system: SystemRecord,
) -> ExecutionTarget:
    """Build a conformer execution target with resolved parent context."""
    return ExecutionTarget(
        scope=ProductScope.CONFORMER,
        target_id=conformer.conformer_id,
        entry_id=parent_system.entry_id,
        system_id=conformer.system_id,
        conformer_id=conformer.conformer_id,
    )


def _validate_unique_record_ids(ids: Iterable[str], *, field_name: str) -> None:
    """Validate that record identifiers are unique."""
    id_values = tuple(ids)
    duplicates = _duplicates(id_values)
    if duplicates:
        joined_ids = ', '.join(duplicates)
        raise WorkflowPlanningError(f'duplicate {field_name} values: {joined_ids}')


def _normalize_target_scope(scope: ProductScope | str) -> ProductScope:
    """Normalize and validate target-catalog scope values."""
    try:
        target_scope = ProductScope(scope)
    except ValueError as exc:
        raise WorkflowPlanningError(f'unknown target scope: {scope!r}') from exc

    if target_scope not in _SUPPORTED_TARGET_SCOPES:
        raise WorkflowPlanningError(
            f'target catalog does not support {target_scope.value!r} targets'
        )
    return target_scope


def _duplicates(values: tuple[Any, ...]) -> tuple[Any, ...]:
    """Return duplicate values sorted by their string representation."""
    duplicates = {value for value in values if values.count(value) > 1}
    return tuple(sorted(duplicates, key=str))


__all__ = ['ExecutionTarget', 'TargetCatalog', 'build_target_catalog']
