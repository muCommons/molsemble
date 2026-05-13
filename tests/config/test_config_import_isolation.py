"""Import isolation tests for the config package."""

from __future__ import annotations

import json
import subprocess
import sys
import textwrap


def test_import_molsemble_config_is_backend_isolated() -> None:
    """Importing config should not import chemistry backend modules."""
    code = """
    import json
    import sys

    import molsemble.config

    forbidden = sorted(
        module
        for module in sys.modules
        if (
            module == 'rdkit'
            or module.startswith('rdkit.')
            or module == 'molsemble.backends'
            or module.startswith('molsemble.backends.')
        )
    )
    payload = {
        'workflow_config_ok': bool(molsemble.config.WorkflowConfig),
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
    assert payload['workflow_config_ok'] is True
    assert payload['forbidden'] == []


def test_top_level_import_does_not_import_yaml() -> None:
    """Top-level import should not import PyYAML."""
    code = """
    import json
    import sys

    import molsemble

    payload = {
        'version': molsemble.__version__,
        'yaml_imported': 'yaml' in sys.modules,
    }
    print(json.dumps(payload))
    assert molsemble.__version__
    assert 'yaml' not in sys.modules
    """

    result = subprocess.run(
        [sys.executable, '-c', textwrap.dedent(code)],
        check=True,
        capture_output=True,
        text=True,
        timeout=20,
    )
    payload = json.loads(result.stdout)
    assert payload['version']
    assert payload['yaml_imported'] is False
