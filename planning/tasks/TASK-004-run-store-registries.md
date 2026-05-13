# TASK-004: RunStore and registry foundation

## Status

Completed; code-reviewed and accepted for direct-to-`dev` private pre-alpha
workflow.

## Goal

Add the first filesystem run-storage foundation: a `molsemble.storage` package
that can create/open basic run directories, write/read top-level manifests,
write/read global JSONL registries, perform atomic storage writes, and compute
file checksums.

## Background

TASK-001 created the package skeleton, TASK-002 added backend-neutral core
records, and TASK-003 added structural config loading. The next foundation layer
is durable filesystem storage for one concrete run directory. This task provides
storage primitives that later workflow planning, fake backends, real backends,
attempts, artifact registration, restart/resume, and exports will use.

A run is one concrete execution/storage instance, normally represented by one
run directory. `RunStore` is a storage facade for that directory, not a workflow
runner or executor.

## Design references

- `project/PROJECT.md` - first alpha boundary and current pre-alpha state.
- `project/DESIGN.md` - artifact/provenance and storage semantics.
- `project/ARCHITECTURE.md` - storage layer architecture.
- `project/decisions.md` - RunStore, manifest/registry, and atomic-write
  decisions.

## Preconditions

- TASK-001 package skeleton accepted.
- TASK-002 core records/vocabulary accepted.
- TASK-003 config loading accepted.
- Direct-to-`dev` private pre-alpha workflow explicitly selected by the user.

## Branch context

Implementation mode:

```text
direct-to-dev
```

Suggested branch name, if using a task branch:

```text
task-004-run-store-registries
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

- Add `molsemble.storage` package.
- Add `StorageError`.
- Add atomic text/JSON/JSONL write helpers.
- Add SHA-256 checksum helper.
- Add storage manifest models.
- Add registry names, registry model mapping, registry filename helpers, and
  JSONL registry read/write helpers.
- Add `RunStore.create(...)` and `RunStore.open(...)`.
- Create top-level `run.json`, `workflow.json`, and `status.json` manifests.
- Create global `registry/*.jsonl` files for known core/storage record types.
- Validate registry record types and primary-ID uniqueness.
- Validate that initial systems reference provided entries.
- Add storage tests and storage import-isolation tests.

## Non-scope

- Workflow planner.
- Executor.
- Backend operation contract.
- Fake backend.
- Job expansion.
- Attempt directory creation.
- Local job/attempt manifests.
- Artifact and product registration semantics.
- Restart/reuse/invalidation policy.
- Copying original input files.
- CLI.
- RDKit or ORCA backends.
- YAML/CSV loader changes.
- New runtime dependencies.

## Expected files or modules

Created:

- `src/molsemble/storage/__init__.py`
- `src/molsemble/storage/atomic.py`
- `src/molsemble/storage/checksums.py`
- `src/molsemble/storage/errors.py`
- `src/molsemble/storage/manifests.py`
- `src/molsemble/storage/registry.py`
- `src/molsemble/storage/run_store.py`
- `tests/storage/test_atomic.py`
- `tests/storage/test_checksums.py`
- `tests/storage/test_registry.py`
- `tests/storage/test_run_store.py`
- `tests/storage/test_storage_import_isolation.py`

Updated:

- import-isolation tests were consolidated so the growing suite uses fewer
  subprocess calls while preserving the same import-boundary checks.

## Architecture constraints

- `molsemble.storage` may use Pydantic-backed core/storage records.
- `molsemble.storage` must not import PyYAML, `molsemble.config`, RDKit, or
  backend modules.
- `RunStore` is storage-only and must not implement workflow planning or
  backend execution.
- A run is a concrete storage/execution instance; `run_id` is distinct from
  `workflow_id`.
- Alpha run directories are single-writer.
- Nested attempt directories and restart policy remain future workflow/storage
  tasks.

## Dependency changes

No dependency changes.

## StageKind or backend-operation changes

None.

## Acceptance criteria

- `import molsemble.storage` succeeds.
- Storage import does not import PyYAML, `molsemble.config`, RDKit, or backend
  modules.
- `RunStore.create(...)` creates expected top-level manifests and registry
  files.
- `RunStore.open(...)` validates existing run directories.
- Registry read/write round-trips supported record types.
- Wrong record type and duplicate primary IDs are rejected.
- Non-empty run directories are not overwritten by default.
- Missing or malformed manifests/registries are rejected.
- Atomic JSON/JSONL helpers write valid files.
- SHA-256 checksum helper returns expected digest.

## Suggested final commit

```text
feat(storage): add run store foundation
```

## Tests required

- Unit tests for atomic writes.
- Unit tests for checksums.
- Unit tests for registry read/write and validation.
- Unit tests for `RunStore.create(...)` and `RunStore.open(...)`.
- Subprocess import-isolation test for `molsemble.storage`.

## Documentation required

After code review, update:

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
python -c "import molsemble; import molsemble.core; import molsemble.config; import molsemble.storage"
python -m pytest -q
python -m ruff check src tests
python -m pip check
```

Assistant-environment validation performed:

```bash
PYTHONPATH=src python -m pytest -q
python -m compileall -q src tests
```

The assistant container did not have Ruff installed. `python -m pip check`
reported an unrelated global MoviePy/Pillow conflict in that container.

## Risks and caveats

- `RunStore` currently creates only top-level manifests and global registries;
  it does not create nested attempt directories.
- `RunStore.open(...)` validates that expected manifests and registry files are
  present, but it does not yet validate restart/reuse semantics.
- Atomic writes are a local filesystem safety primitive, not a concurrency
  solution.
- Registry files are global source-of-truth indexes for now; derived lookup APIs
  can be added later.

## Change-control notes

This task records lightweight storage decisions in `project/decisions.md` but
does not change the overall alpha boundary.

## Context promotion and archive notes

Promote to active docs:

- Run = concrete execution/storage instance.
- `RunStore` = storage facade, not executor.
- `run_id` is distinct from `workflow_id`.
- Same-run resume/retry will later add attempts inside the same run.
- TASK-004 storage foundation does not yet implement attempt directories or
  restart policy.
- Top-level manifests and global JSONL registries are the initial storage source
  of truth.

## Completion notes

Summary of changes:

- Added `molsemble.storage` with storage errors, atomic writes, checksums,
  manifests, registry helpers, and `RunStore`.
- Added tests for storage primitives and import boundaries.
- Consolidated import-isolation tests to reduce subprocess count.

Files changed:

- `src/molsemble/storage/*`
- `tests/storage/*`
- import-isolation tests
- project-control docs listed above

Tests/lint commands run and results:

```bash
PYTHONPATH=src python -m pytest -q
# 60 passed

python -m compileall -q src tests
# passed
```

Not run in assistant container:

```bash
python -m ruff check src tests
# Ruff unavailable in assistant container

python -m pip check
# unrelated global MoviePy/Pillow conflict in assistant container
```

Deviations from scope:

- None. Attempt directories, artifact/product registration, executor behavior,
  and restart policy were intentionally not implemented.

Review findings:

- User accepted the code and clarified the run model: a run is a concrete run
  directory/execution instance; later resume/retry should happen inside the same
  run, adding attempts for retried jobs.

Project-control files updated:

- `README.md`
- `project/PROJECT.md`
- `project/DESIGN.md`
- `project/ARCHITECTURE.md`
- `project/BACKLOG.md`
- `project/STATUS.md`
- `project/decisions.md`
- `planning/tasks/TASK-004-run-store-registries.md`
- `planning/sessions/2026-05-14-task-004-run-store-registries.md`

Current knowledge promoted to active docs:

- Run/RunStore distinction.
- Explicit `run_id` as concrete execution/storage identity.
- Top-level manifest and global JSONL registry foundation.
- Same-directory atomic storage writes.
- Storage foundation scope and non-scope.

Reusable task-formulation lessons promoted to templates/docs:

- None. Existing task/session logging templates were sufficient.

Artifact/archive hygiene notes:

- Returned patches/archives should exclude generated caches, virtualenvs, build
  outputs, and local run directories.

Known limitations:

- No workflow planning or execution.
- No nested attempt directories.
- No artifact/product registration during backend execution.
- No restart/reuse/invalidation policy.

Follow-up work:

- Select TASK-005. Likely next step: backend-operation contract and fake backend
  foundation, unless a small storage cleanup task is selected first.

Suggested final squash/direct commit:

```text
feat(storage): add run store foundation
```
