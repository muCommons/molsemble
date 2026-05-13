"""Shared status vocabulary for molsemble records."""

from __future__ import annotations

from enum import StrEnum


class ExecutionStatus(StrEnum):
    """Status of a job or attempt execution."""

    PLANNED = 'planned'
    QUEUED = 'queued'
    RUNNING = 'running'
    COMPLETED = 'completed'
    FAILED = 'failed'
    BLOCKED = 'blocked'
    INTERRUPTED = 'interrupted'
    SKIPPED = 'skipped'


class ArtifactStatus(StrEnum):
    """Status of a physical artifact."""

    EXPECTED = 'expected'
    PRESENT = 'present'
    MISSING = 'missing'
    INCOMPLETE = 'incomplete'
    STALE = 'stale'
    INVALID = 'invalid'


class ParseStatus(StrEnum):
    """Status of parsing a tool output or stored artifact."""

    NOT_PARSED = 'not_parsed'
    PARSED = 'parsed'
    PARTIAL = 'partial'
    FAILED = 'failed'
    NOT_APPLICABLE = 'not_applicable'


class ValidationStatus(StrEnum):
    """Status of validation checks over records, products, or artifacts."""

    NOT_CHECKED = 'not_checked'
    VALID = 'valid'
    WARNING = 'warning'
    INVALID = 'invalid'
    FAILED = 'failed'


class ProductStatus(StrEnum):
    """Status of a semantic product."""

    PLANNED = 'planned'
    AVAILABLE = 'available'
    PARTIAL = 'partial'
    FAILED = 'failed'
    STALE = 'stale'
    INVALIDATED = 'invalidated'
    BLOCKED = 'blocked'


class WorkflowStatus(StrEnum):
    """Overall workflow/run status."""

    PLANNED = 'planned'
    RUNNING = 'running'
    COMPLETED = 'completed'
    COMPLETED_WITH_FAILURES = 'completed_with_failures'
    FAILED = 'failed'
    INTERRUPTED = 'interrupted'
    BLOCKED = 'blocked'


class FailureCategory(StrEnum):
    """High-level category for a failure or blocking condition."""

    NONE = 'none'
    INPUT = 'input'
    VALIDATION = 'validation'
    BACKEND = 'backend'
    EXECUTION = 'execution'
    PARSE = 'parse'
    ARTIFACT = 'artifact'
    STORAGE = 'storage'
    INTERNAL = 'internal'
    UNKNOWN = 'unknown'
