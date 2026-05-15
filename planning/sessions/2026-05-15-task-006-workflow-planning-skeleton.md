# Session: 2026-05-15 TASK-006 Workflow planning skeleton

## Task or goal

`planning/tasks/TASK-006-workflow-planning-skeleton.md`

## Branch context

- Implementation mode: direct-to-dev
- Branch: dev
- Base branch: dev
- Target branch: dev
- Integration policy: direct user-made atomic commit/amend on `dev` for private
  solo pre-alpha development

## Starting context

TASK-001 through TASK-005 were accepted. The repository had a package skeleton,
backend-neutral core records, structural workflow/systems config loading,
filesystem RunStore storage foundation, declarative backend operation contracts,
fake backend capability declarations, and active AI-dev process docs. TASK-006
started from the accepted TASK-005 state.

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

Historical context from completed TASK-001 through TASK-005 was used only as
needed to preserve current task/session/status style.

## Actions taken

Implemented code-first TASK-006, discussed the user's design questions about why
a `ResolvedStage` container is useful, how stage indexes interact with branching,
and why storing matched `BackendOperation` objects in the plan is preferable for
an in-memory planning snapshot. After user acceptance, completed documentation:

- added `WorkflowPlanningError`;
- added behavior-light immutable `ResolvedStage`;
- added immutable `WorkflowPlan`;
- added `build_workflow_plan(...)`;
- validated workflow/stage identity and canonical stage indexes;
- resolved stages through `BackendOperationRegistry.validate_stage(...)`;
- filled omitted product contracts from backend operation declarations;
- added coarse upstream product-availability validation;
- added workflow planner and import-isolation tests;
- documented TASK-006 completion and promoted workflow-planning decisions to
  active docs.

## Decisions made

Recorded in `project/decisions.md`:

- Use `ResolvedStage` as a behavior-light resolved stage container.
- Store matched `BackendOperation` objects in in-memory workflow plans.
- Treat `StageRecord.index` as canonical order, not a dependency graph.
- Use coarse product-availability validation before exact dependency resolution.

## Files changed

Code/test files:

- `src/molsemble/workflow/errors.py`
- `src/molsemble/workflow/planner.py`
- `tests/workflow/test_planner.py`
- `tests/workflow/test_workflow_import_isolation.py`

Documentation/control files:

- `README.md`
- `project/PROJECT.md`
- `project/DESIGN.md`
- `project/ARCHITECTURE.md`
- `project/BACKLOG.md`
- `project/STATUS.md`
- `project/decisions.md`
- `planning/tasks/TASK-006-workflow-planning-skeleton.md`
- `planning/sessions/2026-05-15-task-006-workflow-planning-skeleton.md`

## Tests run

Assistant-environment validation:

```bash
PYTHONPATH=src python -m pytest -q
# 98 passed

PYTHONPATH=src python -m compileall -q src tests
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

- Ruff was not available in the assistant environment, so Ruff validation remains
  a local validation step.
- `python -m pip check` still reports an unrelated global MoviePy/Pillow conflict
  in the assistant environment.
- No workflow-planning design blocker was found.

## Review notes

The user asked whether a separate planned-stage object was too much OOP. The
conclusion was to use `ResolvedStage` as a small immutable data container and
keep planning logic in functions. The user also confirmed that stage indexes can
serve as deterministic order and that coarse product availability is acceptable
for now.

## Backlog updates

`project/BACKLOG.md` marks Phase 5 as partially completed in TASK-006 and lists
remaining exact dependency resolution, job expansion, executor, restart/reuse,
and storage-integration work.

## Status updates

`project/STATUS.md` updated to mark TASK-006 complete and accepted for the
current direct-to-`dev` private pre-alpha workflow.

## Context promoted to active docs

Promoted to active docs and decisions:

- `ResolvedStage` is a behavior-light data container.
- `WorkflowPlan` stores backend-resolved stages and matched backend operation
  objects.
- `build_workflow_plan(...)` validates and resolves workflow stages but does not
  execute, expand jobs, or mutate storage.
- `StageRecord.index` is canonical top-level order, not a full dependency graph.
- The planner's product-availability check is coarse and exact producer selection
  remains future work.

## Process lessons for future tasks

Prefer names that communicate the abstraction boundary. `ResolvedStage` was
clearer than `PlannedStage` because TASK-006 resolves backend contracts but does
not schedule jobs.

## Suggested final commit

```text
feat(workflow): add workflow planning skeleton
```

## Merge notes

- Branch: dev
- Base branch: dev
- Target branch: dev
- Squash merge recommended: no, direct-to-dev atomic commit/amend selected
- Explicit user merge command received: not applicable
- Reason if not squashing: user selected private solo direct-to-dev workflow

## Archive status

Historical after TASK-006 is committed.

## Next recommended session

Select and specify TASK-007. Likely next task: first execution-plan or job
expansion foundation using `WorkflowPlan`, unless a smaller workflow-planner
cleanup task is selected first.
