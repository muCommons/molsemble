# TASK-006: Workflow planning skeleton

## Status

Completed; code-reviewed and accepted for direct-to-`dev` private pre-alpha
workflow.

## Goal

Add the first workflow-planning foundation that resolves a `WorkflowRecord` and
ordered `StageRecord` objects against a `BackendOperationRegistry`, producing an
in-memory workflow plan with effective stage product contracts.

## Background

TASK-001 created the package skeleton, TASK-002 added backend-neutral core
records, TASK-003 added structural config loading, TASK-004 added the filesystem
RunStore foundation, and TASK-005 added declarative backend operation contracts.
Before TASK-006, the package could validate a single StageRecord against a
registered backend operation, but it could not validate a whole workflow as an
ordered set of stages.

TASK-006 adds the first workflow-level resolution step without executing jobs. It
checks workflow/stage identity, canonical stage ordering, backend-operation
compatibility, effective consumes/produces contracts, and coarse upstream product
availability.

## Design references

- `project/PROJECT.md` - current pre-alpha implementation boundary.
- `project/DESIGN.md` - workflow semantics, StageKind/backend-operation
  semantics, and product-dependency boundaries.
- `project/ARCHITECTURE.md` - workflow layer architecture and import boundaries.
- `project/decisions.md` - workflow planning decisions recorded for TASK-006.

## Preconditions

- TASK-001 package skeleton accepted.
- TASK-002 core records/vocabulary accepted.
- TASK-003 config loading accepted.
- TASK-004 RunStore/storage foundation accepted.
- TASK-005 backend operation contract accepted.
- Direct-to-`dev` private pre-alpha workflow explicitly selected by the user.

## Branch context

Implementation mode:

```text
direct-to-dev
```

Suggested branch name, if using a task branch:

```text
task-006-workflow-planning-skeleton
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

- Add workflow planning errors.
- Add a behavior-light immutable `ResolvedStage` model.
- Add an immutable `WorkflowPlan` model.
- Add `build_workflow_plan(...)`.
- Canonicalize stages by `StageRecord.index`.
- Reject empty stage lists.
- Reject stages from a different workflow.
- Reject duplicate stage IDs.
- Reject duplicate or non-contiguous stage indexes.
- Resolve each stage through `BackendOperationRegistry.validate_stage(...)`.
- Fill omitted stage `consumes`/`produces` contracts from the matched
  `BackendOperation`.
- Preserve explicit valid stage `consumes`/`produces` contracts.
- Add a coarse product-availability check requiring consumed ProductTypes to be
  produced by an earlier resolved stage.
- Add tests for successful planning, resolution behavior, validation failures,
  and import isolation.

## Non-scope

- Exact producer/dependency resolution.
- Explicit dependency selectors or stage references.
- Branch/fan-out dependency semantics beyond coarse upstream availability.
- Job expansion over systems or conformers.
- Execution-plan generation.
- Executor.
- Attempt directory creation.
- Product or artifact registration during execution.
- `RunStore` integration.
- Fake backend execution.
- RDKit backend.
- ORCA backend.
- CLI.
- Exports.
- New runtime dependencies.

## Expected files or modules

Created:

- `src/molsemble/workflow/errors.py`
- `src/molsemble/workflow/planner.py`
- `tests/workflow/test_planner.py`
- `tests/workflow/test_workflow_import_isolation.py`

Updated:

- project-control docs listed in the documentation section.

## Architecture constraints

- `molsemble.workflow` package import must remain lightweight and must not import
  backend modules, config, storage, YAML, RDKit, or ORCA-specific modules.
- `molsemble.workflow.planner` may import backend contract/registry classes
  because it resolves stages against backend capabilities.
- `molsemble.workflow.planner` must not import runtime-heavy or I/O layers such
  as config, storage, YAML, fake backend implementations, RDKit, ORCA-specific
  modules, or external backend code.
- `ResolvedStage` must remain a behavior-light data container, not a smart
  workflow object.
- `StageRecord.index` is canonical top-level stage order, not a complete DAG or
  exact dependency graph.
- Product availability validation is coarse and must not select exact producer
  product instances.

## Dependency changes

No dependency changes.

## StageKind or backend-operation changes

No new StageKinds or backend operations were added.

TASK-006 consumes the TASK-005 StageKind/backend-operation contract and the fake
backend declarations for tests.

## Acceptance criteria

- `build_workflow_plan(...)` returns a `WorkflowPlan` for a coherent fake
  workflow.
- Planned stages are returned in canonical `StageRecord.index` order.
- `ResolvedStage` stores the original `StageRecord`, matched `BackendOperation`,
  and effective `consumes`/`produces` contracts.
- Omitted product contracts are filled from backend operations.
- Valid explicit product contracts are preserved.
- Empty stage lists are rejected.
- Stages from another workflow are rejected.
- Duplicate stage IDs are rejected.
- Duplicate or non-contiguous stage indexes are rejected.
- Unknown backend operations are rejected.
- StageKind/backend-operation mismatches are rejected.
- Consumed product types unavailable from earlier stages are rejected.
- Workflow import isolation remains intact.
- Planner import isolation remains intact.

## Suggested final commit

```text
feat(workflow): add workflow planning skeleton
```

## Tests required

- Unit tests for successful fake workflow planning.
- Unit tests for omitted and explicit product-contract behavior.
- Unit tests for canonical stage ordering.
- Unit tests for planner validation failures.
- Unit tests for `ResolvedStage` immutability.
- Subprocess import-isolation tests for `molsemble.workflow` and
  `molsemble.workflow.planner`.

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
python -c "import molsemble; import molsemble.core; import molsemble.config; import molsemble.storage; import molsemble.workflow; import molsemble.backends; import molsemble.workflow.planner"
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

- `WorkflowPlan` is an in-memory resolved planning object, not a persisted run
  manifest.
- The planner validates product-type availability only coarsely. It does not
  choose exact producer products when multiple earlier stages produce the same
  ProductType.
- Stage indexes provide deterministic top-level order but do not encode a full
  dependency graph.
- No job, attempt, product instance, artifact, restart, or storage integration
  exists yet.
- Branching/fan-out workflows will need more precise dependency semantics later.

## Change-control notes

This task records workflow-planning decisions in `project/decisions.md` but does
not change the first alpha boundary or dependency stance.

## Context promotion and archive notes

Promote to active docs:

- `ResolvedStage` is the behavior-light resolved stage container.
- `WorkflowPlan` stores backend-resolved stages in canonical order.
- `build_workflow_plan(...)` is validation/resolution only, not execution.
- Stage indexes define canonical top-level order, not exact dependency edges.
- Product availability validation is coarse and producer selection is deferred.

## Completion notes

Summary of changes:

- Added workflow planning error type.
- Added `ResolvedStage`, `WorkflowPlan`, and `build_workflow_plan(...)`.
- Added validation for stage identity, ordering, backend-operation compatibility,
  effective product contracts, and coarse upstream product availability.
- Added workflow planner and import-isolation tests.

Files changed:

- `src/molsemble/workflow/errors.py`
- `src/molsemble/workflow/planner.py`
- `tests/workflow/test_planner.py`
- `tests/workflow/test_workflow_import_isolation.py`
- project-control docs listed above

Validation performed:

- `PYTHONPATH=src python -m pytest -q` - passed with `98 passed`.
- `PYTHONPATH=src python -m compileall -q src tests` - passed.

Known limitations:

- Ruff was unavailable in the assistant container.
- `python -m pip check` reports an unrelated global MoviePy/Pillow conflict in
  the assistant container.
- Exact dependency resolution, job expansion, execution, storage integration,
  and restart behavior remain future work.

Suggested final commit:

```text
feat(workflow): add workflow planning skeleton
```
