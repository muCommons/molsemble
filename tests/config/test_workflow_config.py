"""Tests for workflow YAML config loading."""

from __future__ import annotations

import pytest

from molsemble.config import ConfigError, WorkflowConfig, loads_workflow_config
from molsemble.core import ProductType, WorkflowStatus

VALID_WORKFLOW_YAML = """
name: alpha-demo
metadata:
  project: smoke-test
stages:
  - kind: conformer_generation
    backend: rdkit
    operation: etkdg
    produces:
      - geometry
      - generation_summary
    settings:
      num_conformers: 20
  - kind: geometry_optimization
    backend: orca
    operation: opt
    consumes:
      - geometry
    produces:
      - geometry
      - energy
      - raw_output_bundle
    settings:
      method: r2SCAN-3c
"""


def test_load_valid_workflow_yaml() -> None:
    """Valid workflow YAML should load into a config model."""
    config = loads_workflow_config(VALID_WORKFLOW_YAML)

    assert config.workflow_id == 'workflow_001'
    assert config.name == 'alpha-demo'
    assert len(config.stages) == 2
    assert config.stages[0].stage_id == 'stage_001'
    assert config.stages[1].stage_id == 'stage_002'
    assert config.stages[0].produces == (
        ProductType.GEOMETRY,
        ProductType.GENERATION_SUMMARY,
    )


def test_workflow_config_converts_to_core_records() -> None:
    """Workflow config should convert to workflow and stage records."""
    config = loads_workflow_config(VALID_WORKFLOW_YAML)
    workflow = config.to_workflow_record()
    stages = config.to_stage_records()

    assert workflow.workflow_id == 'workflow_001'
    assert workflow.status is WorkflowStatus.PLANNED
    assert workflow.settings_fingerprint
    assert stages[0].stage_id == 'stage_001'
    assert stages[0].workflow_id == workflow.workflow_id
    assert stages[0].index == 0
    assert stages[0].backend == 'rdkit'
    assert stages[0].settings_fingerprint
    assert stages[1].consumes == (ProductType.GEOMETRY,)


def test_explicit_workflow_and_stage_ids_are_preserved() -> None:
    """Explicit local workflow and stage IDs should be accepted."""
    config = loads_workflow_config(
        """
        workflow_id: wf_custom
        stages:
          - stage_id: embed
            kind: conformer_generation
            backend: rdkit
            operation: etkdg
        """
    )

    assert config.workflow_id == 'wf_custom'
    assert config.stages[0].stage_id == 'embed'
    assert config.to_stage_records()[0].stage_id == 'embed'


def test_workflow_config_rejects_empty_stage_list() -> None:
    """Workflow config should require at least one stage."""
    with pytest.raises(ConfigError, match='invalid workflow config'):
        loads_workflow_config('stages: []')


def test_workflow_config_rejects_unknown_fields() -> None:
    """Unknown YAML fields should be rejected."""
    with pytest.raises(ConfigError, match='invalid workflow config'):
        loads_workflow_config(
            """
            stages:
              - kind: conformer_generation
                backend: rdkit
                operation: etkdg
                unexpected: true
            """
        )


def test_workflow_config_root_must_be_mapping() -> None:
    """YAML workflow root should be a mapping."""
    with pytest.raises(ConfigError, match='root must be a mapping'):
        loads_workflow_config('- not\n- a\n- mapping\n')


def test_workflow_config_rejects_unknown_product_types() -> None:
    """Consumes/produces should use known product vocabulary."""
    with pytest.raises(ConfigError, match='invalid workflow config'):
        loads_workflow_config(
            """
            stages:
              - kind: conformer_generation
                backend: rdkit
                operation: etkdg
                produces:
                  - impossible_product
            """
        )


def test_workflow_config_rejects_non_object_settings() -> None:
    """Stage settings should be a JSON object."""
    with pytest.raises(ConfigError, match='invalid workflow config'):
        loads_workflow_config(
            """
            stages:
              - kind: conformer_generation
                backend: rdkit
                operation: etkdg
                settings:
                  - not
                  - object
            """
        )


def test_workflow_config_rejects_duplicate_resolved_stage_ids() -> None:
    """Duplicate explicit/generated stage IDs should be rejected."""
    with pytest.raises(ConfigError, match='duplicate stage_id'):
        loads_workflow_config(
            """
            stages:
              - stage_id: stage_002
                kind: conformer_generation
                backend: rdkit
                operation: etkdg
              - kind: geometry_optimization
                backend: orca
                operation: opt
            """
        )


def test_workflow_config_can_be_constructed_directly() -> None:
    """Direct construction remains available for Python callers."""
    config = WorkflowConfig(
        stages=(
            {
                'kind': 'conformer_generation',
                'backend': 'rdkit',
                'operation': 'etkdg',
            },
        )
    )

    assert config.workflow_id == 'workflow_001'
    assert config.to_stage_records()[0].stage_id == 'stage_001'
