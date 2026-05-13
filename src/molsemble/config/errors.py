"""Config-layer exceptions for molsemble."""

from __future__ import annotations


class ConfigError(ValueError):
    """Raised when user-authored config or systems input is invalid."""
