"""Identifier helpers for backend-neutral molsemble records."""

from __future__ import annotations

DEFAULT_ID_WIDTH = 6


def validate_id(value: str, *, field_name: str = 'id') -> str:
    """Validate and normalize a non-empty string identifier.

    Args:
        value: Identifier value to validate.
        field_name: Field name used in error messages.

    Returns:
        The validated identifier.

    Raises:
        TypeError: If `value` is not a string.
        ValueError: If `value` is empty or whitespace-only.
    """
    if not isinstance(value, str):
        raise TypeError(f'{field_name} must be a string')
    if not value.strip():
        raise ValueError(f'{field_name} must be a non-empty string')
    return value


def indexed_id(prefix: str, index: int, *, width: int = DEFAULT_ID_WIDTH) -> str:
    """Build a deterministic indexed identifier.

    Args:
        prefix: Identifier prefix, such as `entry`, `conf`, or `attempt`.
        index: Non-negative integer index.
        width: Zero-padding width.

    Returns:
        The formatted identifier.

    Raises:
        ValueError: If the prefix is empty, index is negative, or width is less
            than one.
    """
    validate_id(prefix, field_name='prefix')
    if index < 0:
        raise ValueError('index must be non-negative')
    if width < 1:
        raise ValueError('width must be at least one')
    return f'{prefix}_{index:0{width}d}'


def entry_id(index: int, *, width: int = DEFAULT_ID_WIDTH) -> str:
    """Build an indexed entry identifier."""
    return indexed_id('entry', index, width=width)


def conformer_id(index: int, *, width: int = 4) -> str:
    """Build an indexed conformer identifier."""
    return indexed_id('conf', index, width=width)


def attempt_id(index: int, *, width: int = 3) -> str:
    """Build an indexed attempt identifier."""
    return indexed_id('attempt', index, width=width)
