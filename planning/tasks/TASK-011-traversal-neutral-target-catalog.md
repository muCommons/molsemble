# TASK-011: Traversal-neutral target catalog

## Status

Completed; code accepted and documented for direct-to-`dev` private pre-alpha
workflow.

## Goal

Add a traversal-neutral workflow target catalog over entries, systems, and
conformers so later job-readiness and executor layers can query available
execution targets without hardcoding a stage-major or system-major traversal.

## Background

TASK-008 made backend operations declare the scope targeted by one logical job,
and TASK-009 made operation outputs declare product scopes and multiplicities.
TASK-010 then refined the architecture so workflow dependency semantics,
target/job readiness, and scheduler traversal policy are separate concepts.

The next implementation step was to provide a normalized, validated catalog of
currently known executable objects. This catalog should preserve entry/system /
conformer parent context and support grouping queries needed by both planned
traversal styles:

- `stage_barrier`: query all targets of the scope needed by a stage;
- `system_major`: query targets belonging to one system.

## Design references

- `project/DESIGN.md` - target catalog, traversal neutrality, and target
  identity semantics.
- `project/ARCHITECTURE.md` - workflow package responsibilities and import
  boundaries.
- `project/BACKLOG.md` - Phase 5 completion state and next execution-layer work.
- `project/decisions.md` - accepted TargetCatalog design decision.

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
- Direct-to-`dev` private pre-alpha workflow explicitly selected by the user.

## Branch context

Implementation mode:

```text
direct-to-dev
```

Suggested branch name, if using a task branch:

```text
task-011-traversal-neutral-target-catalog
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

- Add `molsemble.workflow.targets`.
- Add behavior-light immutable `ExecutionTarget` records.
- Add immutable `TargetCatalog` query container.
- Add `build_target_catalog(...)` for Entry/System/Conformer records.
- Preserve parent context for entry, system, and conformer targets.
- Support grouping queries by target scope, entry ID, and system ID.
- Validate duplicate entry/system/conformer IDs.
- Validate system-to-entry and conformer-to-system parent relationships.
- Resolve missing conformer `entry_id` through the parent system in target
  context without mutating the original `ConformerRecord`.
- Reject unsupported target scopes such as job, attempt, and run.
- Add workflow target-catalog and import-isolation tests.

## Non-scope

- Job expansion.
- `JobRecord` creation.
- RunStore integration.
- Reading target catalogs from storage.
- Dynamic catalog refresh after backend execution.
- Product-instance availability lookup.
- Job readiness/frontier model.
- Scheduler traversal policy implementation.
- Executor implementation.
- Fake backend execution.
- Conformer creation by a backend.
- Attempt directories.
- Restart/reuse logic.
- RDKit.
- ORCA.
- CLI.

## Implemented files or modules

Runtime code:

- `src/molsemble/workflow/targets.py`

Tests:

- `tests/workflow/test_targets.py`
- updates to `tests/workflow/test_workflow_import_isolation.py`

Project-control updates after code acceptance:

- `README.md`
- `project/PROJECT.md`
- `project/DESIGN.md`
- `project/ARCHITECTURE.md`
- `project/BACKLOG.md`
- `project/STATUS.md`
- `project/decisions.md`
- `planning/tasks/TASK-011-traversal-neutral-target-catalog.md`
- `planning/sessions/2026-05-15-task-011-traversal-neutral-target-catalog.md`

## Architecture constraints

- Target catalog is an in-memory workflow view, not a persisted registry record.
- Target catalog must not schedule work, create jobs, mutate storage, or execute
  backends.
- Target catalog must preserve enough parent context to support later
  stage-barrier and system-major traversal policies.
- Registry identities remain globally unambiguous; local per-system conformer
  labels remain a future path/job-name concern, not catalog identity.
- `molsemble.workflow.targets` must not import backend implementations, config,
  storage, YAML, RDKit, ORCA-specific modules, or CLI code.

## Dependency changes

No dependency changes.

## StageKind or backend-operation changes

No StageKind or backend-operation contract changes.

## Acceptance criteria

- `build_target_catalog(...)` builds entry, system, and conformer targets from
  backend-neutral core records.
- `ExecutionTarget` validates scope-specific context.
- `TargetCatalog` rejects duplicate `(scope, target_id)` pairs.
- Target-catalog builder rejects duplicate record IDs and inconsistent parent
  relationships.
- Target-catalog queries by scope, entry, and system are implemented and tested.
- Unsupported target scopes are rejected with `WorkflowPlanningError`.
- Import isolation is tested.
- Existing package validation still passes.

## Suggested final commit

```text
feat(workflow): add traversal-neutral target catalog
```

## Tests required

```bash
PYTHONPATH=src python -m pytest -q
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
- `planning/tasks/TASK-011-traversal-neutral-target-catalog.md`
- `planning/sessions/2026-05-15-task-011-traversal-neutral-target-catalog.md`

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
PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q
PYTHONPATH=src python -m pytest tests/workflow -q
PYTHONPATH=src python -m compileall -q src tests
```

The assistant container did not have Ruff installed. `python -m pip check`
reported an unrelated global MoviePy/Pillow conflict in that container.

## Risks and caveats

- Target catalog is a snapshot of known records. It does not yet define how a
  running executor refreshes targets after conformer generation creates new
  conformers.
- Entry/system/conformer targets are supported; job/attempt/run targets are not
  represented by this catalog.
- Product-instance availability and job readiness remain future work.
- Local conformer labels are still a future storage/path concern; catalog target
  IDs remain globally unambiguous record IDs.

## Change-control notes

This task followed the two-stage development loop: code-only patch first, then
project-control/docs update after user acceptance.

## Context promotion and archive notes

Promote to active docs:

- `TargetCatalog` is the current traversal-neutral catalog of known
  entry/system/conformer execution targets.
- `ExecutionTarget` stores normalized parent context for future job expansion
  and traversal policies.
- Next implementation should move to product-instance availability lookup, not
  executor scheduling.

## Completion notes

Summary of changes:

- Added `molsemble.workflow.targets` with `ExecutionTarget`, `TargetCatalog`, and
  `build_target_catalog(...)`.
- Added validation for duplicate identifiers, parent relationship consistency,
  unsupported target scopes, and target context.
- Added grouping queries by scope, entry, and system.
- Added target-catalog and import-isolation tests.
- Updated project-control docs to mark TASK-011 complete and set the next task
  to product-instance availability lookup.

Validation:

```bash
PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q
# 138 passed

PYTHONPATH=src python -m pytest tests/workflow -q
# 48 passed

PYTHONPATH=src python -m compileall -q src tests
# passed
```

Ruff was not installed in the assistant container. `python -m pip check` reported
an unrelated global MoviePy/Pillow conflict in the assistant container.

Known limitations:

- No product-instance lookup, readiness/frontier model, job expansion, storage
  mutation, attempt directories, executor, fake execution, restart/reuse logic,
  RDKit, ORCA, CLI, or exports were added.

Suggested final squash commit:

```text
feat(workflow): add traversal-neutral target catalog
```
