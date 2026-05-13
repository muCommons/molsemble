"""Import tests for the top-level molsemble package."""

import subprocess
import sys
from textwrap import dedent


def _run_python_snippet(source: str) -> None:
    result = subprocess.run(
        [sys.executable, '-c', dedent(source)],
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, (
        f'Python subprocess failed with exit code {result.returncode}\n'
        f'stdout:\n{result.stdout}\n'
        f'stderr:\n{result.stderr}'
    )


def test_import_molsemble_succeeds() -> None:
    _run_python_snippet(
        """
        import molsemble

        assert isinstance(molsemble.__version__, str)
        assert molsemble.__version__
        """
    )


def test_top_level_import_does_not_import_rdkit_modules() -> None:
    _run_python_snippet(
        """
        import sys
        import molsemble

        assert molsemble.__version__
        assert not any(
            name == 'rdkit' or name.startswith('rdkit.')
            for name in sys.modules
        )
        """
    )


def test_top_level_import_does_not_import_orca_backend_modules() -> None:
    _run_python_snippet(
        """
        import sys
        import molsemble

        assert molsemble.__version__
        assert not any(
            name == 'molsemble.backends.orca'
            or name.startswith('molsemble.backends.orca.')
            for name in sys.modules
        )
        """
    )


def test_top_level_import_does_not_import_pydantic_modules() -> None:
    _run_python_snippet(
        """
        import sys

        pydantic_modules_before = {
            name
            for name in sys.modules
            if name == 'pydantic' or name.startswith('pydantic.')
        }

        import molsemble

        pydantic_modules_after = {
            name
            for name in sys.modules
            if name == 'pydantic' or name.startswith('pydantic.')
        }

        assert molsemble.__version__
        assert pydantic_modules_after == pydantic_modules_before
        """
    )
