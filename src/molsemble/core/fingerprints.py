"""Deterministic JSON and fingerprint helpers."""

from __future__ import annotations

import hashlib
import json
from typing import Any

from pydantic import BaseModel


def to_json_data(value: Any) -> Any:
    """Convert supported values into JSON-compatible data.

    Args:
        value: Value to normalize.

    Returns:
        JSON-compatible data suitable for deterministic serialization.
    """
    if isinstance(value, BaseModel):
        return value.model_dump(mode='json')
    if isinstance(value, tuple):
        return [to_json_data(item) for item in value]
    if isinstance(value, list):
        return [to_json_data(item) for item in value]
    if isinstance(value, dict):
        return {str(key): to_json_data(item) for key, item in value.items()}
    return value


def canonical_json(value: Any) -> str:
    """Serialize a value to deterministic compact JSON.

    Args:
        value: JSON-compatible value or Pydantic model.

    Returns:
        A sorted-key compact JSON string.

    Raises:
        TypeError: If the value cannot be serialized as JSON.
    """
    return json.dumps(
        to_json_data(value),
        sort_keys=True,
        separators=(',', ':'),
        ensure_ascii=True,
        allow_nan=False,
    )


def stable_fingerprint(value: Any, *, algorithm: str = 'sha256') -> str:
    """Compute a deterministic fingerprint for a JSON-compatible value.

    Args:
        value: JSON-compatible value or Pydantic model.
        algorithm: Hash algorithm accepted by `hashlib.new`.

    Returns:
        Hex digest of the canonical JSON representation.
    """
    hasher = hashlib.new(algorithm)
    hasher.update(canonical_json(value).encode('utf-8'))
    return hasher.hexdigest()


def fingerprint_settings(settings: dict[str, Any]) -> str:
    """Fingerprint backend or workflow settings."""
    return stable_fingerprint(settings)


def fingerprint_record(record: BaseModel) -> str:
    """Fingerprint a Pydantic record."""
    return stable_fingerprint(record)
