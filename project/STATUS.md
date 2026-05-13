# molsemble Status

## Current phase

Pre-implementation / project-control setup.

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
- architecture v0.1;
- branch, merge, and AI Git-operation governance;
- active versus historical context lifecycle.

## Implementation state

No package implementation has started. The project-control documents exist as the current starting package.

The governance layer now specifies:

- `main` as the last stable or approved branch;
- `dev` as the main development integration branch;
- task branches normally starting from `dev` and merging back to `dev`;
- explicit user authorization for merge, squash, rebase, tag, release, push, and pull-request operations;
- active versus historical context rules for tasks, sessions, decisions, and ADRs;
- project-control update expectations during implementation.

## Current focus

Proceed to TASK-001 package skeleton implementation after applying the project-control governance updates.

## Next planned work

1. Create package skeleton.
2. Configure pytest and Ruff.
3. Add minimal import test.
4. Verify project-control files against TASK-001 acceptance criteria.
5. Begin Phase 1: core records and shared vocabulary.

## Known blockers

None for project-control setup or TASK-001 package skeleton work.

## Important alpha requirements

- Python 3.11 or newer.
- RDKit is the standard alpha chemistry dependency by first alpha release.
- Importing `molsemble` must not import RDKit.
- Restart/resume after interruption or partial failure is mandatory.
- Fake backend tests are mandatory for engine validation.
- Alpha run directories assume one writer process at a time.
- Task work normally starts from `dev` and uses task-scoped branches.
- AI agents must not perform Git history, publication, or branch-promotion operations without explicit user command.
- Historical task/session/decision/ADR context is not default implementation context.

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
