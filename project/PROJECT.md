# molsemble

## Purpose

molsemble is a Python/CLI package for explicit, restartable molecular ensemble workflows that preserve computational chemistry artifacts and export structured computational-result and provenance tables for ML-oriented chemistry work. Descriptor-rich exports are a central post-alpha goal as postprocessing backends mature.

The project is intended to make computational descriptor and computational-product generation reproducible, inspectable, and usable for ML-oriented chemistry workflows without requiring users to manually manage large numbers of program-specific input files, output files, restart files, electronic-structure artifacts, logs, and parsed result tables.

## Core niche

molsemble occupies the niche of artifact-rich molecular computational-product and descriptor orchestration for reproducible ML-oriented computational chemistry pipelines.

It is narrower than a general workflow engine and broader than a single QChem wrapper script.

## Target users

molsemble is intended for:

- computational chemists running repeated descriptor-generation workflows;
- ML/data users who need reproducible QChem-derived features;
- high-throughput molecular screening projects;
- researchers who need to preserve enough computational provenance to debug and reuse generated artifacts.

## What molsemble is

molsemble is:

- a molecular ensemble workflow orchestrator;
- a provenance and artifact layer for QChem descriptor and computational-product generation;
- a CLI and Python tool for reproducible computational chemistry pipelines;
- a system for running explicit stage-based workflows over Entries, Systems, Conformers, Jobs, Products, and Artifacts.

Workflow execution should separate dependency semantics, target/job readiness,
and scheduler traversal. The first alpha may implement stage-by-stage traversal
first, but the architecture should remain compatible with system-major traversal
without changing backend, storage, or product identity contracts.


Current pre-alpha implementation includes the project-control layer, package
skeleton, backend-neutral core records, structural config loading, an initial
filesystem run-storage foundation, a declarative backend-operation contract with
fake backend capability, target-scope declarations, and product-output
declarations, plus a first workflow-planning, stage-dependency, target-catalog,
product-availability, and input-readiness frontier foundation. The storage
foundation can create and open
basic run directories with manifests and JSONL registries, the backend
foundation can validate stage records against registered operation contracts and
declare operation output scopes/multiplicities, and the workflow layer can build
in-memory plans with backend-resolved stage contracts, resolve stage-level
dependency plans under strict or pipeline policies, build traversal-neutral
target catalogs over known entries, systems, and conformers, query available
product instances for exact entry/system/conformer targets, and compute an
input-readiness frontier for currently known stage-target pairs. The package does
not yet execute workflows, expand target scopes into jobs, create `JobRecord`
instances, create attempts, execute fake jobs, choose exact input product
instances, decide reuse or output-completion suppression, or implement restart
policy.

## What molsemble is not

molsemble is not:

- an AiiDA or FireWorks replacement;
- a native HPC scheduler in alpha;
- a general workflow server;
- an arbitrary legacy QC-output folder parser;
- an automatic reaction-network or transition-state search platform;
- an automatic spin-state, protonation-state, tautomer, or stereomer decision engine;
- a COSMO-RS implementation in alpha;
- a general molecular-simulation framework;
- a GUI application;
- a database-first QC archive.

## First alpha boundary

The first alpha supports:

- YAML workflow configuration;
- CSV systems tables with SMILES, charge, and multiplicity;
- Entry/System/Conformer records;
- RDKit conformer generation;
- ORCA geometry optimization;
- ORCA single-point calculation stages;
- GBW preservation as the native ORCA artifact;
- Molden generation when a wavefunction-like exchange artifact is requested;
- attempt-level artifact storage;
- filesystem run directories with manifests and registries;
- restart/resume after interruption or partial failure;
- basic structured export of energies, geometries/artifact references, statuses, and provenance;
- a fake backend for architecture and workflow-engine tests;
- initial stage-barrier traversal with architecture compatible with later
  system-major traversal.

The first alpha excludes:

- SDF input;
- general XYZ and OpenXYZ input;
- directory-of-XYZ input modes;
- xTB;
- CREST;
- Multiwfn;
- ORCA frequencies;
- `.orcacosmo` generation;
- Gaussian, Psi4, and PySCF;
- native Slurm execution;
- database storage;
- dedicated molsemble-level pruning;
- connectivity/stereochemistry validation;
- derived/follow-up runs as a user-facing feature.

## Dependency and installation stance

The current pre-alpha runtime dependencies are Pydantic v2 for strict
backend-neutral records and PyYAML for user-authored workflow configuration
loading.

The standard first-alpha installation should include RDKit because CSV + SMILES -> RDKit conformer generation is the main alpha path.

RDKit must remain architecturally isolated: importing `molsemble` must not import RDKit, and backend-neutral core records must not store RDKit objects.

Pandas is not required for the current systems-table loader. Standard-library
CSV/TSV loading is sufficient until user-facing table/export functionality
justifies a heavier table dependency.

External QChem programs such as ORCA are installed separately and configured through executable or wrapper paths. Python package extras may be introduced later for optional Python-only functionality, but external executables are not normal Python dependencies.

## Post-alpha direction

Descriptor-rich exports become a stronger goal once Multiwfn or equivalent postprocessing backends are added.

Early post-alpha priorities:

1. xTB geometry optimization.
2. Basic conformer selection/pruning.
3. Minimal Multiwfn wrapper for descriptor extraction from Molden input.
4. ORCA frequency calculations.
5. `.orcacosmo` generation.
6. SDF input.
7. OpenXYZ input after OpenXYZ is specified separately.

Later extensions may include CREST, Gaussian, Psi4, PySCF, derived/follow-up runs, database/DuckDB/SQLite indexing, native Slurm execution, advanced validation, and variant-generation workflows.

## License

molsemble is intended to be licensed under LGPL-3.0-or-later. Keep `LICENSE.md`, `COPYING`, and `COPYING.LESSER` with source distributions.
