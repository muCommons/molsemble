# molsemble Status

## Current phase

TASK-002 completed and reviewed. Current private pre-alpha workflow is
chat-led direct-to-`dev`: accepted task patches may be committed directly to
`dev` as atomic task commits or amended before the next task starts.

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
- explicit direct-to-`dev` mode for private solo pre-alpha tasks;
- active versus historical context lifecycle;
- Pydantic v2 for backend-neutral core record validation/serialization.

## Implementation state

The project-control governance layer is accepted and should be treated as active
context.

TASK-001 provides the minimal package skeleton:

- `README.md`;
- `.gitignore`;
- `pyproject.toml`;
- `src/molsemble/__init__.py`;
- `tests/test_import.py`;
- `examples/README.md`;
- pytest configuration;
- Ruff configuration.

TASK-002 adds the first backend-neutral core layer:

- `src/molsemble/core/ids.py`;
- `src/molsemble/core/statuses.py`;
- `src/molsemble/core/products.py`;
- `src/molsemble/core/models.py`;
- `src/molsemble/core/validation_records.py`;
- `src/molsemble/core/fingerprints.py`;
- core record/vocabulary/fingerprint/import-isolation tests;
- Pydantic v2 as a runtime dependency.

The package still has no chemistry workflow functionality. It does not implement
workflow logic, config loading, storage, backend contracts, RDKit backend, ORCA
backend, fake backend, real CLI behavior, run directories, or exports.

Validation results for TASK-002:

```bash
python -m pip install -e '.[dev]'
python -c "import molsemble; import molsemble.core"
python -m pytest
python -m ruff check src tests
```

These commands passed in a clean virtual environment. `python -m pip check` also
reported no broken requirements in that clean environment.

## Current focus

TASK-002 is complete and accepted for the current direct-to-`dev` private
pre-alpha workflow. The next step is to select and specify TASK-003.

## Next planned work

1. Commit or amend the completed TASK-002 changes on `dev` if not already done.
2. Choose the next task, likely Phase 2 config loading unless another foundation
   task is selected first.

## Known blockers

None for TASK-002 core-record review.

## Important alpha requirements

- Python 3.11 or newer.
- Pydantic v2 is the accepted core record validation/serialization dependency.
- RDKit is the standard alpha chemistry dependency by first alpha release, but
  should not be added or imported before the RDKit/config/backend phase that
  requires it.
- Importing `molsemble` must not import RDKit, Pydantic, or backend modules.
- Importing `molsemble.core` may import Pydantic, but must not import RDKit or
  backend modules.
- Restart/resume after interruption or partial failure is mandatory in alpha,
  but is not implemented in TASK-002.
- Fake backend tests are mandatory for engine validation later, but fake backend
  implementation is not part of TASK-002.
- Alpha run directories assume one writer process at a time.
- Task work normally starts from `dev` and uses task-scoped branches, unless
  the user explicitly chooses direct-to-`dev` mode for private solo work.
- AI agents must not perform Git history, publication, or branch-promotion
  operations without explicit user command.
- Historical task/session/decision/ADR context is not default implementation
  context.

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
