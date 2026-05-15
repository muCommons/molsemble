# Session: 2026-05-15 TASK-009 Backend operation product-output contract

## Task or goal

`planning/tasks/TASK-009-backend-operation-product-output-contract.md`

## Branch context

- Implementation mode: direct-to-dev
- Branch: dev
- Base branch: dev
- Target branch: dev
- Integration policy: direct user-made atomic commit/amend on `dev` for private
  solo pre-alpha development

## Starting context

TASK-001 through TASK-008 were accepted. The repository had a package skeleton,
backend-neutral core records, structural config loading, filesystem RunStore
storage foundation, declarative backend operation contracts, fake backend
capability declarations, backend operation target scopes, in-memory workflow
planning, and stage-level dependency resolution with strict and pipeline
policies. TASK-009 started from the accepted TASK-008 state.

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

Historical context from completed TASK-001 through TASK-008 was used only as
needed to preserve current task/session/status style.

## Actions taken

Implemented code-first TASK-009 after identifying that operation target scope
alone is insufficient for future product registration. The accepted design makes
`BackendOperation.outputs` the canonical output contract and keeps
`BackendOperation.produces` as a derived ProductType view for StageRecord
compatibility and stage-level planning.

During review, the enum name `ProductOutputMultiplicity` was judged heavier than
necessary. It was renamed to `OutputMultiplicity` before documentation/logging.
No other runtime behavior was changed during that correction.

After user acceptance, completed documentation:

- added `ProductOutputSpec` and `OutputMultiplicity` to backend operation docs;
- documented `outputs` as canonical and `produces` as derived;
- documented fake backend output scopes and multiplicities;
- removed product-output scope/multiplicity declarations from the remaining
  Phase 4 backlog;
- recorded the product-output-spec decision in `project/decisions.md`.

## Decisions made

Recorded in `project/decisions.md`:

- Use product output specs as the canonical operation output contract.

## Files changed

Code/test files:

- `src/molsemble/backends/base.py`
- `src/molsemble/backends/__init__.py`
- `src/molsemble/backends/fake/__init__.py`
- `tests/backends/test_backend_operation.py`
- `tests/backends/test_backend_registry.py`
- `tests/backends/test_fake.py`
- `tests/workflow/test_planner.py`

Documentation/control files:

- `README.md`
- `project/PROJECT.md`
- `project/DESIGN.md`
- `project/ARCHITECTURE.md`
- `project/BACKLOG.md`
- `project/STATUS.md`
- `project/decisions.md`
- `planning/tasks/TASK-009-backend-operation-product-output-contract.md`
- `planning/sessions/2026-05-15-task-009-backend-operation-product-output-contract.md`

## Tests run

```bash
PYTHONPATH=src python -m pytest -q
# 120 passed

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

No blocking code issues were found. The only review correction was naming:
`ProductOutputMultiplicity` was shortened to `OutputMultiplicity`.

## Backlog updates

Updated Phase 4 to mark product-output scope/multiplicity declarations as
completed in TASK-009. Executable fake backend behavior, fake failure behavior,
and backend status/error mapping remain future work.

## Status updates

Updated `project/STATUS.md` to mark TASK-009 complete, record the implemented
output contract, and set TASK-010 selection as the next step.

## Context promoted to active docs

- `BackendOperation.outputs` is canonical.
- `BackendOperation.produces` is derived from output specs.
- `ProductOutputSpec` declares ProductType, output ProductScope, and
  OutputMultiplicity.
- Fake backend output scopes and multiplicities are declared.
- Fake execution and product/artifact registration remain future work.

## Process lessons for future tasks

Small public API names should be reviewed before logging/docs. If a name feels
heavy during review and the code is still pre-alpha/private, prefer a clean
rename before recording the task in active project docs.

## Suggested final commit

```text
feat(backends): declare operation product outputs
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

Historical after TASK-009 is committed/amended on `dev`.

## Next recommended session

Select and specify TASK-010, likely target-source inventory or a limited
execution-plan skeleton now that operation target scopes and product output specs
are declared.
