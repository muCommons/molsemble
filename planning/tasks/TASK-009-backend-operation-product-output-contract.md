# TASK-009: Backend operation product-output contract

## Status

Completed; code-reviewed and accepted for direct-to-`dev` private pre-alpha
workflow.

## Goal

Add declarative product-output specs to backend operations so each operation
states not only which ProductTypes it produces, but also each output's scope and
expected multiplicity.

## Background

TASK-008 added `BackendOperation.target_scope`, which declares the scope of the
record/object targeted by one future logical job. That is necessary for job
expansion, but it does not describe the scope or multiplicity of produced
products.

For the alpha workflow, this distinction matters most for conformer generation:
one system-targeted conformer-generation job can produce one-or-more
conformer-level geometry products. Optimization and single-point operations are
conformer-targeted, but still produce a mixture of conformer-level scientific
products and job-level raw output bundles. TASK-009 records those product-output
contracts declaratively without implementing execution or product registration.

## Design references

- `project/PROJECT.md` - current pre-alpha implementation boundary.
- `project/DESIGN.md` - BackendOperation and product-output semantics.
- `project/ARCHITECTURE.md` - backend layer architecture and import boundaries.
- `project/decisions.md` - product-output spec decision recorded for TASK-009.

## Preconditions

- TASK-001 package skeleton accepted.
- TASK-002 core records/vocabulary accepted.
- TASK-003 config loading accepted.
- TASK-004 RunStore/storage foundation accepted.
- TASK-005 backend operation contract accepted.
- TASK-006 workflow planning skeleton accepted.
- TASK-007 stage dependency resolution policies accepted.
- TASK-008 backend operation target-scope contract accepted.
- Direct-to-`dev` private pre-alpha workflow explicitly selected by the user.

## Branch context

Implementation mode:

```text
direct-to-dev
```

Suggested branch name, if using a task branch:

```text
task-009-backend-operation-product-output-contract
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

- Add `ProductOutputSpec` for operation output declarations.
- Add `OutputMultiplicity` with initial values `one` and `one_or_more`.
- Make `BackendOperation.outputs` the canonical output contract.
- Keep `BackendOperation.produces` as a derived ProductType tuple for
  StageRecord compatibility and stage-level planning.
- Reject duplicate output ProductTypes in one operation contract.
- Update fake backend operation declarations with output scopes and
  multiplicities.
- Update backend, fake-backend, registry, and planner tests for the new output
  contract.
- Rename the initial heavier enum name to `OutputMultiplicity` before
  documentation/logging.

## Non-scope

- Product registration.
- Artifact registration.
- Conformer record creation.
- Job expansion.
- Attempt directory creation.
- Fake backend execution.
- Fake failure or partial-success behavior.
- Explicit dependency selectors.
- Product-instance dependency resolution.
- Runtime validation of actual output counts.
- Optional output multiplicities such as zero-or-one.
- RDKit backend.
- ORCA backend.
- CLI.
- Exports.
- New runtime dependencies.

## Expected files or modules

Updated:

- `src/molsemble/backends/base.py`
- `src/molsemble/backends/__init__.py`
- `src/molsemble/backends/fake/__init__.py`
- `tests/backends/test_backend_operation.py`
- `tests/backends/test_backend_registry.py`
- `tests/backends/test_fake.py`
- `tests/workflow/test_planner.py`
- project-control docs listed in the documentation section.

## Architecture constraints

- `BackendOperation` remains declarative and must not execute jobs, expand jobs,
  mutate storage, or decide workflow policy.
- `BackendOperation.outputs` is the canonical product-output contract.
- `BackendOperation.produces` is derived from output specs and must not become a
  separate source of truth.
- Output specs declare ProductType, output ProductScope, and
  OutputMultiplicity only; actual product records and artifact paths remain
  future execution/storage concerns.
- Adding output specs must not introduce RDKit, ORCA, storage, config, YAML, or
  CLI imports into the backend contract layer.
- Fake backend declarations remain capability declarations only.

## Dependency changes

No dependency changes.

## StageKind or backend-operation changes

No new StageKinds or backend operations were added.

Existing fake backend operations now declare output specs:

- `fake.generate_conformers`:
  - `geometry` -> `conformer`, `one_or_more`;
  - `generation_summary` -> `system`, `one`.
- `fake.optimize`:
  - `geometry` -> `conformer`, `one`;
  - `energy` -> `conformer`, `one`;
  - `raw_output_bundle` -> `job`, `one`.
- `fake.single_point`:
  - `energy` -> `conformer`, `one`;
  - `raw_output_bundle` -> `job`, `one`.

## Acceptance criteria

- `ProductOutputSpec` validates ProductType, ProductScope, and
  OutputMultiplicity values.
- `BackendOperation` requires non-empty `outputs`.
- `BackendOperation.produces` is derived from `outputs` in declared output
  order.
- Duplicate output ProductTypes are rejected.
- The legacy `produces=` constructor field is rejected by the Pydantic
  `extra='forbid'` model configuration.
- Fake backend operations expose the expected output scopes and multiplicities.
- Existing registry and workflow planner behavior remains compatible through the
  derived `produces` property.
- No execution, storage mutation, product registration, or backend runtime
  behavior is added.
- Existing import-isolation guarantees remain intact.

## Suggested final commit

```text
feat(backends): declare operation product outputs
```

## Tests required

- Unit tests for `ProductOutputSpec` string normalization.
- Unit tests for immutable output specs.
- Unit tests for missing/empty `BackendOperation.outputs` validation.
- Unit tests for duplicate output ProductType rejection.
- Unit tests for fake backend output scopes and multiplicities.
- Regression tests for registry/planner behavior with derived `produces`.
- Import-isolation regression tests.

## Documentation required

Completed after code review:

- `README.md`
- `project/PROJECT.md`
- `project/DESIGN.md`
- `project/ARCHITECTURE.md`
- `project/BACKLOG.md`
- `project/STATUS.md`
- `project/decisions.md`
- `planning/tasks/TASK-009-backend-operation-product-output-contract.md`
- `planning/sessions/2026-05-15-task-009-backend-operation-product-output-contract.md`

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

- Output multiplicity is a declaration only. TASK-009 does not validate actual
  runtime output counts.
- `one_or_more` is required for conformer generation, but the executable fake
  backend and conformer-record creation are still unimplemented.
- Optional outputs are deliberately not modeled yet.
- Job-level raw output bundles are declared as product outputs, but artifact
  registration and artifact/product linking remain future work.
- Output specs do not solve exact product-instance dependency resolution.

## Change-control notes

This task refines the backend-operation contract and records the decision in
`project/decisions.md`. It does not change the first alpha boundary or add new
runtime dependencies.

## Context promotion and archive notes

Promote to active docs:

- `BackendOperation.outputs` is canonical.
- `BackendOperation.produces` is derived and exists for planning compatibility.
- `ProductOutputSpec` records ProductType, output ProductScope, and
  OutputMultiplicity.
- Fake backend output scopes/multiplicities are declared, but fake execution is
  still future work.

## Completion notes

Summary of changes:

- Added `ProductOutputSpec`.
- Added `OutputMultiplicity` with `one` and `one_or_more`.
- Refactored `BackendOperation` to use canonical `outputs` and derived
  `produces`.
- Updated fake backend operation declarations with output scopes and
  multiplicities.
- Renamed the initial heavier enum name to `OutputMultiplicity` before logging.
- Updated tests for output specs, fake declarations, registry compatibility, and
  planner compatibility.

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

- No execution, job expansion, product registration, attempt handling, RDKit,
  ORCA, CLI, or exports were added.

Suggested final squash commit:

```text
feat(backends): declare operation product outputs
```
