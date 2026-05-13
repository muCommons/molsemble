"""Shared product and artifact vocabulary."""

from __future__ import annotations

from enum import StrEnum


class ProductType(StrEnum):
    """Semantic product types used by stages and records."""

    GEOMETRY = 'geometry'
    ENERGY = 'energy'
    RAW_OUTPUT_BUNDLE = 'raw_output_bundle'
    GBW_FILE = 'gbw_file'
    MOLDEN_FILE = 'molden_file'
    ELECTRONIC_STRUCTURE_ARTIFACT_BUNDLE = (
        'electronic_structure_artifact_bundle'
    )
    FREQUENCIES = 'frequencies'
    ATOMIC_CHARGES = 'atomic_charges'
    QTAIM_DESCRIPTORS = 'qtaim_descriptors'
    ORCACOSMO_FILE = 'orcacosmo_file'
    EXPORT_TABLE = 'export_table'
    GENERATION_SUMMARY = 'generation_summary'
    VALIDATION_REPORT = 'validation_report'


class ArtifactType(StrEnum):
    """Physical artifact types stored by molsemble."""

    INPUT_FILE = 'input_file'
    OUTPUT_FILE = 'output_file'
    STDOUT = 'stdout'
    STDERR = 'stderr'
    LOG_FILE = 'log_file'
    GEOMETRY_FILE = 'geometry_file'
    ENERGY_FILE = 'energy_file'
    GBW_FILE = 'gbw_file'
    MOLDEN_FILE = 'molden_file'
    ORCACOSMO_FILE = 'orcacosmo_file'
    JSON_RECORD = 'json_record'
    JSONL_REGISTRY = 'jsonl_registry'
    EXPORT_TABLE = 'export_table'
    DIRECTORY = 'directory'
    OTHER = 'other'


class ProductScope(StrEnum):
    """Scope at which a semantic product applies."""

    RUN = 'run'
    WORKFLOW = 'workflow'
    STAGE = 'stage'
    ENTRY = 'entry'
    SYSTEM = 'system'
    CONFORMER = 'conformer'
    JOB = 'job'
    ATTEMPT = 'attempt'
    EXPORT = 'export'
