"""Tests for workflow StageKind vocabulary."""

from __future__ import annotations

from molsemble.workflow import StageKind


def test_stage_kind_values_are_stable_strings() -> None:
    """StageKind values should use accepted workflow labels."""
    assert StageKind.CONFORMER_GENERATION.value == 'conformer_generation'
    assert StageKind.GEOMETRY_OPTIMIZATION.value == 'geometry_optimization'
    assert StageKind.SINGLE_POINT_CALCULATION.value == 'single_point_calculation'
