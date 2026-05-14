"""Tests for backend-neutral core records."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from molsemble.core import (
    ArtifactRecord,
    ArtifactStatus,
    ArtifactType,
    ConformerRecord,
    EntryRecord,
    ExecutionStatus,
    JobRecord,
    ProductRecord,
    ProductScope,
    ProductStatus,
    ProductType,
    StageRecord,
    SystemRecord,
    ValidationRecord,
    ValidationStatus,
    WorkflowRecord,
)


def test_scientific_records_round_trip() -> None:
    """Core scientific records should validate and round-trip."""
    entry = EntryRecord(entry_id='entry_000001', label='water')
    system = SystemRecord(
        system_id='sys_water_q0_m1',
        entry_id=entry.entry_id,
        charge=0,
        multiplicity=1,
        representation='O',
        representation_type='smiles',
    )
    conformer = ConformerRecord(
        conformer_id='conf_0000',
        entry_id=entry.entry_id,
        system_id=system.system_id,
    )

    dumped = conformer.model_dump(mode='json')
    assert dumped['conformer_id'] == 'conf_0000'
    assert ConformerRecord.model_validate(dumped) == conformer


def test_execution_records_round_trip() -> None:
    """Workflow, stage, job, and attempt records should round-trip."""
    workflow = WorkflowRecord(workflow_id='workflow_001')
    stage = StageRecord(
        stage_id='stage_001',
        workflow_id=workflow.workflow_id,
        index=0,
        kind='conformer_generation',
        backend='rdkit',
        operation='embed',
        produces=(ProductType.GEOMETRY,),
    )
    job = JobRecord(
        job_id='job_001',
        workflow_id=workflow.workflow_id,
        stage_id=stage.stage_id,
        target_type=ProductScope.SYSTEM,
        target_id='sys_water_q0_m1',
        backend='rdkit',
        operation='embed',
    )

    assert job.status is ExecutionStatus.PLANNED
    assert JobRecord.model_validate_json(job.model_dump_json()) == job


def test_product_and_artifact_records_round_trip() -> None:
    """Product and artifact records should preserve status and metadata."""
    product = ProductRecord(
        product_id='prod_001',
        product_type=ProductType.GEOMETRY,
        scope=ProductScope.CONFORMER,
        status=ProductStatus.AVAILABLE,
        conformer_id='conf_0000',
        method={'backend': 'rdkit', 'operation': 'embed'},
        artifact_ids=('artifact_001',),
    )
    artifact = ArtifactRecord(
        artifact_id='artifact_001',
        artifact_type=ArtifactType.GEOMETRY_FILE,
        status=ArtifactStatus.PRESENT,
        relative_path='entries/entry_000001/geometry.xyz',
        product_id=product.product_id,
        size_bytes=123,
    )

    assert product.model_dump(mode='json')['product_type'] == 'geometry'
    assert ArtifactRecord.model_validate(artifact.model_dump(mode='json')) == artifact


def test_validation_record_round_trip() -> None:
    """Validation records should support JSON details."""
    record = ValidationRecord(
        validation_id='validation_001',
        target_type='system',
        target_id='sys_water_q0_m1',
        status=ValidationStatus.VALID,
        code='system.ok',
        message='System is valid.',
        details={'checks': ['charge', 'multiplicity']},
    )

    assert ValidationRecord.model_validate_json(record.model_dump_json()) == record


def test_records_reject_unknown_fields() -> None:
    """Core records should reject undeclared fields."""
    with pytest.raises(ValidationError):
        EntryRecord(entry_id='entry_000001', unexpected=True)  # type: ignore[call-arg]


def test_records_are_frozen() -> None:
    """Core records should reject attribute reassignment."""
    entry = EntryRecord(entry_id='entry_000001')

    with pytest.raises(ValidationError):
        entry.entry_id = 'entry_000002'  # type: ignore[misc]


def test_empty_id_fails_validation() -> None:
    """Identifier fields should be non-empty strings."""
    with pytest.raises(ValidationError):
        EntryRecord(entry_id='')


def test_invalid_multiplicity_fails_validation() -> None:
    """System multiplicity should be a positive integer."""
    with pytest.raises(ValidationError):
        SystemRecord(
            system_id='sys_bad',
            entry_id='entry_000001',
            charge=0,
            multiplicity=0,
        )
