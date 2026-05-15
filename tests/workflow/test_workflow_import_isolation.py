"""Import-isolation tests for workflow modules."""

from __future__ import annotations

import json
import subprocess
import sys
import textwrap


def test_import_molsemble_workflow_does_not_import_runtime_modules() -> None:
    """Workflow vocabulary import should not import backend or I/O modules."""
    code = """
    import json
    import sys

    import molsemble.workflow

    forbidden = sorted(
        module_name
        for module_name in sys.modules
        if (
            module_name == 'yaml'
            or module_name.startswith('yaml.')
            or module_name == 'rdkit'
            or module_name.startswith('rdkit.')
            or module_name == 'molsemble.backends'
            or module_name.startswith('molsemble.backends.')
            or module_name == 'molsemble.config'
            or module_name.startswith('molsemble.config.')
            or module_name == 'molsemble.storage'
            or module_name.startswith('molsemble.storage.')
        )
    )
    payload = {
        'stage_kind_ok': bool(molsemble.workflow.StageKind),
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
    assert payload['stage_kind_ok'] is True
    assert payload['forbidden'] == []


def test_import_workflow_planner_does_not_import_runtime_modules() -> None:
    """Planner import may use backend contracts but not runtime-heavy modules."""
    code = """
    import json
    import sys

    import molsemble.workflow.planner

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
            or module_name == 'molsemble.backends.fake'
            or module_name.startswith('molsemble.backends.fake.')
            or module_name == 'molsemble.backends.orca'
            or module_name.startswith('molsemble.backends.orca.')
            or module_name == 'molsemble.backends.rdkit'
            or module_name.startswith('molsemble.backends.rdkit.')
        )
    )
    payload = {
        'planner_ok': bool(molsemble.workflow.planner.WorkflowPlan),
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
    assert payload['planner_ok'] is True
    assert payload['forbidden'] == []


def test_import_workflow_dependencies_does_not_import_runtime_modules() -> None:
    """Dependency resolver import should not import runtime-heavy modules."""
    code = """
    import json
    import sys

    import molsemble.workflow.dependencies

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
            or module_name == 'molsemble.backends.fake'
            or module_name.startswith('molsemble.backends.fake.')
            or module_name == 'molsemble.backends.orca'
            or module_name.startswith('molsemble.backends.orca.')
            or module_name == 'molsemble.backends.rdkit'
            or module_name.startswith('molsemble.backends.rdkit.')
        )
    )
    payload = {
        'dependencies_ok': bool(
            molsemble.workflow.dependencies.DependencyResolutionMode
        ),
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
    assert payload['dependencies_ok'] is True
    assert payload['forbidden'] == []


def test_import_workflow_targets_does_not_import_runtime_modules() -> None:
    """Target catalog import should not import runtime-heavy modules."""
    code = """
    import json
    import sys

    import molsemble.workflow.targets

    forbidden = sorted(
        module_name
        for module_name in sys.modules
        if (
            module_name == 'yaml'
            or module_name.startswith('yaml.')
            or module_name == 'rdkit'
            or module_name.startswith('rdkit.')
            or module_name == 'molsemble.backends'
            or module_name.startswith('molsemble.backends.')
            or module_name == 'molsemble.config'
            or module_name.startswith('molsemble.config.')
            or module_name == 'molsemble.storage'
            or module_name.startswith('molsemble.storage.')
        )
    )
    payload = {
        'targets_ok': bool(molsemble.workflow.targets.TargetCatalog),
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
    assert payload['targets_ok'] is True
    assert payload['forbidden'] == []


def test_import_workflow_availability_does_not_import_runtime_modules() -> None:
    """Availability lookup import should not import runtime-heavy modules."""
    code = """
    import json
    import sys

    import molsemble.workflow.availability

    forbidden = sorted(
        module_name
        for module_name in sys.modules
        if (
            module_name == 'yaml'
            or module_name.startswith('yaml.')
            or module_name == 'rdkit'
            or module_name.startswith('rdkit.')
            or module_name == 'molsemble.backends'
            or module_name.startswith('molsemble.backends.')
            or module_name == 'molsemble.config'
            or module_name.startswith('molsemble.config.')
            or module_name == 'molsemble.storage'
            or module_name.startswith('molsemble.storage.')
        )
    )
    payload = {
        'availability_ok': bool(
            molsemble.workflow.availability.ProductAvailabilityIndex
        ),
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
    assert payload['availability_ok'] is True
    assert payload['forbidden'] == []


def test_import_workflow_readiness_does_not_import_runtime_modules() -> None:
    """Readiness frontier import should not import runtime-heavy modules."""
    code = """
    import json
    import sys

    import molsemble.workflow.readiness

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
            or module_name == 'molsemble.backends.fake'
            or module_name.startswith('molsemble.backends.fake.')
            or module_name == 'molsemble.backends.orca'
            or module_name.startswith('molsemble.backends.orca.')
            or module_name == 'molsemble.backends.rdkit'
            or module_name.startswith('molsemble.backends.rdkit.')
        )
    )
    payload = {
        'readiness_ok': bool(
            molsemble.workflow.readiness.WorkflowReadinessFrontier
        ),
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
    assert payload['readiness_ok'] is True
    assert payload['forbidden'] == []
