# TASK-012: Product-instance availability lookup

## Status

Completed; code accepted and documented for direct-to-`dev` private pre-alpha
workflow.

## Goal

Add a traversal-neutral product-availability lookup layer over known
`ProductRecord` instances so later job-readiness code can ask which products are
available for a specific entry, system, or conformer target without creating
jobs, reading storage, or choosing executor traversal.

## Background

TASK-011 added `ExecutionTarget` and `TargetCatalog` as a normalized view of
currently known entry/system/conformer targets. The next workflow layer needs to
answer a distinct question: for a given target, which already-known products are
available as possible inputs?

This task adds that query layer only. It prepares for a future job
readiness/frontier model, but it does not compute readiness itself.

## Design references

- `project/DESIGN.md` - separation of dependency semantics, readiness, and
  traversal; target catalog and product availability semantics.
- `project/ARCHITECTURE.md` - workflow package responsibilities and import
  boundaries.
- `project/BACKLOG.md` - Phase 5 completion state and next execution-layer work.
- `project/decisions.md` - accepted ProductAvailabilityIndex design decision.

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
- Direct-to-`dev` private pre-alpha workflow explicitly selected by the user.

## Branch context

Implementation mode:

```text
direct-to-dev
```

Suggested branch name, if using a task branch:

```text
task-012-product-instance-availability-lookup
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

- Add `molsemble.workflow.availability`.
- Add immutable `ProductAvailabilityIndex` records.
- Add `build_product_availability_index(...)` for known products and a
  `TargetCatalog`.
- Support exact target-aware lookup for entry-, system-, and conformer-scoped
  available products.
- Support lookup by `ExecutionTarget`.
- Support lookup by target scope and target ID.
- Support optional ProductType filters.
- Support optional producer-stage filters.
- Support boolean availability checks.
- Treat only `ProductStatus.AVAILABLE` products as available.
- Preserve product input order in query results.
- Validate duplicate product IDs.
- Validate available target-scoped product context.
- Validate available product target membership against `TargetCatalog`.
- Ignore unsupported product scopes such as job-scoped raw output bundles in
  target-aware availability lookup.
- Add workflow availability and import-isolation tests.

## Non-scope

- Job readiness/frontier calculation.
- Job expansion.
- `JobRecord` creation.
- RunStore integration.
- Reading products from storage.
- Storage mutation.
- Product or artifact registration.
- Exact product-instance dependency resolution.
- Choosing one input product among multiple matching products.
- Dynamic availability refresh after backend execution.
- Explicit YAML dependency selectors.
- Fan-out selector semantics.
- Scheduler traversal policy implementation.
- Executor implementation.
- Fake backend execution.
- Attempt directories.
- Restart/reuse logic.
- RDKit.
- ORCA.
- CLI.

## Implemented files or modules

Runtime code:

- `src/molsemble/workflow/availability.py`

Tests:

- `tests/workflow/test_availability.py`
- updates to `tests/workflow/test_workflow_import_isolation.py`

Project-control updates after code acceptance:

- `README.md`
- `project/PROJECT.md`
- `project/DESIGN.md`
- `project/ARCHITECTURE.md`
- `project/BACKLOG.md`
- `project/STATUS.md`
- `project/decisions.md`
- `planning/tasks/TASK-012-product-instance-availability-lookup.md`
- `planning/sessions/2026-05-15-task-012-product-instance-availability-lookup.md`

## Architecture constraints

- Product availability is an in-memory workflow query view, not a persisted
  registry record.
- Product availability must use known `ProductRecord` instances supplied by the
  caller; it must not read from `RunStore` or mutate storage.
- Availability lookup must be exact by target scope and target context.
- Only `ProductStatus.AVAILABLE` counts as available for downstream planning.
- Unsupported scopes such as job, attempt, and run must not participate in
  target-aware availability lookup.
- Multiple matching products may be returned; choosing among them belongs to
  future dependency-selection or readiness policy.
- `molsemble.workflow.availability` must not import backend implementations,
  config, storage, YAML, RDKit, ORCA-specific modules, or CLI code.

## Dependency changes

No dependency changes.

## StageKind or backend-operation changes

No StageKind or backend-operation contract changes.

## Acceptance criteria

- `build_product_availability_index(...)` builds an immutable availability index
  from known Product records and a `TargetCatalog`.
- The index returns available products that exactly match entry, system, and
  conformer targets.
- Lookup by target scope and target ID is supported.
- ProductType and producer-stage filters are implemented and tested.
- Non-available statuses do not count as available.
- Unsupported product scopes do not participate in target-aware lookup.
- Duplicate product IDs are rejected.
- Missing or inconsistent available-product target context is rejected.
- Unknown target/filter values fail explicitly.
- Import isolation is tested.
- Existing package validation still passes.

## Suggested final commit

```text
feat(workflow): add product availability lookup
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
- `planning/tasks/TASK-012-product-instance-availability-lookup.md`
- `planning/sessions/2026-05-15-task-012-product-instance-availability-lookup.md`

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
PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest tests/workflow -q
PYTHONPATH=src python -m compileall -q src tests
```

The assistant container did not have Ruff installed. `python -m pip check`
reported an unrelated global MoviePy/Pillow conflict in the assistant container.

## Risks and caveats

- Product availability is a snapshot of known products. It does not define how a
  running executor refreshes products after a backend creates new outputs.
- Availability lookup is exact by target scope. Ancestor/descendant aggregation,
  such as a system-level consumer aggregating conformer products, remains future
  fan-out or selector semantics.
- The layer returns multiple matching products when they exist. It deliberately
  does not choose a canonical input product.
- Job-scoped raw output bundles may exist as products, but they are not part of
  target-aware entry/system/conformer availability lookup.

## Change-control notes

This task followed the two-stage development loop: code-only patch first, then
project-control documentation and logging after user acceptance.

## Context promotion and archive notes

Promoted to active project-control files:

- Product availability is a pure in-memory query layer over known products and a
  target catalog.
- Only `available` entry/system/conformer products participate in target-aware
  availability lookup.
- Product availability is not readiness, dependency selection, storage I/O,
  product registration, or execution.

Completed or superseded task files are historical context. They should not be
treated as current instructions unless reactivated by a later task or explicit
user command.

## Completion notes

Implemented product-instance availability lookup for TASK-012.

Runtime code:

- `src/molsemble/workflow/availability.py`

Tests:

- `tests/workflow/test_availability.py`
- `tests/workflow/test_workflow_import_isolation.py`

Project-control files updated:

- `README.md`
- `project/PROJECT.md`
- `project/DESIGN.md`
- `project/ARCHITECTURE.md`
- `project/BACKLOG.md`
- `project/STATUS.md`
- `project/decisions.md`
- `planning/tasks/TASK-012-product-instance-availability-lookup.md`
- `planning/sessions/2026-05-15-task-012-product-instance-availability-lookup.md`

Validation:

```bash
PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q
# 153 passed

PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest tests/workflow -q
# 63 passed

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

- No readiness/frontier model yet.
- No job expansion or executor yet.
- No storage-backed product loading or product registration yet.
- No exact dependency selector semantics yet.

Follow-up work:

- TASK-013 should add a job readiness/frontier model over workflow dependencies,
  targets, and available products without implementing job expansion or
  execution.

Suggested final squash commit:

```text
feat(workflow): add product availability lookup
```
