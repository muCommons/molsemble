"""Validation record models."""

from __future__ import annotations

from pydantic import Field

from molsemble.core.models import CoreRecord, IdString, JsonObject
from molsemble.core.statuses import ValidationStatus


class ValidationRecord(CoreRecord):
    """Record describing a validation check result.

    Args:
        validation_id: Stable validation record identifier.
        target_type: Type of record or object being validated.
        target_id: Identifier of the validated object.
        status: Validation status.
        code: Machine-readable validation code.
        message: Human-readable validation message.
        details: JSON-serializable details.
    """

    validation_id: IdString
    target_type: str
    target_id: IdString
    status: ValidationStatus
    code: str
    message: str
    details: JsonObject = Field(default_factory=dict)
