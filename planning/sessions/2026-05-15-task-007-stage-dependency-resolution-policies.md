# Session: 2026-05-15 TASK-007 Stage dependency resolution policies

## Task or goal

`planning/tasks/TASK-007-stage-dependency-resolution-policies.md`

## Branch context

- Implementation mode: direct-to-dev
- Branch: dev
- Base branch: dev
- Target branch: dev
- Integration policy: direct user-made atomic commit/amend on `dev` for private
  solo pre-alpha development

## Starting context

TASK-001 through TASK-006 were accepted. The repository had a package skeleton,
backend-neutral core records, structural workflow/systems config loading,
filesystem RunStore storage foundation, declarative backend operation contracts,
fake backend capability declarations, and an in-memory workflow-planning
skeleton with backend-resolved stage contracts and coarse ProductType
availability validation. TASK-007 started from the accepted TASK-006 state.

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

Historical context from completed TASK-001 through TASK-006 was used only as
needed to preserve current task/session/status style.

## Actions taken

Implemented code-first TASK-007 after discussing whether dependency resolution
should be implicit, strict, or configurable. The accepted design separates
stage-level dependency resolution from workflow contract planning and provides
two explicit dependency-resolution policies:

- `STRICT`, which infers dependencies only when exactly one earlier producer
  exists;
- `PIPELINE`, which treats the canonical stage list as a linear refinement
  pipeline and selects the latest earlier producer while recording all
  candidates.

After user acceptance, completed documentation:

- added `DependencyResolutionMode`;
- added behavior-light immutable `StageDependency`;
- added immutable `WorkflowDependencyPlan`;
- added `resolve_stage_dependencies(...)`;
- added strict and pipeline dependency-resolution tests;
- preserved candidate producer stage IDs and indexes for inspectability;
- made explicit stage product contracts order-insensitive;
- normalized effective product contracts to backend-operation order;
- documented TASK-007 completion and promoted dependency-resolution decisions to
  active docs.

## Decisions made

Recorded in `project/decisions.md`:

- Keep dependency resolution separate from workflow contract planning.
- Use explicit dependency-resolution policies instead of silent latest-producer
  behavior.
- Preserve candidate producer information in resolved dependencies.
- Treat product contracts as semantic sets and normalize effective contracts to
  backend-operation order.

## Files changed

Code/test files:

- `src/molsemble/workflow/dependencies.py`
- `src/molsemble/backends/registry.py`
- `src/molsemble/workflow/planner.py`
- `tests/workflow/test_dependencies.py`
- `tests/backends/test_backend_registry.py`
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
- `planning/tasks/TASK-007-stage-dependency-resolution-policies.md`
- `planning/sessions/2026-05-15-task-007-stage-dependency-resolution-policies.md`

## Tests run

Assistant-environment validation:

```bash
PYTHONPATH=src python -m pytest -q
# 113 passed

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
- No dependency-resolution design blocker remains for the current stage-level
  policy layer.

## Review notes

The user questioned whether producer selection should be implicit because stage
order is already specified in input. The conclusion was that stage order and
stage dependencies are different concepts: index order is explicit, but it does
not encode parent-child edges when several earlier stages produce the same
ProductType. The accepted compromise is an explicit resolution policy: strict
unique-producer inference by default and pipeline/latest-available resolution
when selected deliberately.

## Backlog updates

`project/BACKLOG.md` marks Phase 5 as partially completed through TASK-007 and
lists remaining explicit dependency selectors, product-instance dependency
resolution, job expansion, executor, restart/reuse, and storage-integration work.

## Status updates

`project/STATUS.md` updated to mark TASK-007 complete and accepted for the
current direct-to-`dev` private pre-alpha workflow.

## Context promoted to active docs

Promoted to active docs and decisions:

- Stage-level dependency resolution is a separate workflow layer after
  `WorkflowPlan` construction.
- `STRICT` dependency resolution requires a unique earlier producer.
- `PIPELINE` dependency resolution selects the latest earlier producer and
  records all candidates for inspection.
- Dependency resolution selects producer stages, not exact product instances.
- Explicit YAML dependency selectors remain future work.
- Explicit product contracts are semantic sets; effective product contracts are
  normalized to backend-operation order.

## Process lessons for future tasks

For workflow semantics, distinguish three levels explicitly in task plans:
canonical order, stage-level dependency edges, and product/job-instance wiring.
This avoids silently turning ordering rules into dependency rules.

## Suggested final commit

```text
feat(workflow): add dependency resolution policies
```

## Merge notes

- Branch: dev
- Base branch: dev
- Target branch: dev
- Squash merge recommended: no, direct-to-dev atomic commit/amend selected
- Explicit user merge command received: not applicable
- Reason if not squashing: user selected private solo direct-to-dev workflow

## Archive status

Historical after TASK-007 is committed.

## Next recommended session

Select and specify TASK-008. Likely next task: execution-plan or job-expansion
foundation using `WorkflowPlan` and `WorkflowDependencyPlan`, unless a smaller
workflow-selector/config-design task is selected first.
