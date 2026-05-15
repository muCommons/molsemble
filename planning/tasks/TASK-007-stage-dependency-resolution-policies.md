# TASK-007: Stage dependency resolution policies

## Status

Completed; code-reviewed and accepted for direct-to-`dev` private pre-alpha
workflow.

## Goal

Add a workflow-layer stage-dependency resolver that turns a backend-resolved
`WorkflowPlan` into inspectable stage-level product dependencies using explicit
resolution policies.

## Background

TASK-006 added `WorkflowPlan` and `ResolvedStage`, but it only performed a coarse
upstream ProductType availability check. That was enough to reject workflows
where a stage consumes a product type that no earlier stage can produce, but it
did not record which earlier stage supplies each consumed product type.

TASK-007 adds this stage-level dependency-resolution layer without adding job
expansion, product-instance resolution, YAML input selectors, execution, storage
mutation, or backend runtime behavior. The design intentionally supports two
policies: a strict DAG-safe policy and a pipeline-convenience policy for simple
linear refinement workflows.

## Design references

- `project/PROJECT.md` - current pre-alpha implementation boundary.
- `project/DESIGN.md` - workflow semantics, product-dependency semantics, and
  backend-operation contract semantics.
- `project/ARCHITECTURE.md` - workflow layer architecture and import boundaries.
- `project/decisions.md` - dependency-resolution decisions recorded for
  TASK-007.

## Preconditions

- TASK-001 package skeleton accepted.
- TASK-002 core records/vocabulary accepted.
- TASK-003 config loading accepted.
- TASK-004 RunStore/storage foundation accepted.
- TASK-005 backend operation contract accepted.
- TASK-006 workflow planning skeleton accepted.
- Direct-to-`dev` private pre-alpha workflow explicitly selected by the user.

## Branch context

Implementation mode:

```text
direct-to-dev
```

Suggested branch name, if using a task branch:

```text
task-007-stage-dependency-resolution-policies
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

- Add a workflow dependency-resolution module.
- Add `DependencyResolutionMode` with `STRICT` and `PIPELINE` policies.
- Add behavior-light immutable `StageDependency` records.
- Add immutable `WorkflowDependencyPlan` records.
- Add `resolve_stage_dependencies(...)` for resolving stage-level product
  dependencies from a `WorkflowPlan`.
- In `STRICT` mode, infer a dependency only when exactly one earlier stage
  produces the consumed ProductType.
- In `PIPELINE` mode, treat the canonical stage list as a linear refinement
  pipeline and select the latest earlier producer.
- Preserve all candidate producer stage IDs and indexes in each
  `StageDependency` for inspection.
- Keep missing-producer errors in dependency resolution.
- Support string normalization for dependency-resolution modes.
- Keep the workflow planner and resolved stage objects behavior-light.
- Compare explicit stage `consumes`/`produces` contracts as semantic sets rather
  than tuple-order-sensitive sequences.
- Normalize effective stage product contracts to backend-operation order.
- Reject duplicate explicit product-contract entries.
- Add tests for strict and pipeline dependency resolution, ambiguity handling,
  candidate recording, import isolation, product-contract comparison, and
  product-contract normalization.

## Non-scope

- YAML or config syntax for explicit dependency selectors.
- User-facing `inputs:` or `from_stage:` schema.
- Product-instance dependency resolution.
- Conformer-level or job-level dependency resolution.
- Stage fan-out selector semantics.
- Execution-plan generation.
- Job expansion over systems or conformers.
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

- `src/molsemble/workflow/dependencies.py`
- `tests/workflow/test_dependencies.py`

Updated:

- `src/molsemble/backends/registry.py`
- `src/molsemble/workflow/planner.py`
- `tests/backends/test_backend_registry.py`
- `tests/workflow/test_planner.py`
- `tests/workflow/test_workflow_import_isolation.py`
- project-control docs listed in the documentation section.

## Architecture constraints

- `molsemble.workflow` package import must remain lightweight and must not import
  backend modules, config, storage, YAML, RDKit, or ORCA-specific modules.
- `molsemble.workflow.planner` may import backend contract/registry classes, but
  must not import backend runtime implementations, config, storage, YAML, RDKit,
  or ORCA-specific modules.
- `molsemble.workflow.dependencies` may import `WorkflowPlan` and `ResolvedStage`,
  but must not import backend runtime implementations, config, storage, YAML,
  RDKit, or ORCA-specific modules.
- `ResolvedStage`, `StageDependency`, and `WorkflowDependencyPlan` must remain
  behavior-light data containers.
- Dependency-resolution policy must live in functions, not in smart stage objects.
- `StageRecord.index` remains canonical top-level order, not a complete DAG.
- Pipeline dependency resolution must be explicit by selected mode, not a hidden
  default.

## Dependency changes

No dependency changes.

## StageKind or backend-operation changes

No new StageKinds or backend operations were added.

TASK-007 consumes the existing TASK-005/TASK-006 backend-operation and workflow
planning foundations.

## Acceptance criteria

- `resolve_stage_dependencies(...)` returns a `WorkflowDependencyPlan` for a
  coherent `WorkflowPlan`.
- `STRICT` mode infers dependencies only when exactly one earlier producer exists.
- `STRICT` mode rejects ambiguous product dependencies when multiple earlier
  producers exist.
- `PIPELINE` mode selects the latest earlier producer when multiple earlier
  producers exist.
- `StageDependency` records preserve all candidate producer stage IDs and
  indexes.
- Missing consumed product producers are rejected.
- Dependency resolution respects canonical `WorkflowPlan` stage order.
- Dependency-resolution mode strings are normalized.
- Unknown dependency-resolution modes are rejected.
- Dependency models are immutable.
- Workflow dependency import isolation remains intact.
- Explicit stage product contracts are order-insensitive.
- Effective product contracts are normalized to backend-operation order.
- Duplicate explicit product-contract entries are rejected.

## Suggested final commit

```text
feat(workflow): add dependency resolution policies
```

## Tests required

- Unit tests for strict unique-producer inference.
- Unit tests for strict ambiguity rejection.
- Unit tests for pipeline latest-producer selection.
- Unit tests for candidate producer recording.
- Unit tests for missing-producer failures.
- Unit tests for canonical ordering behavior.
- Unit tests for dependency model immutability.
- Unit tests for order-insensitive explicit product contracts.
- Unit tests for duplicate explicit product-contract rejection.
- Subprocess import-isolation tests for `molsemble.workflow.dependencies`.

## Documentation required

Completed after code review:

- `README.md`
- `project/PROJECT.md`
- `project/DESIGN.md`
- `project/ARCHITECTURE.md`
- `project/BACKLOG.md`
- `project/STATUS.md`
- `project/decisions.md`
- `planning/tasks/TASK-007-stage-dependency-resolution-policies.md`
- `planning/sessions/2026-05-15-task-007-stage-dependency-resolution-policies.md`

## Validation commands

Recommended local validation:

```bash
python -m pip install -e '.[dev]'
PYTHONPATH=src python -m pytest -q
PYTHONPATH=src python -m compileall -q src tests
PYTHONPATH=src python -m ruff check src tests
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

- `WorkflowDependencyPlan` is an in-memory stage-level dependency object, not a
  persisted execution plan.
- `StageDependency` selects producer stages, not exact product instances.
- `PIPELINE` mode is convenient for linear refinement workflows but must remain
  explicit because it resolves ambiguity by policy.
- `STRICT` mode is safer for DAG-like workflows but can reject normal linear
  refinement workflows until explicit dependency selectors are added.
- No YAML input-selector syntax exists yet.
- No job, attempt, product instance, artifact, restart, or storage integration
  exists yet.

## Change-control notes

This task records dependency-resolution decisions in `project/decisions.md` but
does not change the first alpha boundary or dependency stance.

## Context promotion and archive notes

Promote to active docs:

- Stage-level dependency resolution is separate from workflow contract planning.
- `STRICT` mode requires a unique earlier producer.
- `PIPELINE` mode selects the latest earlier producer and records candidates.
- Explicit dependency wiring/selectors remain future work.
- Product-contract comparison is order-insensitive, while effective contracts are
  normalized to backend-operation order.

## Completion notes

Summary of changes:

- Added `DependencyResolutionMode`, `StageDependency`, `WorkflowDependencyPlan`,
  and `resolve_stage_dependencies(...)`.
- Added strict and pipeline dependency-resolution policies.
- Added candidate-producer recording for inspectability.
- Made explicit backend product-contract validation order-insensitive.
- Normalized effective product contracts to backend-operation order.
- Added dependency-resolution, product-contract, and import-isolation tests.

Files changed:

- `src/molsemble/workflow/dependencies.py`
- `src/molsemble/backends/registry.py`
- `src/molsemble/workflow/planner.py`
- `tests/workflow/test_dependencies.py`
- `tests/backends/test_backend_registry.py`
- `tests/workflow/test_planner.py`
- `tests/workflow/test_workflow_import_isolation.py`
- project-control docs listed above

Validation performed:

- `PYTHONPATH=src python -m pytest -q` - passed with `113 passed`.
- `PYTHONPATH=src python -m compileall -q src tests` - passed.

Known limitations:

- Ruff was unavailable in the assistant container.
- `python -m pip check` reports an unrelated global MoviePy/Pillow conflict in
  the assistant container.
- Explicit dependency selectors, product-instance dependency resolution, job
  expansion, execution, storage integration, and restart behavior remain future
  work.

Suggested final commit:

```text
feat(workflow): add dependency resolution policies
```
