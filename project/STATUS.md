# molsemble Status

## Current phase

TASK-004 storage foundation completed and code-reviewed. Current private
pre-alpha workflow is chat-led direct-to-`dev`: accepted task patches may be
committed directly to `dev` as atomic task commits or amended before the next
task starts.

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
  backend-capability validation;
- filesystem RunStore foundation with top-level manifests and JSONL registries;
- runs as concrete storage/execution instances distinct from workflow IDs;
- same-directory atomic writes for JSON/JSONL storage files.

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

TASK-004 adds the first filesystem storage foundation:

- `src/molsemble/storage/errors.py`;
- `src/molsemble/storage/atomic.py`;
- `src/molsemble/storage/checksums.py`;
- `src/molsemble/storage/manifests.py`;
- `src/molsemble/storage/registry.py`;
- `src/molsemble/storage/run_store.py`;
- `RunStore.create(...)` and `RunStore.open(...)`;
- `run.json`, `workflow.json`, and `status.json` manifests;
- global `registry/*.jsonl` files for known core/storage record types;
- registry type and primary-ID validation;
- atomic text/JSON/JSONL writes;
- SHA-256 file checksum helper;
- storage import-isolation and registry/run-store tests.

The package still has no chemistry workflow execution. It does not implement
workflow planning, backend contracts, RDKit backend, ORCA backend, fake backend,
real CLI behavior, job expansion, attempt directories, artifact/product
registration during execution, restart/resume policy, or exports.

Validation results for TASK-004 in the assistant environment:

```bash
PYTHONPATH=src python -m pytest -q
python -m compileall -q src tests
```

These commands passed with `60 passed` and successful bytecode compilation.
`python -m ruff check src tests` could not be run in the assistant container
because Ruff was not installed there. `python -m pip check` reported an unrelated
global MoviePy/Pillow conflict in the assistant container. Run the full standard
validation locally before release-oriented work.

## Current focus

TASK-004 is complete and accepted for the current direct-to-`dev` private
pre-alpha workflow. The next step is to select and specify TASK-005. The likely
next foundation task is the backend-operation contract and fake backend, unless
a small storage cleanup task is selected first.

## Next planned work

1. Commit or amend the completed TASK-004 changes on `dev` if not already done.
2. Choose TASK-005, likely Phase 4 backend operation contract and fake backend.

## Known blockers

None for TASK-004 storage-foundation review.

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
- Importing `molsemble.storage` may import Pydantic-backed core/storage records,
  but must not import PyYAML, `molsemble.config`, RDKit, or backend modules.
- `RunStore` is a storage facade for one run directory, not a workflow runner.
- `run_id` identifies one concrete run directory/execution instance and is
  separate from local `workflow_id`.
- Restart/resume should later reopen the same run directory. Retried jobs should
  create additional attempts inside the same run, not silently create a new run.
- TASK-004 storage creates top-level manifests and global JSONL registries only;
  nested attempt directories and restart policy are still unimplemented.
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
