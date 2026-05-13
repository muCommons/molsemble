# TASK-002: Core records and shared vocabulary

## Status

Completed; reviewed and accepted for direct commit/amend on `dev`.

## Goal

Add the first backend-neutral core package layer: record models, status/product
vocabulary, ID helpers, and deterministic fingerprint helpers.

## Background

TASK-001 created the minimal package skeleton. Phase 1 now introduces the stable
semantic substrate used later by config loading, workflow planning, storage,
backend operations, registries, restart/reuse checks, and exports.

The task intentionally implements record/vocabulary infrastructure only. It does
not implement workflow execution, storage registries, backend operations, RDKit,
ORCA, YAML config loading, or CLI behavior.

## Design references

Relevant active context:

- `project/DESIGN.md`, especially sections 2, 7, 9, 10, 12, 13, and 14.
- `project/ARCHITECTURE.md`, especially sections 3 and 4.
- `project/BACKLOG.md`, Phase 1.
- `project/decisions.md`, dependency and branch-governance decisions.

## Preconditions

- TASK-001 package skeleton exists and validates.
- TASK-001/process-logging policy updates have been applied to `dev`.
- Work starts from `dev` on a task branch.

## Branch context

Implementation mode:

```text
Chat-led direct-to-dev finalization, with task branch still acceptable if the
user chooses to use one.
```

Suggested branch name, if using a task branch:

```text
task-002-core-records-vocabulary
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
User-made direct commit/amend on dev in the current private workflow, or squash
merge to dev only after explicit user command if a task branch is used.
```

## Scope

This task includes:

- adding `molsemble.core`;
- adding backend-neutral record models;
- adding layered status enums and failure categories;
- adding product, artifact, and product-scope vocabulary;
- adding ID helper functions;
- adding deterministic JSON/fingerprint helpers;
- adding tests for record validation, JSON round-trips, frozen records,
  import isolation, enum values, and fingerprint stability;
- adding Pydantic v2 as a runtime dependency;
- updating active docs and decision logs for the implemented core layer.

## Non-scope

This task must not implement:

- YAML config loading;
- CSV systems table loading;
- workflow planning or execution;
- StageKind registry/validation;
- RunStore, manifests, registries, or filesystem layout code;
- backend operation contracts;
- fake backend;
- RDKit backend;
- ORCA backend;
- CLI behavior;
- pandas, PyYAML, RDKit, Click, Typer, or external-QChem dependencies.

## Expected files or modules

Created or changed:

- `pyproject.toml`
- `README.md`
- `src/molsemble/core/__init__.py`
- `src/molsemble/core/ids.py`
- `src/molsemble/core/statuses.py`
- `src/molsemble/core/products.py`
- `src/molsemble/core/models.py`
- `src/molsemble/core/validation_records.py`
- `src/molsemble/core/fingerprints.py`
- `tests/core/test_records.py`
- `tests/core/test_statuses_products.py`
- `tests/core/test_fingerprints.py`
- `tests/core/test_import_isolation.py`
- `project/ARCHITECTURE.md`
- `project/STATUS.md`
- `project/decisions.md`
- `planning/tasks/TASK-002-core-records-vocabulary.md`
- `planning/sessions/2026-05-13-task-002-core-records-vocabulary.md`

## Architecture constraints

- Core records must remain backend-neutral.
- Core records must not contain RDKit objects or import backend modules.
- Importing `molsemble` must not import Pydantic, RDKit, or backend modules.
- Importing `molsemble.core` may import Pydantic, but must not import RDKit or
  backend modules.
- StageKind validation belongs to the future workflow layer; `StageRecord.kind`
  remains a string for now.
- Product records are semantic records, not mere file paths.
- Artifact records represent physical stored artifacts.
- Layered statuses must not collapse into one flat success/failure flag.

## Dependency changes

Allowed dependency change:

- runtime dependency: `pydantic>=2,<3`;
- reason: strict validation, frozen record models, JSON serialization, and
  round-trip support for manifest/registry-style records;
- required `pyproject.toml` change: add Pydantic to `[project].dependencies`;
- required decision-log update: record Pydantic v2 as accepted for core record
  validation/serialization.

No other dependency changes are allowed in this task.

## StageKind or backend-operation changes

None. This task does not add StageKinds or backend operations.

## Acceptance criteria

- `import molsemble` succeeds.
- `import molsemble.core` succeeds.
- `import molsemble` does not import Pydantic, RDKit, or backend modules.
- `import molsemble.core` does not import RDKit or backend modules.
- Core records serialize to JSON-compatible dictionaries.
- Core records round-trip through Pydantic validation.
- Core records reject unknown fields.
- Core records reject empty identifier fields.
- `SystemRecord` rejects non-positive multiplicity.
- Core records are frozen at the model attribute level.
- Fingerprints are stable under dictionary key-order changes.
- Fingerprints change when meaningful values change.
- Tests and Ruff pass.

## Suggested final commit

```text
feat(core): add record models
```

## Tests required

Unit tests:

- record validation and round-trip tests;
- status/product vocabulary tests;
- ID helper tests;
- fingerprint helper tests;
- clean subprocess import-isolation tests.

No integration, fake-backend, parser-fixture, or external-backend tests are
required for this task.

## Documentation required

- Update README status/development notes to mention implemented core records.
- Update `project/ARCHITECTURE.md` to mark Pydantic v2 as accepted for core
  records.
- Update `project/STATUS.md` to mark TASK-002 completed and accepted for the
  current integration workflow.
- Update `project/decisions.md` with the Pydantic v2 decision.
- Add/update this task file and the associated session note.

## Validation commands

```bash
python -m pip install -e '.[dev]'
python -c "import molsemble; import molsemble.core"
python -m pytest
python -m ruff check src tests
python -m pip check
```

## Risks and caveats

- Pydantic is now a runtime dependency; this is deliberate but should remain
  limited to validation/serialization of records and configs.
- Frozen Pydantic models prevent attribute reassignment, but nested dictionaries
  are not treated as a deep immutable persistent data structure.
- The initial record schema is intentionally minimal and may evolve before the
  first alpha storage format is finalized.
- Product vocabulary includes a few planned post-alpha terms already named in
  the design docs; this is vocabulary only, not implementation of those
  features.

## Change-control notes

This task may update `project/ARCHITECTURE.md`, `project/STATUS.md`, and
`project/decisions.md`. It may not broaden scientific scope or implement later
architecture phases.

## Context promotion and archive notes

The Pydantic v2 dependency decision is promoted to `project/decisions.md` and
`project/ARCHITECTURE.md`. TASK-002 remains active historical context until the
completed direct-to-`dev` commit is finalized, then it is eligible for archive.

## Completion notes

Summary of changes:

- added `molsemble.core` with backend-neutral record models;
- added shared status, product, artifact, and scope vocabularies;
- added deterministic ID and fingerprint helpers;
- added Pydantic v2 as a runtime dependency;
- added core tests covering records, enums, fingerprints, and import isolation;
- updated README, architecture, status, decisions, task, and session notes.

Files changed:

- `pyproject.toml`
- `README.md`
- `src/molsemble/core/__init__.py`
- `src/molsemble/core/ids.py`
- `src/molsemble/core/statuses.py`
- `src/molsemble/core/products.py`
- `src/molsemble/core/models.py`
- `src/molsemble/core/validation_records.py`
- `src/molsemble/core/fingerprints.py`
- `tests/core/test_records.py`
- `tests/core/test_statuses_products.py`
- `tests/core/test_fingerprints.py`
- `tests/core/test_import_isolation.py`
- `project/ARCHITECTURE.md`
- `project/STATUS.md`
- `project/decisions.md`
- `planning/tasks/TASK-002-core-records-vocabulary.md`
- `planning/sessions/2026-05-13-task-002-core-records-vocabulary.md`

Validation results:

```text
python -m pip install -e '.[dev]' -> passed in a clean virtual environment
python -c "import molsemble; import molsemble.core" -> passed
python -m pytest -> 20 passed
python -m pytest -q -> 20 passed during final review
python -m ruff check src tests -> passed
python -m pip check -> passed in a clean virtual environment
```

Final-review environment note:

```text
python -m pip check -> failed in the shared container environment because of an
unrelated global moviepy/pillow dependency conflict; the same check passed in
the clean TASK-002 virtual environment.
```

Deviations from scope:

- None.

Review findings:

- Pydantic recursive JSON type aliases were avoided because they caused schema
  recursion problems in the validation environment. JSON compatibility is
  enforced by validators instead.
- Final review found no scope violation and no need for code changes beyond the
  completed TASK-002 implementation.

Project-control files updated:

- `project/ARCHITECTURE.md`
- `project/STATUS.md`
- `project/decisions.md`
- this task file;
- associated session note.

Current knowledge promoted to active docs:

- Pydantic v2 is accepted for core records and serialization.
- `molsemble.core` exists and must remain backend-neutral.

Reusable task-formulation lessons promoted to templates/docs:

- Direct-to-`dev` mode is acceptable during private solo pre-alpha development
  when explicitly chosen by the user, provided task-level atomicity and
  project-control bookkeeping are preserved.
- User-facing archives and patch bundles should exclude generated caches and
  local artifacts.

Known limitations:

- No workflow/config/storage/backend behavior exists yet.
- No StageKind registry exists yet.
- Record schemas may still evolve before the first stable alpha storage schema.

Follow-up work:

- TASK-003 should start Phase 2 config loading or another explicitly selected
  next phase.

Suggested final task-level commit:

```text
feat(core): add record models
```
