"""Import isolation tests for the config package."""

from __future__ import annotations

import subprocess
import sys
import textwrap


def _run_python(code: str) -> None:
    """Run Python code in a clean subprocess."""
    subprocess.run(
        [sys.executable, '-c', textwrap.dedent(code)],
        check=True,
        text=True,
    )


def test_import_molsemble_config() -> None:
    """Importing molsemble.config should succeed."""
    _run_python(
        """
        import molsemble.config
        assert molsemble.config.WorkflowConfig
        """
    )


def test_top_level_import_does_not_import_yaml() -> None:
    """Top-level import should not import PyYAML."""
    _run_python(
        """
        import sys
        import molsemble

        assert molsemble.__version__
        assert 'yaml' not in sys.modules
        """
    )


def test_import_config_does_not_import_rdkit_or_backends() -> None:
    """Config loading should not import chemistry backend modules."""
    _run_python(
        """
        import sys
        import molsemble.config

        forbidden = [
            module
            for module in sys.modules
            if module == 'rdkit'
            or module.startswith('rdkit.')
            or module == 'molsemble.backends'
            or module.startswith('molsemble.backends.')
        ]
        assert forbidden == [], forbidden
        """
    )
