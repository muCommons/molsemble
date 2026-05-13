"""Import-isolation tests for the storage package."""

from __future__ import annotations

import json
import subprocess
import sys
import textwrap


def test_import_molsemble_storage_does_not_import_config_or_backends():
    """Importing storage should not import config, YAML, RDKit, or backends."""
    code = textwrap.dedent(
        """
        import json
        import sys

        import molsemble.storage

        forbidden = sorted(
            module_name
            for module_name in sys.modules
            if (
                module_name == 'yaml'
                or module_name.startswith('yaml.')
                or module_name == 'rdkit'
                or module_name.startswith('rdkit.')
                or module_name == 'molsemble.config'
                or module_name.startswith('molsemble.config.')
                or module_name == 'molsemble.backends'
                or module_name.startswith('molsemble.backends.')
            )
        )
        print(json.dumps(forbidden))
        assert forbidden == [], forbidden
        """
    )

    result = subprocess.run(
        [sys.executable, '-c', code],
        check=True,
        capture_output=True,
        text=True,
        timeout=20,
    )

    assert json.loads(result.stdout) == []
