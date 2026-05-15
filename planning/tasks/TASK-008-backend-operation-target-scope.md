# TASK-008: Backend operation target-scope contract

## Status

Completed; code-reviewed and accepted for direct-to-`dev` private pre-alpha
workflow.

## Goal

Add a required target-scope declaration to `BackendOperation` so each backend
operation declares the logical record/object scope targeted by one future job.

## Background

TASK-005 added declarative backend operation contracts, TASK-006 added
backend-resolved workflow planning, and TASK-007 added stage-level dependency
resolution policies. The next execution-planning layer will eventually need to
create `JobRecord` objects with `target_type` and `target_id`, but before it can
do that safely each operation must declare what kind of object one logical job
runs on.

For the first alpha path, conformer generation is system-level while geometry
optimization and single-point calculation are conformer-level. TASK-008 records
that distinction declaratively in the backend-operation contract without adding
job expansion or execution behavior.

## Design references

- `project/PROJECT.md` - current pre-alpha implementation boundary.
- `project/DESIGN.md` - BackendOperation and workflow/job semantics.
- `project/ARCHITECTURE.md` - backend layer architecture and import boundaries.
- `project/decisions.md` - target-scope contract decision recorded for TASK-008.

## Preconditions

- TASK-001 package skeleton accepted.
- TASK-002 core records/vocabulary accepted.
- TASK-003 config loading accepted.
- TASK-004 RunStore/storage foundation accepted.
- TASK-005 backend operation contract accepted.
- TASK-006 workflow planning skeleton accepted.
- TASK-007 stage dependency resolution policies accepted.
- Direct-to-`dev` private pre-alpha workflow explicitly selected by the user.

## Branch context

Implementation mode:

```text
direct-to-dev
```

Suggested branch name, if using a task branch:

```text
task-008-backend-operation-target-scope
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

- Add required `target_scope` to `BackendOperation`.
- Use existing `ProductScope` vocabulary for `target_scope`.
- Update fake backend operation declarations:
  - `fake.generate_conformers` targets `ProductScope.SYSTEM`;
  - `fake.optimize` targets `ProductScope.CONFORMER`;
  - `fake.single_point` targets `ProductScope.CONFORMER`.
- Update backend-operation tests for string normalization and required-field
  validation.
- Update fake backend tests for declared target scopes.
- Update planner tests to confirm matched operations preserve target scopes.
- Keep the contract declarative and behavior-light.

## Non-scope

- Execution-plan generation.
- Job expansion over systems or conformers.
- Product-instance dependency resolution.
- Product-output scope mapping.
- Conformer-generation multiplicity semantics.
- `JobRecord` creation.
- `RunStore` mutation.
- Attempt directory creation.
- Product or artifact registration during execution.
- Fake backend execution.
- RDKit backend.
- ORCA backend.
- CLI.
- Exports.
- New runtime dependencies.

## Expected files or modules

Updated:

- `src/molsemble/backends/base.py`
- `src/molsemble/backends/fake/__init__.py`
- `tests/backends/test_backend_operation.py`
- `tests/backends/test_backend_registry.py`
- `tests/backends/test_fake.py`
- `tests/workflow/test_planner.py`
- project-control docs listed in the documentation section.

## Architecture constraints

- `BackendOperation` remains declarative and must not execute jobs, expand jobs,
  mutate storage, or decide workflow policy.
- `target_scope` describes the scope of the record/object targeted by one
  logical job of the operation.
- `target_scope` is an operation/backend contract, not a global StageKind rule.
- Adding `target_scope` must not introduce RDKit, ORCA, storage, config, YAML, or
  CLI imports into the backend contract layer.
- Fake backend declarations remain capability declarations only.

## Dependency changes

No dependency changes.

## StageKind or backend-operation changes

No new StageKinds or backend operations were added.

Existing fake backend operations now declare target scopes:

- `fake.generate_conformers` -> `system`;
- `fake.optimize` -> `conformer`;
- `fake.single_point` -> `conformer`.

## Acceptance criteria

- `BackendOperation` requires a `target_scope` field.
- `BackendOperation` validates string target-scope values through `ProductScope`.
- Fake backend operations expose the expected target scopes.
- Existing backend registry validation remains compatible with the required
  field.
- Workflow planning preserves matched backend operations with target scopes.
- No job expansion, execution, storage integration, or backend runtime behavior
  is added.
- Existing import-isolation guarantees remain intact.

## Suggested final commit

```text
feat(backends): add operation target scope
```

## Tests required

- Unit tests for `BackendOperation.target_scope` normalization.
- Unit tests for missing target-scope validation.
- Unit tests for fake backend target scopes.
- Regression tests for registry/planner behavior with required target scopes.

## Documentation required

Completed after code review:

- `README.md`
- `project/PROJECT.md`
- `project/DESIGN.md`
- `project/ARCHITECTURE.md`
- `project/BACKLOG.md`
- `project/STATUS.md`
- `project/decisions.md`
- `planning/tasks/TASK-008-backend-operation-target-scope.md`
- `planning/sessions/2026-05-15-task-008-backend-operation-target-scope.md`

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

- `target_scope` is not job expansion. It only declares the scope one logical job
  will target later.
- Output product scopes and dynamic product multiplicity remain unresolved. A
  system-level conformer-generation job may create conformer-level products, so
  output-scope mapping should be designed separately.
- StageKind does not globally determine target scope. Target scope belongs on the
  backend-operation contract.
- No executable fake backend behavior exists yet.

## Change-control notes

This task refines the backend-operation contract and records the decision in
`project/decisions.md`. It does not change the first alpha boundary or add new
runtime dependencies.

## Context promotion and archive notes

Promote to active docs:

- `BackendOperation.target_scope` is required.
- Target scope uses `ProductScope` and describes the logical target of one
  future job.
- Target scope is operation/backend-specific, not a StageKind-level invariant.
- Fake conformer generation targets systems; fake optimization and single-point
  calculation target conformers.

## Completion notes

Summary of changes:

- Added required `target_scope` to `BackendOperation`.
- Updated fake backend declarations with system/conformer target scopes.
- Added target-scope validation and fake-declaration tests.
- Updated registry/planner tests for the required field.

Files changed:

- `src/molsemble/backends/base.py`
- `src/molsemble/backends/fake/__init__.py`
- `tests/backends/test_backend_operation.py`
- `tests/backends/test_backend_registry.py`
- `tests/backends/test_fake.py`
- `tests/workflow/test_planner.py`
- project-control docs listed above

Validation performed:

- `PYTHONPATH=src python -m pytest -q` - passed with `115 passed`.
- `PYTHONPATH=src python -m compileall -q src tests` - passed.

Known limitations:

- Ruff was unavailable in the assistant container.
- `python -m pip check` reports an unrelated global MoviePy/Pillow conflict in
  the assistant container.
- Job expansion, product-output scope mapping, execution, storage integration,
  fake backend execution, and restart behavior remain future work.

Suggested final commit:

```text
feat(backends): add operation target scope
```
