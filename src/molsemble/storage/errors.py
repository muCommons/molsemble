"""Storage-layer exceptions for molsemble."""

from __future__ import annotations


class StorageError(ValueError):
    """Raised when a run directory or storage object is invalid."""
