# Session: 2026-05-14 TASK-004 RunStore and registries

## Task or goal

`planning/tasks/TASK-004-run-store-registries.md`

## Branch context

- Implementation mode: direct-to-dev
- Branch: dev
- Base branch: dev
- Target branch: dev
- Integration policy: direct user-made atomic commit/amend on `dev` for private
  solo pre-alpha development

## Starting context

TASK-001, TASK-002, and TASK-003 were accepted. The repository had a package
skeleton, backend-neutral core records, structural workflow/systems config
loading, and active AI-dev process docs. TASK-004 started from the accepted
TASK-003 state.

## Required pre-read completed

Reviewed active context:

- `AGENTS.md`
- `README.md`
- `project/PROJECT.md`
- `project/DESIGN.md`
- `project/ARCHITECTURE.md`
- `project/BACKLOG.md`
- `project/STATUS.md`
- `project/decisions.md`
- planning task/session templates and READMEs

## Historical context read

Historical context from completed TASK-001, TASK-002, and TASK-003 was used only
as needed to preserve current task/session/status style.

## Actions taken

Implemented code-first TASK-004, then completed documentation after user review:

- added `molsemble.storage` package;
- added storage errors, atomic write helpers, checksum helper, manifests,
  registry helpers, and `RunStore`;
- added storage unit tests and import-isolation tests;
- consolidated import-isolation subprocess tests for reliability;
- documented TASK-004 completion and promoted storage decisions to active docs.

## Decisions made

Recorded in `project/decisions.md`:

- Use `RunStore` as filesystem run-storage facade.
- Use top-level manifests and global JSONL registries as storage foundation.
- Use same-directory atomic replacement for storage writes.

## Files changed

Code/test files:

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
- import-isolation tests consolidated in existing test files

Documentation/control files:

- `README.md`
- `project/PROJECT.md`
- `project/DESIGN.md`
- `project/ARCHITECTURE.md`
- `project/BACKLOG.md`
- `project/STATUS.md`
- `project/decisions.md`
- `planning/tasks/TASK-004-run-store-registries.md`
- `planning/sessions/2026-05-14-task-004-run-store-registries.md`

## Tests run

Assistant-environment validation:

```bash
PYTHONPATH=src python -m pytest -q
# 60 passed

python -m compileall -q src tests
# passed
```

Not completed in assistant environment:

```bash
python -m ruff check src tests
# Ruff unavailable in assistant container

python -m pip check
# unrelated global MoviePy/Pillow conflict in assistant container
```

## Problems found

- The expanding import-isolation test suite used many subprocess calls and
  intermittently hung in the assistant container. The tests were consolidated so
  the same import-boundary invariants are checked with fewer subprocesses.
- No storage design blocker was found.

## Backlog updates

`project/BACKLOG.md` marks Phase 3 as partially completed in TASK-004 and lists
remaining Phase 3/storage work.

## Status updates

`project/STATUS.md` updated to mark TASK-004 complete and accepted for the
current direct-to-`dev` private pre-alpha workflow.

## Context promoted to active docs

Promoted to active docs and decisions:

- `RunStore` is a storage facade, not an executor.
- A run is a concrete execution/storage instance represented by a run directory.
- `run_id` identifies the concrete run and is separate from local `workflow_id`.
- Restart/resume should later reopen the same run; retries should add attempts
  inside that run.
- Initial storage source of truth is top-level manifests plus global JSONL
  registries.
- Same-directory temporary-file replacement is the accepted atomic write
  primitive for important JSON/JSONL storage files.

## Process lessons for future tasks

None. The existing four-step workflow worked well: plan/review, code-only patch,
user code review/questions, then docs/maintenance patch.

## Suggested final commit

```text
feat(storage): add run store foundation
```

## Merge notes

- Branch: dev
- Base branch: dev
- Target branch: dev
- Squash merge recommended: no, direct-to-dev atomic commit/amend selected
- Explicit user merge command received: not applicable
- Reason if not squashing: user selected private solo direct-to-dev workflow

## Archive status

Historical after TASK-004 is committed.

## Next recommended session

Select and specify TASK-005. Likely next task: backend-operation contract and
fake backend foundation, unless a small storage cleanup task is selected first.
