"""Import tests for the top-level molsemble package."""

from __future__ import annotations

import json
import subprocess
import sys
from textwrap import dedent


def test_top_level_import_is_lightweight() -> None:
    """Top-level import should succeed without heavy optional modules."""
    source = """
    import json
    import sys

    pydantic_modules_before = {
        name
        for name in sys.modules
        if name == 'pydantic' or name.startswith('pydantic.')
    }

    import molsemble

    forbidden = sorted(
        name
        for name in sys.modules
        if (
            name == 'rdkit'
            or name.startswith('rdkit.')
            or name == 'molsemble.backends.orca'
            or name.startswith('molsemble.backends.orca.')
        )
    )
    pydantic_modules_after = {
        name
        for name in sys.modules
        if name == 'pydantic' or name.startswith('pydantic.')
    }

    payload = {
        'version': molsemble.__version__,
        'forbidden': forbidden,
        'pydantic_changed': pydantic_modules_after != pydantic_modules_before,
    }
    print(json.dumps(payload))
    assert isinstance(molsemble.__version__, str)
    assert molsemble.__version__
    assert forbidden == [], forbidden
    assert pydantic_modules_after == pydantic_modules_before
    """

    result = subprocess.run(
        [sys.executable, '-c', dedent(source)],
        check=True,
        capture_output=True,
        text=True,
        timeout=20,
    )
    payload = json.loads(result.stdout)
    assert payload['version']
    assert payload['forbidden'] == []
    assert payload['pydantic_changed'] is False
