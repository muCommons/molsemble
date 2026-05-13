# molsemble Status

## Current phase

TASK-001 completed on `task-001-package-skeleton`; pending an explicit user
merge command.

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

The project-control governance layer is accepted and should be treated as active
context.

TASK-001 provides the minimal package skeleton only:

- `README.md`;
- `.gitignore`;
- `pyproject.toml`;
- `src/molsemble/__init__.py`;
- `tests/test_import.py`;
- `examples/README.md`;
- pytest configuration;
- Ruff configuration.

The skeleton has no runtime dependencies and no chemistry workflow
functionality. It does not implement workflow logic, core records, config
loading, storage, backend contracts, RDKit backend, ORCA backend, fake backend,
or real CLI behavior.

Validation passed for TASK-001:

```bash
python -m pip install -e '.[dev]'
python -c "import molsemble"
python -m pytest
python -m ruff check src tests
```

## Current focus

Merge TASK-001 after explicit user approval from the task branch based on `dev`:

```text
task-001-package-skeleton
```

## Next planned work

1. Explicitly merge TASK-001 to `dev` if accepted.
2. Begin Phase 1: core records and shared vocabulary, in a later task.

## Known blockers

None for TASK-001 package skeleton review.

## Important alpha requirements

- Python 3.11 or newer.
- RDKit is the standard alpha chemistry dependency by first alpha release, but should not be added or imported in TASK-001.
- Importing `molsemble` must not import RDKit.
- Restart/resume after interruption or partial failure is mandatory in alpha, but is not implemented in TASK-001.
- Fake backend tests are mandatory for engine validation later, but fake backend implementation is not part of TASK-001.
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
