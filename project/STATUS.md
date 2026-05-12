# molsemble Status

## Current phase

Pre-implementation / project setup.

## Design state

Core design is provisionally accepted.

Accepted design areas:

- project scope and non-goals;
- object model;
- workflow semantics;
- artifact/provenance model;
- status/restart/error model;
- backend boundary model;
- alpha scope;
- dependency stance;
- testing strategy;
- documentation strategy;
- architecture v0.1.

## Implementation state

No package implementation has started. The project-control documents exist as the current starting package.

## Current focus

Review and stabilize the project-control layer before TASK-001 implementation.

## Next planned work

1. Integrate or verify project-control files.
2. Create package skeleton.
3. Configure pytest and Ruff.
4. Begin Phase 1: core records and shared vocabulary.

## Known blockers

None for project-control setup.

## Important alpha requirements

- Python 3.11 or newer.
- RDKit is the standard alpha chemistry dependency by first alpha release.
- Importing `molsemble` must not import RDKit.
- Restart/resume after interruption or partial failure is mandatory.
- Fake backend tests are mandatory for engine validation.
- Alpha run directories assume one writer process at a time.

## Important alpha exclusions

The first alpha excludes:

- SDF input;
- general XYZ/OpenXYZ input;
- xTB;
- Multiwfn;
- ORCA frequencies;
- `.orcacosmo`;
- Gaussian, Psi4, PySCF;
- native Slurm;
- database storage;
- dedicated molsemble-level pruning;
- connectivity/stereochemistry validation;
- derived/follow-up runs as a user-facing feature.
