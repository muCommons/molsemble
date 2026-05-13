"""Import isolation tests for the core package."""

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


def test_import_molsemble_core() -> None:
    """Importing molsemble.core should succeed."""
    _run_python(
        """
        import molsemble.core
        assert molsemble.core.EntryRecord(entry_id='entry_000001')
        """
    )


def test_import_core_does_not_import_rdkit_or_backends() -> None:
    """Importing molsemble.core should not import backend-heavy modules."""
    _run_python(
        """
        import sys
        import molsemble.core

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
