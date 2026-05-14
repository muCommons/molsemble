"""Workflow StageKind vocabulary."""

from __future__ import annotations

from enum import StrEnum


class StageKind(StrEnum):
    """Accepted abstract workflow stage kinds."""

    CONFORMER_GENERATION = 'conformer_generation'
    GEOMETRY_OPTIMIZATION = 'geometry_optimization'
    SINGLE_POINT_CALCULATION = 'single_point_calculation'


__all__ = ['StageKind']
