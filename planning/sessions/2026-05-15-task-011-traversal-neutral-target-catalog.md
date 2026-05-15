# Session: 2026-05-15 TASK-011 Traversal-neutral target catalog

## Task or goal

`planning/tasks/TASK-011-traversal-neutral-target-catalog.md`

## Branch context

- Implementation mode: direct-to-dev
- Branch: dev
- Base branch: dev
- Target branch: dev
- Integration policy: direct user-made atomic commit/amend on `dev` for private
  solo pre-alpha development

## Starting context

TASK-001 through TASK-010 were accepted. The repository had package skeleton,
backend-neutral core records, structural config loading, filesystem RunStore
foundation, declarative backend operation contracts, fake backend declarations,
backend operation target scopes, backend operation output specs, in-memory
workflow planning, stage-level dependency resolution policies, and a docs-only
architecture refinement that separated dependency semantics, readiness, and
scheduler traversal.

The next planned Phase 5 task was a traversal-neutral catalog of currently known
entry/system/conformer targets. This was needed before product-instance
availability, job readiness, job expansion, or executor traversal.

## Required pre-read completed

Reviewed active context:

- `AGENTS.md`
- `project/PROJECT.md`
- `project/DESIGN.md`
- `project/ARCHITECTURE.md`
- `project/BACKLOG.md`
- `project/STATUS.md`
- `project/decisions.md`
- `planning/tasks/TASK-010-execution-traversal-architecture.md`
- current workflow/backend/core code and tests

## Historical context read

Historical task/session files were inspected only as needed to match task and
session note style and to preserve the accepted two-stage code/docs workflow.

## Actions taken

Implemented the code phase first:

- added `molsemble.workflow.targets`;
- added immutable `ExecutionTarget` records;
- added immutable `TargetCatalog` query container;
- added `build_target_catalog(...)` for Entry/System/Conformer records;
- added grouping queries by scope, entry, and system;
- added validation for duplicate IDs, parent relationship consistency,
  unsupported scopes, and target context;
- added tests for catalog construction, queries, validation, immutability, and
  import isolation.

After user acceptance, updated project-control docs and logs.

## Decisions made

Recorded in `project/decisions.md`:

- Use a traversal-neutral `TargetCatalog` for known execution targets.

## Files changed

Runtime code:

- `src/molsemble/workflow/targets.py`

Tests:

- `tests/workflow/test_targets.py`
- `tests/workflow/test_workflow_import_isolation.py`

Documentation/control files:

- `README.md`
- `project/PROJECT.md`
- `project/DESIGN.md`
- `project/ARCHITECTURE.md`
- `project/BACKLOG.md`
- `project/STATUS.md`
- `project/decisions.md`
- `planning/tasks/TASK-011-traversal-neutral-target-catalog.md`
- `planning/sessions/2026-05-15-task-011-traversal-neutral-target-catalog.md`

## Tests run

Code-phase validation:

```bash
PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q
# 138 passed

PYTHONPATH=src python -m pytest tests/workflow -q
# 48 passed

PYTHONPATH=src python -m compileall -q src tests
# passed
```

Docs/logging validation repeated after project-control updates:

```bash
PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q
# 138 passed

PYTHONPATH=src python -m pytest tests/workflow -q
# 48 passed

PYTHONPATH=src python -m compileall -q src tests
# passed
```

Not run successfully in the assistant container:

```bash
PYTHONPATH=src python -m ruff check src tests
# No module named ruff

python -m pip check
# unrelated global moviepy/pillow conflict
```

## Problems found

No runtime architecture problem was found. The main implementation boundary was
ensuring the catalog remained a validated query view rather than becoming a
scheduler, job expander, storage reader, or executor.

## Backlog updates

Updated Phase 5 to mark the traversal-neutral target catalog as complete. The
remaining preferred sequence now starts with product-instance availability:

1. product-instance availability lookup;
2. job readiness/frontier model;
3. initial job expansion;
4. storage-backed job registration and deterministic naming;
5. attempt context/directories;
6. executable fake backend;
7. product/artifact registration from fake attempts;
8. executor loop with `stage_barrier` traversal;
9. restart/reuse/invalidation;
10. fake failure/partial-success tests;
11. `system_major` traversal as late-alpha stretch or early post-alpha work.

## Status updates

Updated `project/STATUS.md` to mark TASK-011 complete and set the next
implementation task as product-instance availability lookup for target-aware
planning and job readiness.

## Context promoted to active docs

- Target catalog is a traversal-neutral query view over currently known
  entry/system/conformer targets.
- `ExecutionTarget` stores scope, target ID, and resolved entry/system/conformer
  context.
- `TargetCatalog` supports grouping by scope, entry, and system.
- Unsupported scopes such as job, attempt, and run are not represented by this
  catalog.
- Target catalog does not schedule, create jobs, read/write storage, or execute
  backends.

## Process lessons for future tasks

Keep target availability separate from product availability. A target may exist
while required input products for a stage are not yet available. The next layer
should handle product-instance availability before job readiness or executor
logic.

## Suggested final commit

```text
feat(workflow): add traversal-neutral target catalog
```

## Merge notes

- Branch: dev
- Base branch: dev
- Target branch: dev
- Squash merge recommended: yes, if this work is on a task branch
- Explicit user merge command received: no
- Reason if not squashing: user is currently working in direct-to-`dev` private
  pre-alpha mode

## Archive status

Historical after TASK-011 is committed/amended on `dev`.

## Next recommended session

Implement TASK-012: product-instance availability lookup for target-aware
planning and job readiness. Do not implement executor, job expansion, fake
execution, or storage mutation in that task unless the task is explicitly
re-scoped.
