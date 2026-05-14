# TASK-005: Backend operation contract and fake backend declarations

## Status

Completed; code-reviewed and accepted for direct-to-`dev` private pre-alpha
workflow.

## Goal

Add the first declarative backend-operation foundation: a small StageKind
vocabulary, a backend operation contract model, an in-memory operation registry,
and fake backend operation declarations that can be used by future workflow
planning and executor tests.

## Background

TASK-001 created the package skeleton, TASK-002 added backend-neutral core
records, TASK-003 added structural config loading, and TASK-004 added the first
filesystem run-storage foundation. Config stages already store `kind`,
`backend`, `operation`, `consumes`, and `produces`, but there was no backend
capability layer able to validate whether a stage refers to a known operation.

TASK-005 adds that layer without executing workflows. It defines what a backend
operation declares, how operation contracts are registered, and how a StageRecord
can be checked against the registry.

## Design references

- `project/PROJECT.md` - first alpha boundary and current pre-alpha state.
- `project/DESIGN.md` - StageKind/Backend/BackendOperation and backend-boundary
  semantics.
- `project/ARCHITECTURE.md` - workflow and backend layer architecture.
- `project/decisions.md` - StageKind vocabulary, declarative backend contract,
  and fake backend declaration decisions.

## Preconditions

- TASK-001 package skeleton accepted.
- TASK-002 core records/vocabulary accepted.
- TASK-003 config loading accepted.
- TASK-004 RunStore/storage foundation accepted.
- Direct-to-`dev` private pre-alpha workflow explicitly selected by the user.

## Branch context

Implementation mode:

```text
direct-to-dev
```

Suggested branch name, if using a task branch:

```text
task-005-backend-operation-contract
```

Base branch:

```text
dev
```

Target branch:

```text
dev
```

Integration policy:

```text
Direct user-made atomic commit/amend on dev for the current private solo
pre-alpha workflow.
```

## Scope

- Add `molsemble.workflow` package with a narrow `StageKind` vocabulary.
- Add `molsemble.backends` package.
- Add a declarative `BackendOperation` contract.
- Add `BackendOperationRegistry` and `BackendRegistryError`.
- Support operation registration, duplicate detection, lookup, required lookup,
  StageKind filtering, and StageRecord validation.
- Add declarative fake backend operation contracts for conformer generation,
  geometry optimization, and single-point calculation.
- Add tests for StageKind vocabulary, operation validation, registry behavior,
  fake backend declarations, StageRecord compatibility, and import isolation.
- Apply tiny Ruff-style cleanup found during pre-implementation inspection.

## Non-scope

- Workflow planner.
- Executor.
- Job expansion.
- Attempt directory creation.
- Artifact and product registration during execution.
- `RunStore` integration.
- Executable fake backend behavior.
- Fake failure or partial-success runtime behavior.
- Internal import/export/report backend operations.
- RDKit backend.
- ORCA backend.
- CLI.
- Exports.
- New runtime dependencies.

## Expected files or modules

Created:

- `src/molsemble/workflow/__init__.py`
- `src/molsemble/workflow/stage_kinds.py`
- `src/molsemble/backends/__init__.py`
- `src/molsemble/backends/base.py`
- `src/molsemble/backends/registry.py`
- `src/molsemble/backends/fake/__init__.py`
- `tests/workflow/test_stage_kinds.py`
- `tests/backends/test_backend_operation.py`
- `tests/backends/test_backend_registry.py`
- `tests/backends/test_backend_import_isolation.py`
- `tests/backends/test_fake.py`

Updated:

- `tests/core/test_records.py`
- `tests/storage/test_registry.py`
- `tests/storage/test_run_store.py`

## Architecture constraints

- `molsemble.workflow` must remain backend-neutral and must not import RDKit,
  backend implementations, config, storage, or YAML.
- `molsemble.backends` may import backend contract/registry code but must not
  import RDKit, ORCA-specific modules, config, storage, or YAML.
- `BackendOperation` is declarative and must not execute jobs or mutate storage.
- `BackendOperationRegistry` validates registered capabilities and StageRecord
  compatibility; it is not a workflow planner.
- New StageKinds require design review.
- Fake backend declarations must not become fake execution logic in this task.

## Dependency changes

No dependency changes.

## StageKind or backend-operation changes

Added initial `StageKind` values:

- `conformer_generation`
- `geometry_optimization`
- `single_point_calculation`

Added fake backend operation contracts:

- `fake.generate_conformers`
- `fake.optimize`
- `fake.single_point`

## Acceptance criteria

- `import molsemble.workflow` succeeds.
- `import molsemble.backends` succeeds.
- Workflow/backend imports do not import RDKit, ORCA-specific modules, config,
  storage, or YAML.
- `StageKind` accepts only the initial alpha values.
- `BackendOperation` validates backend/operation names, product/artifact tuples,
  setting-name tuples, and metadata.
- `BackendOperation` exposes a stable `backend.operation` key.
- `BackendOperationRegistry` rejects duplicate backend/operation keys.
- Registry lookup and required lookup behave predictably.
- Registry StageKind filtering works for enum members and value strings.
- Registry StageRecord validation catches unknown operations, missing backend or
  operation fields, StageKind mismatch, and explicit product-contract mismatch.
- Fake backend declarations can populate a registry without executing anything.

## Suggested final commit

```text
feat(backends): add backend operation registry
```

## Tests required

- Unit tests for StageKind vocabulary.
- Unit tests for `BackendOperation` validation.
- Unit tests for `BackendOperationRegistry` lookup/filtering/validation.
- Unit tests for declarative fake backend operations.
- Subprocess import-isolation tests for workflow/backend boundaries.

## Documentation required

Completed after code review:

- `README.md`
- `project/PROJECT.md`
- `project/DESIGN.md`
- `project/ARCHITECTURE.md`
- `project/BACKLOG.md`
- `project/STATUS.md`
- `project/decisions.md`
- this task file
- session note

## Validation commands

Preferred full local validation:

```bash
python -m pip install -e '.[dev]'
python -c "import molsemble; import molsemble.core; import molsemble.config; import molsemble.storage; import molsemble.workflow; import molsemble.backends"
python -m pytest -q
python -m ruff check src tests
python -m pip check
```

Assistant-environment validation performed:

```bash
PYTHONPATH=src python -m pytest -q
PYTHONPATH=src python -m compileall -q src tests
```

The assistant container did not have Ruff installed. `python -m pip check`
reported an unrelated global MoviePy/Pillow conflict in that container.

## Risks and caveats

- Backend contracts are declarative only; no operation can execute yet.
- Fake backend operations are declarations only; they do not create products,
  artifacts, attempts, statuses, or failure scenarios.
- StageRecord validation checks explicit product-contract consistency, but it
  does not plan dependencies or infer missing products.
- Status/error mapping remains a future backend/execution concern.
- Adding new StageKinds later may require planner and dependency-semantics
  changes.

## Change-control notes

This task records lightweight workflow/backend decisions in `project/decisions.md`
but does not change the first alpha boundary or dependency stance.

## Context promotion and archive notes

Promote to active docs:

- Initial StageKinds are `conformer_generation`, `geometry_optimization`, and
  `single_point_calculation`.
- `BackendOperation` is declarative, not executable.
- `BackendOperationRegistry` validates backend capability contracts but is not a
  planner.
- Fake backend currently declares capabilities only; fake execution remains
  future work.

## Completion notes

Summary of changes:

- Added `molsemble.workflow.StageKind`.
- Added backend operation contract and registry modules.
- Added declarative fake backend operations.
- Added tests for workflow/backend contracts and import isolation.
- Applied tiny test-file style cleanup discovered during planning.

Files changed:

- `src/molsemble/workflow/*`
- `src/molsemble/backends/*`
- `tests/workflow/*`
- `tests/backends/*`
- selected existing tests for vocabulary/style cleanup
- project-control docs listed above
