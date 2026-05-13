"""Import isolation tests for the core package."""

from __future__ import annotations

import json
import subprocess
import sys
import textwrap


def test_import_molsemble_core_is_backend_isolated() -> None:
    """Importing molsemble.core should succeed without backend-heavy modules."""
    code = """
    import json
    import sys

    import molsemble.core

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
        'entry_ok': bool(molsemble.core.EntryRecord(entry_id='entry_000001')),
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
    assert payload['entry_ok'] is True
    assert payload['forbidden'] == []
