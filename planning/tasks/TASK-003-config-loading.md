# TASK-003: Config loading

## Status

Completed; accepted for direct-to-`dev` commit/amend.

## Goal

Add the first user-input layer for molsemble by loading workflow YAML and
systems CSV/TSV inputs into validated config objects and backend-neutral core
records.

## Background

TASK-001 established the package skeleton. TASK-002 added backend-neutral core
records, product/status vocabulary, and fingerprint helpers. TASK-003 adds the
next foundation layer: structural config loading. It should let molsemble read
human-authored workflow and systems inputs without implementing chemistry
parsing, workflow execution, storage, backend contracts, or CLI behavior.

## Design references

Relevant active context:

- `project/PROJECT.md` - first alpha boundary and dependency stance;
- `project/DESIGN.md` - workflow configuration semantics and alpha input scope;
- `project/ARCHITECTURE.md` - config layer responsibilities and import
  boundaries;
- `project/decisions.md` - Pydantic, PyYAML/CSV, local config-ID, and
  chemistry-blind config decisions.

## Preconditions

- TASK-001 package skeleton is accepted.
- TASK-002 core records/vocabulary/fingerprint layer is accepted.
- Pydantic v2 is available as a runtime dependency.
- The active development mode is explicit chat-led direct-to-`dev`.

## Branch context

Implementation mode:

```text
direct-to-dev
```

Suggested branch name, if using a task branch:

```text
task-003-config-loading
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
Direct user-made atomic commit/amend on dev for the accepted task change.
```

## Scope

This task includes:

- adding `molsemble.config`;
- adding a config-layer `ConfigError`;
- adding immutable Pydantic config models for workflow and systems inputs;
- loading workflow YAML with PyYAML;
- loading systems CSV/TSV inputs with standard-library `csv`;
- validating required alpha systems-table columns;
- validating duplicate system IDs and duplicate stage IDs;
- allowing repeated `entry_id` values for multiple systems under one entry;
- requiring explicit `entry_id` and `system_id` in alpha systems tables;
- defaulting omitted `workflow_id` to `workflow_001`;
- generating omitted `stage_id` values deterministically from stage order;
- validating `consumes` and `produces` against `ProductType`;
- preserving extra systems-table columns under system metadata;
- converting workflow configs to `WorkflowRecord` and `StageRecord` objects;
- converting systems tables to `EntryRecord` and `SystemRecord` objects;
- adding config-layer tests;
- adding PyYAML as a runtime dependency.

## Non-scope

This task explicitly does not include:

- pandas;
- RDKit dependency or RDKit imports;
- chemical SMILES parsing or canonicalization;
- automatic `entry_id` or `system_id` generation;
- SDF, XYZ, OpenXYZ, or directory input modes;
- workflow planner or executor;
- StageKind registry;
- backend capability validation;
- backend operation contract;
- RunStore or filesystem run directories;
- JSONL registries;
- CLI;
- exports or reports.

## Expected files or modules

Created or changed by the implementation:

- `pyproject.toml`;
- `src/molsemble/config/__init__.py`;
- `src/molsemble/config/errors.py`;
- `src/molsemble/config/models.py`;
- `src/molsemble/config/loaders.py`;
- `tests/config/test_config_import_isolation.py`;
- `tests/config/test_systems_table.py`;
- `tests/config/test_workflow_config.py`.

Documentation/control files updated during task closure:

- `README.md`;
- `project/PROJECT.md`;
- `project/DESIGN.md`;
- `project/ARCHITECTURE.md`;
- `project/BACKLOG.md`;
- `project/STATUS.md`;
- `project/decisions.md`;
- this task file;
- `planning/sessions/2026-05-13-task-003-config-loading.md`.

## Architecture constraints

- Importing `molsemble` must not import Pydantic, PyYAML, RDKit, or backend
  modules.
- Importing `molsemble.core` may import Pydantic, but must not import PyYAML,
  RDKit, or backend modules.
- Importing `molsemble.config` may import Pydantic and PyYAML, but must not
  import RDKit or backend modules.
- Config loading validates user-authored input shape and simple data semantics.
- Chemical parseability belongs to the RDKit backend or an explicit RDKit
  preflight operation.
- Backend capability validation belongs to the workflow/backend layers.
- Workflow IDs and stage IDs are local provenance anchors, not global run
  identities.

## Dependency changes

Allowed and implemented:

- `PyYAML>=6,<7` as a runtime dependency for workflow YAML loading.

Not added:

- pandas;
- RDKit.

The PyYAML/CSV/pandas decision is recorded in `project/decisions.md`.

## StageKind or backend-operation changes

None. `kind`, `backend`, and `operation` remain strings at the config layer.
StageKind validation and backend operation capability validation belong to later
workflow/backend tasks.

## Acceptance criteria

TASK-003 is complete when:

- `import molsemble`, `import molsemble.core`, and `import molsemble.config`
  succeed;
- top-level import remains lightweight;
- config import does not import RDKit or backend modules;
- valid workflow YAML loads into `WorkflowConfig`;
- `WorkflowConfig` converts to `WorkflowRecord` and `StageRecord` objects;
- omitted workflow ID and stage IDs are normalized deterministically;
- invalid YAML roots, empty stage lists, duplicate stage IDs, unknown fields,
  and unknown product types are rejected;
- valid CSV and TSV systems tables load into `SystemsTable`;
- `SystemsTable` contains ordered `EntryRecord` and `SystemRecord` tuples;
- missing required columns, duplicate system IDs, invalid integer fields,
  invalid multiplicity, missing SMILES, duplicate headers, and conflicting
  labels are rejected;
- repeated entry IDs are allowed when they refer to the same entry;
- extra systems-table columns are preserved under system metadata;
- no pandas, RDKit, workflow execution, storage, backend contract, CLI, or
  export functionality is added;
- tests, Ruff, and `pip check` pass.

## Suggested final commit

```text
feat(config): load workflow and systems inputs
```

## Tests required

Unit tests:

- workflow YAML loading and validation;
- systems CSV/TSV loading and validation;
- config-to-core-record conversion;
- config import isolation.

No integration, fake-backend, or external-backend tests are required for this
task.

## Documentation required

- Update README to mention implemented config loading and current non-execution
  status.
- Update architecture docs to mark the initial config layer and PyYAML as
  accepted.
- Update design docs with local ID and config-validation semantics.
- Update project status and backlog.
- Record lightweight decisions in `project/decisions.md`.
- Add task and session notes.

## Validation commands

```bash
python -m pip install -e '.[dev]'
python -c "import molsemble; import molsemble.core; import molsemble.config"
python -m pytest -q
python -m ruff check src tests
python -m pip check
```

## Risks and caveats

- `workflow_id` and `stage_id` are local anchors only. Future run storage must
  introduce run identity and should not treat `workflow_id` as globally unique.
- Automatic `entry_id` and `system_id` generation is deliberately deferred.
- The config layer does not know whether a backend operation can actually
  produce or consume a requested product.
- SMILES values are stored as representations but not chemically parsed.
- `SystemsTable.source_path` refers to the table file itself for diagnostics and
  provenance, not to molecule files referenced by table rows.
- Delimiter inference treats `.tsv` and `.tab` as tab-separated; other suffixes
  default to comma unless a delimiter override is provided.

## Change-control notes

This task was allowed to add PyYAML, add the `molsemble.config` package, and
update design/architecture/status/decision docs for config loading. It was not
allowed to add RDKit, pandas, workflow execution, backend contracts, storage,
CLI, or exports.

## Context promotion and archive notes

Promoted current knowledge:

- PyYAML is the accepted runtime dependency for workflow YAML loading.
- Standard-library `csv` is sufficient for the current systems-table loader;
  pandas remains deferred.
- Config loading is structural and chemistry-blind.
- Workflow/stage IDs are local provenance anchors and may be generated when
  omitted; entry/system IDs remain required explicitly in alpha systems tables.

Completed task/session files are historical context after TASK-003 is committed.

## Completion notes

Summary of changes:

- Added `molsemble.config` with workflow YAML and systems CSV/TSV loading.
- Added `ConfigError`, `WorkflowConfig`, `StageConfig`, and `SystemsTable`.
- Added PyYAML dependency.
- Added conversion from config objects to TASK-002 core records.
- Added config tests for valid inputs, invalid inputs, conversion behavior, and
  import isolation.
- Added documentation/control updates after code review.

Files changed:

- `pyproject.toml`;
- `src/molsemble/config/__init__.py`;
- `src/molsemble/config/errors.py`;
- `src/molsemble/config/models.py`;
- `src/molsemble/config/loaders.py`;
- `tests/config/test_config_import_isolation.py`;
- `tests/config/test_systems_table.py`;
- `tests/config/test_workflow_config.py`;
- `README.md`;
- `project/PROJECT.md`;
- `project/DESIGN.md`;
- `project/ARCHITECTURE.md`;
- `project/BACKLOG.md`;
- `project/STATUS.md`;
- `project/decisions.md`;
- `planning/tasks/TASK-003-config-loading.md`;
- `planning/sessions/2026-05-13-task-003-config-loading.md`.

Validation run:

```bash
python -m pip install -e '.[dev]'
python -c "import molsemble; import molsemble.core; import molsemble.config"
python -m pytest -q
python -m ruff check src tests
python -m pip check
```

Results:

- install passed;
- import smoke test passed;
- pytest passed with `44 passed`;
- Ruff passed;
- `pip check` reported no broken requirements.

Deviations from scope:

- None.

Review findings:

- Code questions clarified that `SystemsTable.source_path` is the source table
  path, not a future molecule-file reference.
- Explicit entry/system IDs were kept to avoid premature and unstable automatic
  ID policy.
- Extension handling was accepted: `.tsv` and `.tab` imply tab; otherwise comma
  is the default unless overridden.

Project-control files updated:

- README, project docs, backlog, status, decisions, task note, and session note.

Current knowledge promoted to active docs:

- Config ID semantics, chemistry-blind config boundary, PyYAML/CSV dependency
  stance, and pandas deferral.

Reusable task-formulation lessons promoted to templates/docs:

- None. Existing task/session templates were sufficient.

Artifact/archive hygiene notes:

- User-facing patch/archive should exclude generated caches and local artifacts.

Known limitations:

- No workflow execution, storage, RDKit parsing, backend validation, CLI, or
  exports are implemented.

Follow-up work:

- TASK-004 should likely start Phase 3 RunStore/registry foundations, unless a
  different foundation task is selected.

Suggested final squash/direct commit:

```text
feat(config): load workflow and systems inputs
```
