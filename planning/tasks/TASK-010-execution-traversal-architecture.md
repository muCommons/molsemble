# TASK-010: Execution traversal architecture refinement

## Status

Completed; docs-only architecture and planning refinement accepted for
direct-to-`dev` private pre-alpha workflow.

## Goal

Refine the execution architecture and alpha roadmap so scheduler traversal is an
explicit policy over ready work rather than an implicit stage-barrier assumption.

## Background

After TASK-009, backend operation contracts know target scopes and product-output
scopes/multiplicities, but the next workflow/execution layers still need to
expand targets, determine readiness, schedule work, create attempts, and register
products. During planning for the next task, a design risk was identified:
phrasing such as "stage-barrier executor" could accidentally hardcode one
traversal strategy into the architecture.

This task records the corrected architecture before further implementation:
stage order and dependency semantics are not the same as scheduler traversal.
The first alpha may implement stage-barrier traversal first, but the executor
architecture must remain compatible with later system-major traversal.

## Design references

- `project/DESIGN.md` - workflow traversal, readiness, and conformer identity
  semantics.
- `project/ARCHITECTURE.md` - workflow module boundaries and traversal-aware
  executor architecture.
- `project/BACKLOG.md` - revised Phase 5 sequence.
- `project/decisions.md` - traversal and conformer-identity decisions.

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
- Direct-to-`dev` private pre-alpha workflow explicitly selected by the user.

## Branch context

Implementation mode:

```text
direct-to-dev
```

Suggested branch name, if using a task branch:

```text
task-010-execution-traversal-architecture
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

- Record that workflow dependency semantics, job readiness, and scheduler
  traversal policy are separate concepts.
- Record `stage_barrier` as the first alpha traversal policy to implement.
- Record `system_major` as a planned compatible traversal policy for end-alpha
  stretch or early post-alpha work.
- Defer entry-major traversal until entry-level execution semantics justify it.
- Record local-per-system conformer enumeration with globally unambiguous
  registry identity.
- Refine the planned workflow module boundaries with target catalog, readiness,
  and traversal-policy concepts.
- Replace hardcoded "stage-barrier executor" roadmap wording with a
  traversal-policy-aware executor sequence.
- Specify the preferred remaining Phase 5 task sequence through fake execution,
  product/artifact registration, executor loop, restart/reuse, and planned
  system-major traversal.

## Non-scope

- Runtime code changes.
- Tests beyond validation that the existing package still passes.
- Target catalog implementation.
- Product-instance lookup implementation.
- Job readiness/frontier implementation.
- Job expansion.
- Storage layout implementation.
- Attempt directories.
- Fake backend execution.
- Scheduler or executor implementation.
- Restart/reuse implementation.
- RDKit backend.
- ORCA backend.
- CLI.
- README/user-doc changes for planned-but-unimplemented behavior.

## Expected files or modules

Updated project-control files:

- `project/PROJECT.md`
- `project/DESIGN.md`
- `project/ARCHITECTURE.md`
- `project/BACKLOG.md`
- `project/STATUS.md`
- `project/decisions.md`
- `planning/tasks/TASK-010-execution-traversal-architecture.md`
- `planning/sessions/2026-05-15-task-010-execution-traversal-architecture.md`

No runtime modules should be created or modified.

## Architecture constraints

- Stage order is not scheduler traversal.
- Stage-level dependency resolution is not exact product-instance resolution.
- Job readiness is not job ordering.
- Traversal policy chooses among ready jobs and must not change product identity,
  backend-operation contracts, or restart/reuse validity.
- `stage_barrier` may be implemented first, but target catalog, readiness,
  storage identity, and restart/reuse logic must remain compatible with later
  `system_major` traversal.
- Paths and remote job-name slugs are not identity; registries/manifests remain
  authoritative.

## Dependency changes

No dependency changes.

## StageKind or backend-operation changes

No StageKind or backend-operation contract changes.

## Acceptance criteria

- Active design docs distinguish workflow dependency semantics, job readiness,
  and scheduler traversal policy.
- Active architecture docs no longer imply that stage-barrier traversal is the
  only executor model.
- Backlog Phase 5 contains a concrete preferred sequence from target catalog to
  executor/restart and planned system-major traversal.
- Conformer enumeration policy is documented as local per system for labels and
  globally unambiguous for registry identity.
- No runtime code is changed.
- Existing tests still pass.

## Suggested final commit

```text
docs(project): refine execution traversal architecture
```

## Tests required

Docs-only task. Existing package validation is sufficient:

```bash
PYTHONPATH=src python -m pytest -q
PYTHONPATH=src python -m compileall -q src tests
```

## Documentation required

Completed in this task:

- `project/PROJECT.md`
- `project/DESIGN.md`
- `project/ARCHITECTURE.md`
- `project/BACKLOG.md`
- `project/STATUS.md`
- `project/decisions.md`
- `planning/tasks/TASK-010-execution-traversal-architecture.md`
- `planning/sessions/2026-05-15-task-010-execution-traversal-architecture.md`

README was deliberately not updated because this task records planned
architecture, not implemented user-facing behavior.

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

- `stage_barrier` remains the only planned first implemented alpha traversal;
  `system_major` is planned compatibility work, not implemented behavior.
- Explicit product-instance selectors are still unresolved.
- Local conformer labels are documented, but no storage/path builder exists yet.
- The exact implementation names for traversal policies may still be refined
  when `workflow/traversal.py` is implemented.

## Change-control notes

This is a docs-only architecture task requested before the next code task. It
changes the Phase 5 plan and records decisions, but does not alter runtime code.

## Context promotion and archive notes

Promote to active docs:

- dependency semantics, readiness, and traversal policy are separate;
- `stage_barrier` first, `system_major` planned compatible traversal;
- local conformer labels per system with globally unique registry identity;
- Phase 5 sequence starts with traversal-neutral target catalog.

## Completion notes

Summary of changes:

- Refined workflow execution semantics in `project/DESIGN.md`.
- Refined workflow module boundaries and execution traversal architecture in
  `project/ARCHITECTURE.md`.
- Replaced hardcoded stage-barrier roadmap wording with a traversal-policy-aware
  Phase 5 task sequence in `project/BACKLOG.md`.
- Updated `project/STATUS.md` and `project/PROJECT.md` to reflect the accepted
  architecture refinement.
- Recorded traversal/readiness and conformer identity decisions in
  `project/decisions.md`.

Validation:

```bash
PYTHONPATH=src python -m pytest -q
# 120 passed

PYTHONPATH=src python -m compileall -q src tests
# passed
```

Ruff was not installed in the assistant container. `python -m pip check` reported
an unrelated global MoviePy/Pillow conflict in the assistant container.

Known limitations:

- No target catalog, readiness model, executor, storage layout, fake execution,
  restart/reuse logic, RDKit, ORCA, CLI, or exports were added.

Suggested final squash commit:

```text
docs(project): refine execution traversal architecture
```
