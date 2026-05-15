# Session: 2026-05-15 TASK-012 Product-instance availability lookup

## Task or goal

`planning/tasks/TASK-012-product-instance-availability-lookup.md`

## Branch context

- Implementation mode: direct-to-dev
- Branch: dev
- Base branch: dev
- Target branch: dev
- Integration policy: direct user-made atomic commit/amend on `dev` for private
  solo pre-alpha development

## Starting context

TASK-001 through TASK-011 were accepted. The repository had package skeleton,
backend-neutral core records, structural config loading, filesystem RunStore
foundation, declarative backend operation contracts, fake backend declarations,
backend operation target scopes, backend operation output specs, in-memory
workflow planning, stage-level dependency resolution policies, a docs-only
execution traversal architecture refinement, and a traversal-neutral target
catalog over known entries, systems, and conformers.

The next planned Phase 5 task was product-instance availability lookup. This was
needed before job readiness/frontier modeling, job expansion, or executor
traversal.

## Required pre-read completed

Reviewed active context:

- `AGENTS.md`
- `project/PROJECT.md`
- `project/DESIGN.md`
- `project/ARCHITECTURE.md`
- `project/BACKLOG.md`
- `project/STATUS.md`
- `project/decisions.md`
- current workflow/core code and tests

## Historical context read

Historical task/session files were inspected only as needed to match task and
session note style and to preserve the accepted two-stage code/docs workflow.

## Actions taken

Implemented the code phase first:

- added `molsemble.workflow.availability`;
- added immutable `ProductAvailabilityIndex` records;
- added `build_product_availability_index(...)`;
- added exact target-aware lookup for entry-, system-, and conformer-scoped
  products;
- added lookup by `ExecutionTarget` and by target scope/ID;
- added ProductType and producer-stage filters;
- added boolean availability checks;
- added validation for duplicate product IDs, missing target context, unknown
  targets, and target-context mismatches;
- explicitly excluded unsupported scopes such as job-scoped raw output bundles
  from target-aware availability lookup;
- added tests for lookup behavior, filters, validation, immutability, and import
  isolation.

After user acceptance, updated project-control docs and logs.

## Decisions made

Recorded in `project/decisions.md`:

- Use `ProductAvailabilityIndex` for target-aware product lookup.

## Files changed

Runtime code:

- `src/molsemble/workflow/availability.py`

Tests:

- `tests/workflow/test_availability.py`
- `tests/workflow/test_workflow_import_isolation.py`

Documentation/control files:

- `README.md`
- `project/PROJECT.md`
- `project/DESIGN.md`
- `project/ARCHITECTURE.md`
- `project/BACKLOG.md`
- `project/STATUS.md`
- `project/decisions.md`
- `planning/tasks/TASK-012-product-instance-availability-lookup.md`
- `planning/sessions/2026-05-15-task-012-product-instance-availability-lookup.md`

## Tests run

Code-phase validation:

```bash
PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q
# 153 passed

PYTHONPATH=src python -m compileall -q src tests
# passed
```

Docs/logging validation repeated after project-control updates:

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

`python -m pip check` reported an unrelated global MoviePy/Pillow conflict in
the assistant container.

## Problems found

No runtime architecture problem was found. The main implementation boundary was
ensuring product availability remained a pure query layer rather than becoming a
readiness calculator, dependency selector, storage reader, product registrar,
job expander, or executor.

## Backlog updates

Updated Phase 5 to mark product-instance availability lookup as complete. The
remaining preferred sequence now starts with job readiness/frontier modeling:

1. job readiness/frontier model;
2. initial job expansion;
3. storage-backed job registration and deterministic naming;
4. attempt context/directories;
5. executable fake backend;
6. product/artifact registration from fake attempts;
7. executor loop with `stage_barrier` traversal;
8. restart/reuse/invalidation;
9. fake failure/partial-success tests;
10. `system_major` traversal as late-alpha stretch or early post-alpha work.

## Status updates

Updated `project/STATUS.md` to mark TASK-012 complete and set the next
implementation task as job readiness/frontier modeling over workflow
dependencies, targets, and product availability.

## Context promoted to active docs

- Product availability is a pure in-memory query layer over known products and a
  target catalog.
- `ProductAvailabilityIndex` supports exact entry/system/conformer target lookup.
- Only `ProductStatus.AVAILABLE` products count as available.
- Product availability can be filtered by ProductType and producer stage ID.
- Unsupported scopes such as job-scoped raw output bundles do not participate in
  target-aware availability lookup.
- Product availability does not select exact dependencies, calculate readiness,
  read/write storage, create jobs, register products, or execute backends.

## Process lessons for future tasks

Do not merge availability and readiness. Availability answers what products are
known and usable for a target; readiness should combine availability with a stage
or dependency requirement and produce runnable or blocked stage-target pairs.

## Suggested final commit

```text
feat(workflow): add product availability lookup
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

Historical after TASK-012 is committed/amended on `dev`.

## Next recommended session

Implement TASK-013: job readiness/frontier model over workflow dependencies,
targets, and product availability. Do not implement job expansion, storage-backed
job registration, executor traversal, fake execution, product/artifact
registration, or restart/reuse logic in that task unless the task is explicitly
re-scoped.
