# molsemble Status

## Current phase

TASK-003 completed and code-reviewed. Current private pre-alpha workflow is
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
- Pydantic v2 for backend-neutral core record validation/serialization;
- PyYAML for workflow config loading;
- standard-library `csv` for alpha systems table loading;
- config-layer validation as structural/input validation, not chemistry or
  backend-capability validation.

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

TASK-003 adds the first config-loading layer:

- `src/molsemble/config/errors.py`;
- `src/molsemble/config/models.py`;
- `src/molsemble/config/loaders.py`;
- YAML workflow config loading through PyYAML;
- CSV/TSV systems table loading through standard-library `csv`;
- conversion from workflow config to `WorkflowRecord` and `StageRecord`;
- conversion from systems tables to `EntryRecord` and `SystemRecord`;
- config import-isolation and validation tests;
- PyYAML as a runtime dependency.

The package still has no chemistry workflow execution. It does not implement
workflow planning, storage/run directories, backend contracts, RDKit backend,
ORCA backend, fake backend, real CLI behavior, restart/resume, or exports.

Validation results for TASK-003:

```bash
python -m pip install -e '.[dev]'
python -c "import molsemble; import molsemble.core; import molsemble.config"
python -m pytest -q
python -m ruff check src tests
python -m pip check
```

These commands passed in a clean virtual environment with `44 passed`, Ruff
clean, and no broken requirements.

## Current focus

TASK-003 is complete and accepted for the current direct-to-`dev` private
pre-alpha workflow. The next step is to select and specify TASK-004, likely the
first storage/run-registry foundation task unless another foundation task is
selected first.

## Next planned work

1. Commit or amend the completed TASK-003 changes on `dev` if not already done.
2. Choose the next task, likely Phase 3 RunStore and registries.

## Known blockers

None for TASK-003 config-loading review.

## Important alpha requirements

- Python 3.11 or newer.
- Pydantic v2 is the accepted core record validation/serialization dependency.
- PyYAML is the accepted workflow config loading dependency.
- Systems CSV/TSV loading uses the standard-library `csv` module in alpha;
  pandas remains deferred until table/export functionality justifies it.
- RDKit is the standard alpha chemistry dependency by first alpha release, but
  should not be added or imported before the RDKit/config/backend phase that
  requires it.
- Importing `molsemble` must not import RDKit, Pydantic, PyYAML, or backend
  modules.
- Importing `molsemble.core` may import Pydantic, but must not import RDKit,
  PyYAML, or backend modules.
- Importing `molsemble.config` may import Pydantic and PyYAML, but must not
  import RDKit or backend modules.
- Config loading validates user input shape and simple data semantics. Chemical
  parseability of SMILES belongs to the RDKit backend or an explicit RDKit
  preflight operation, not to generic config loading.
- `workflow_id` and `stage_id` are local provenance anchors, not global run
  identities. Workflow IDs may be omitted and default to `workflow_001`; omitted
  stage IDs are generated deterministically from stage order.
- `entry_id` and `system_id` are required explicitly in alpha systems tables;
  automatic generation is deferred until a deliberate ID policy exists.
- Restart/resume after interruption or partial failure is mandatory in alpha,
  but is not implemented in TASK-003.
- Fake backend tests are mandatory for engine validation later, but fake backend
  implementation is not part of TASK-003.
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
