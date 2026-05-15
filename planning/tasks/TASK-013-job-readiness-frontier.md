# TASK-013: Job readiness/frontier model

## Status

Completed; code accepted and documented for direct-to-`dev` private pre-alpha
workflow.

## Goal

Add a pure workflow-layer input-readiness frontier that combines resolved
stage-level dependencies, current execution targets, and target-aware product
availability to report which stage-target pairs are currently input-ready or
blocked.

## Background

TASK-011 added `ExecutionTarget` and `TargetCatalog` as a normalized view of
currently known entry/system/conformer targets. TASK-012 added
`ProductAvailabilityIndex` as a target-aware lookup over available products. The
next workflow layer needs to answer a distinct question: for each stage and
current target, are the input products selected by dependency resolution
available now?

This task adds that input-readiness layer only. It prepares for future job
expansion, but it does not create `JobRecord` instances, choose exact input
products among multiple matches, mutate storage, decide reuse, or execute
backends.

## Design references

- `project/DESIGN.md` - separation of dependency semantics, readiness, and
  traversal; target catalog, product availability, and readiness semantics.
- `project/ARCHITECTURE.md` - workflow package responsibilities and import
  boundaries.
- `project/BACKLOG.md` - Phase 5 completion state and next execution-layer work.
- `project/decisions.md` - accepted WorkflowReadinessFrontier design decision.

## Preconditions

- TASK-001 package skeleton accepted.
- TASK-002 core records/vocabulary accepted.
- TASK-003 config loading accepted.
- TASK-004 RunStore/storage foundation accepted.
- TASK-005 backend operation contract accepted.
- TASK-006 workflow planning skeleton accepted.
- TASK-007 stage dependency resolution policies accepted.
- TASK-008 backend operation target-scope contract accepted.
- TASK-009 backend operation product-output contract accepted.
- TASK-010 execution traversal architecture refinement accepted.
- TASK-011 traversal-neutral target catalog accepted.
- TASK-012 product-instance availability lookup accepted.
- Direct-to-`dev` private pre-alpha workflow explicitly selected by the user.

## Branch context

Implementation mode:

```text
direct-to-dev
```

Suggested branch name, if using a task branch:

```text
task-013-job-readiness-frontier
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

- Add `molsemble.workflow.readiness`.
- Add immutable `InputProductRequirement` records.
- Add immutable `StageTargetReadiness` records.
- Add immutable `WorkflowReadinessFrontier` records.
- Add `build_workflow_readiness_frontier(...)` for a `WorkflowDependencyPlan`
  and `ProductAvailabilityIndex`.
- Iterate workflow stages in canonical `WorkflowPlan` order.
- Use each resolved operation's `target_scope` to get current targets from the
  `TargetCatalog` embedded in the availability index.
- For each consumed ProductType, use the selected producer stage from
  `WorkflowDependencyPlan`.
- Query `ProductAvailabilityIndex` by exact target, ProductType, and selected
  producer stage.
- Mark no-input stage-target pairs as ready.
- Mark consuming stage-target pairs as ready only when every consumed ProductType
  has at least one matching available product.
- Preserve candidate producer-stage information from dependency resolution.
- Preserve deterministic stage, target, and product ordering.
- Provide ready/blocked frontier queries.
- Provide readiness lookup by stage ID.
- Provide readiness lookup by `ExecutionTarget` and by target scope/ID.
- Add workflow readiness and import-isolation tests.

## Non-scope

- Job expansion.
- `JobRecord` creation.
- Job IDs or deterministic job/path naming.
- Storage-backed job registration.
- Attempt manifests or attempt directory creation.
- Executor traversal policy.
- `stage_barrier` execution.
- `system_major` traversal.
- Fake backend execution.
- Product or artifact registration.
- Restart/reuse/invalidation logic.
- Output-completion suppression.
- Choosing one exact input product among multiple matching products.
- Dynamic availability refresh after backend execution.
- Explicit YAML dependency selectors.
- Fan-out selector semantics.
- RDKit.
- ORCA.
- CLI.

## Implemented files or modules

Runtime code:

- `src/molsemble/workflow/readiness.py`

Tests:

- `tests/workflow/test_readiness.py`
- updates to `tests/workflow/test_workflow_import_isolation.py`

Project-control updates after code acceptance:

- `README.md`
- `project/PROJECT.md`
- `project/DESIGN.md`
- `project/ARCHITECTURE.md`
- `project/BACKLOG.md`
- `project/STATUS.md`
- `project/decisions.md`
- `planning/tasks/TASK-013-job-readiness-frontier.md`
- `planning/sessions/2026-05-15-task-013-job-readiness-frontier.md`

## Architecture constraints

- Readiness is an in-memory workflow query view, not a persisted registry record.
- Readiness must use already resolved dependency plans and already indexed
  product availability; it must not infer new dependency semantics.
- Readiness must use the `TargetCatalog` embedded in the
  `ProductAvailabilityIndex` to avoid mismatched target/product snapshots.
- Readiness must use exact target-aware product availability.
- Readiness must filter available inputs by the selected producer stage from
  dependency resolution.
- Readiness is input-readiness only. It must not decide whether a job should be
  created when equivalent outputs already exist.
- Multiple matching products may satisfy an input requirement; choosing one
  belongs to future job expansion or dependency-selection policy.
- `molsemble.workflow.readiness` must not import backend implementations, config,
  storage, YAML, RDKit, ORCA-specific modules, or CLI code.

## Dependency changes

No dependency changes.

## StageKind or backend-operation changes

No StageKind or backend-operation contract changes.

## Acceptance criteria

- `build_workflow_readiness_frontier(...)` builds an immutable frontier from a
  `WorkflowDependencyPlan` and `ProductAvailabilityIndex`.
- The frontier includes stage-target pairs for currently known targets matching
  each stage's operation target scope.
- No-input stages are ready for their current targets.
- Consuming stages are ready only when every consumed ProductType has at least
  one matching available product.
- Input lookup uses the producer stage selected by dependency resolution.
- Pipeline readiness prefers the latest selected producer stage, not any earlier
  producer.
- Blocked stage-target pairs report missing ProductTypes.
- Query helpers for ready records, blocked records, stages, and targets are
  implemented and tested.
- Invalid stage or target lookups fail explicitly.
- Import isolation is tested.
- Existing package validation still passes.

## Suggested final commit

```text
feat(workflow): add readiness frontier model
```

## Tests required

```bash
PYTHONPATH=src python -m pytest -q
PYTHONPATH=src python -m pytest tests/workflow -q
PYTHONPATH=src python -m compileall -q src tests
PYTHONPATH=src python -m ruff check src tests
python -m pip check
```

## Documentation required

Completed in this docs/logging patch:

- `README.md`
- `project/PROJECT.md`
- `project/DESIGN.md`
- `project/ARCHITECTURE.md`
- `project/BACKLOG.md`
- `project/STATUS.md`
- `project/decisions.md`
- `planning/tasks/TASK-013-job-readiness-frontier.md`
- `planning/sessions/2026-05-15-task-013-job-readiness-frontier.md`

## Validation commands

Recommended local validation:

```bash
python -m pip install -e '.[dev]'
PYTHONPATH=src python -m pytest -q
PYTHONPATH=src python -m pytest tests/workflow -q
PYTHONPATH=src python -m compileall -q src tests
PYTHONPATH=src python -m ruff check src tests
python -m pip check
```

Assistant-environment validation performed:

```bash
PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q
PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest tests/workflow -q
PYTHONPATH=src python -m compileall -q src tests
```

The assistant container did not have Ruff installed. `python -m pip check`
reported an unrelated global MoviePy/Pillow conflict in the assistant container.

## Risks and caveats

- Readiness is input-readiness only. It does not decide whether existing outputs
  make work reusable or unnecessary.
- A no-input stage remains ready for all current targets even when outputs from a
  prior run are already present. Suppression belongs to future job expansion,
  reuse, and invalidation policy.
- Readiness returns all matching available products for an input requirement. It
  deliberately does not choose a canonical product instance.
- Readiness uses exact target matching only. Ancestor/descendant aggregation,
  explicit selectors, and fan-out semantics remain future work.
- The frontier is a snapshot. It does not define how an executor refreshes
  readiness after backend execution registers new products.

## Change-control notes

This task followed the two-stage development loop: code-only patch first, then
project-control documentation and logging after user acceptance.

## Context promotion and archive notes

Promoted to active project-control files:

- Readiness is a pure in-memory input-readiness view over dependency plans,
  target catalogs, and product availability indexes.
- `WorkflowReadinessFrontier` reports ready and blocked stage-target pairs.
- Readiness is not job expansion, job identity, exact input-product choice,
  storage I/O, product registration, reuse/output suppression, execution, or
  traversal.

Completed or superseded task files are historical context. They should not be
treated as current instructions unless reactivated by a later task or explicit
user command.

## Completion notes

Implemented job readiness/frontier modeling for TASK-013.

Runtime code:

- `src/molsemble/workflow/readiness.py`

Tests:

- `tests/workflow/test_readiness.py`
- `tests/workflow/test_workflow_import_isolation.py`

Project-control files updated:

- `README.md`
- `project/PROJECT.md`
- `project/DESIGN.md`
- `project/ARCHITECTURE.md`
- `project/BACKLOG.md`
- `project/STATUS.md`
- `project/decisions.md`
- `planning/tasks/TASK-013-job-readiness-frontier.md`
- `planning/sessions/2026-05-15-task-013-job-readiness-frontier.md`

Validation:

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

Known limitations:

- No job expansion yet.
- No `JobRecord` creation or storage-backed job registration yet.
- No output/reuse suppression yet.
- No exact single-product input selection yet.
- No executor or fake backend execution yet.

Follow-up work:

- TASK-014 should add initial job expansion over ready stage-target pairs without
  storage-backed job registration, attempt directories, executor traversal, fake
  backend execution, product/artifact registration, or restart/reuse logic.
