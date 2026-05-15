"""Workflow planning errors for molsemble."""

from __future__ import annotations


class WorkflowPlanningError(ValueError):
    """Raised when workflow stages cannot be resolved into a valid plan."""


__all__ = ['WorkflowPlanningError']
