# Session: 2026-05-15 TASK-013 Job readiness/frontier model

## Task or goal

`planning/tasks/TASK-013-job-readiness-frontier.md`

## Branch context

- Implementation mode: direct-to-dev
- Branch: dev
- Base branch: dev
- Target branch: dev
- Integration policy: direct user-made atomic commit/amend on `dev` for private
  solo pre-alpha development

## Starting context

TASK-001 through TASK-012 were accepted. The repository had package skeleton,
backend-neutral core records, structural config loading, filesystem RunStore
foundation, declarative backend operation contracts, fake backend declarations,
backend operation target scopes, backend operation output specs, in-memory
workflow planning, stage-level dependency resolution policies, a docs-only
execution traversal architecture refinement, a traversal-neutral target catalog,
and target-aware product-instance availability lookup.

The next planned Phase 5 task was job readiness/frontier modeling. This was
needed before job expansion, storage-backed job registration, attempt creation,
or executor traversal.

## Required pre-read completed

Reviewed active context:

- `AGENTS.md`
- `project/PROJECT.md`
- `project/DESIGN.md`
- `project/ARCHITECTURE.md`
- `project/BACKLOG.md`
- `project/STATUS.md`
- `project/decisions.md`
- current workflow/core code and tests

## Historical context read

Historical task/session files were inspected only as needed to match task and
session note style and to preserve the accepted two-stage code/docs workflow.

## Actions taken

Implemented the code phase first:

- added `molsemble.workflow.readiness`;
- added immutable `InputProductRequirement` records;
- added immutable `StageTargetReadiness` records;
- added immutable `WorkflowReadinessFrontier` records;
- added `build_workflow_readiness_frontier(...)`;
- computed readiness for all current stage-target pairs by combining a
  `WorkflowDependencyPlan` with a `ProductAvailabilityIndex`;
- used selected producer stages from dependency resolution for each consumed
  ProductType;
- used exact target-aware availability lookup for matching inputs;
- treated no-input stage-target pairs as ready;
- reported blocked stage-target pairs and missing ProductTypes;
- added query helpers for ready/blocked records, stages, and targets;
- added readiness and import-isolation tests.

After user acceptance of the code phase, performed project-control maintenance:

- created the TASK-013 task file;
- created this session note;
- updated status, backlog, design, architecture, project summary, README, and
  decisions docs.

## Decisions made

Recorded in `project/decisions.md`:

- Use `WorkflowReadinessFrontier` for input-readiness only.

The key design point is that readiness answers whether required inputs are
available for a stage-target pair. It does not create jobs, choose one input
product from multiple matches, suppress work based on existing outputs, mutate
storage, execute backends, or choose traversal order.

## Files changed

Runtime code:

- `src/molsemble/workflow/readiness.py`

Tests:

- `tests/workflow/test_readiness.py`
- `tests/workflow/test_workflow_import_isolation.py`

Project-control files:

- `README.md`
- `project/PROJECT.md`
- `project/DESIGN.md`
- `project/ARCHITECTURE.md`
- `project/BACKLOG.md`
- `project/STATUS.md`
- `project/decisions.md`
- `planning/tasks/TASK-013-job-readiness-frontier.md`
- `planning/sessions/2026-05-15-task-013-job-readiness-frontier.md`

## Tests run

Code phase validation:

```bash
PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q
# 165 passed

PYTHONPATH=src python -m compileall -q src tests
# passed
```

Docs/logging phase validation:

```bash
PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q
# 165 passed

PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest tests/workflow -q
# 75 passed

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

`python -m pip check` reported an unrelated global MoviePy/Pillow conflict in
the assistant container.

## Problems found

No runtime architecture problem was found. The main implementation boundary was
ensuring readiness remained input-readiness only rather than becoming job
expansion, job identity, exact product-instance selection, output/reuse
suppression, storage mutation, backend execution, or traversal.

## Backlog updates

Updated Phase 5 to mark job readiness/frontier modeling as complete. The
remaining preferred sequence now starts with initial job expansion:

1. initial job expansion for currently ready stage-target pairs;
2. storage-backed job registration and deterministic naming;
3. attempt context/directories;
4. executable fake backend;
5. product/artifact registration from fake attempts;
6. executor loop with `stage_barrier` traversal;
7. restart/reuse/invalidation;
8. fake failure/partial-success tests;
9. `system_major` traversal as late-alpha stretch or early post-alpha work.

## Status updates

Updated `project/STATUS.md` to mark TASK-013 complete and set the next
implementation task as initial job expansion over ready stage-target pairs.

## Context promoted to active docs

- Readiness is a pure in-memory input-readiness view over dependency plans,
  target catalogs, and product availability indexes.
- `WorkflowReadinessFrontier` reports ready and blocked stage-target pairs.
- No-input stage-target pairs are ready.
- Consuming stage-target pairs are ready only when each consumed ProductType has
  at least one available product matching the exact target and selected producer
  stage.
- Readiness does not create jobs, choose exact inputs among multiple matching
  products, decide reuse/output suppression, mutate storage, execute backends, or
  choose traversal.

## Process lessons for future tasks

Do not let readiness become output/reuse policy. Output completion and reuse
suppression require job identity, output contracts, product multiplicity, and
restart/invalidation semantics, so they should be handled after initial job
expansion and storage-backed registration are defined.

## Suggested final commit

```text
feat(workflow): add readiness frontier model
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

Historical after TASK-013 is committed/amended on `dev`.

## Next recommended session

Implement TASK-014: initial job expansion over ready stage-target pairs. Do not
implement storage-backed job registration, attempt directories, executor
traversal, fake execution, product/artifact registration, or restart/reuse logic
in that task unless the task is explicitly re-scoped.
