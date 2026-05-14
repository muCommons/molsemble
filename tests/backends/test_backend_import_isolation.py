"""Import-isolation tests for backend contract modules."""

from __future__ import annotations

import json
import subprocess
import sys
import textwrap


def test_import_molsemble_backends_does_not_import_runtime_heavy_modules() -> None:
    """Backend contracts should not import config, storage, YAML, or RDKit."""
    code = """
    import json
    import sys

    import molsemble.backends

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
            or module_name == 'molsemble.storage'
            or module_name.startswith('molsemble.storage.')
            or module_name == 'molsemble.backends.orca'
            or module_name.startswith('molsemble.backends.orca.')
            or module_name == 'molsemble.backends.rdkit'
            or module_name.startswith('molsemble.backends.rdkit.')
        )
    )
    payload = {
        'operation_ok': bool(molsemble.backends.BackendOperation),
        'forbidden': forbidden,
    }
    print(json.dumps(payload))
    assert forbidden == [], forbidden
    """

    result = subprocess.run(
        [sys.executable, '-c', textwrap.dedent(code)],
        check=True,
        capture_output=True,
        text=True,
        timeout=20,
    )
    payload = json.loads(result.stdout)
    assert payload['operation_ok'] is True
    assert payload['forbidden'] == []


def test_import_fake_backend_does_not_import_execution_or_chemistry_modules() -> None:
    """Fake declarations should not import execution, RDKit, ORCA, or YAML."""
    code = """
    import json
    import sys

    import molsemble.backends.fake

    forbidden = sorted(
        module_name
        for module_name in sys.modules
        if (
            module_name == 'yaml'
            or module_name.startswith('yaml.')
            or module_name == 'rdkit'
            or module_name.startswith('rdkit.')
            or module_name == 'molsemble.execution'
            or module_name.startswith('molsemble.execution.')
            or module_name == 'molsemble.config'
            or module_name.startswith('molsemble.config.')
            or module_name == 'molsemble.storage'
            or module_name.startswith('molsemble.storage.')
            or module_name == 'molsemble.backends.orca'
            or module_name.startswith('molsemble.backends.orca.')
            or module_name == 'molsemble.backends.rdkit'
            or module_name.startswith('molsemble.backends.rdkit.')
        )
    )
    payload = {
        'operation_count': len(molsemble.backends.fake.FAKE_OPERATIONS),
        'forbidden': forbidden,
    }
    print(json.dumps(payload))
    assert forbidden == [], forbidden
    """

    result = subprocess.run(
        [sys.executable, '-c', textwrap.dedent(code)],
        check=True,
        capture_output=True,
        text=True,
        timeout=20,
    )
    payload = json.loads(result.stdout)
    assert payload['operation_count'] == 3
    assert payload['forbidden'] == []
