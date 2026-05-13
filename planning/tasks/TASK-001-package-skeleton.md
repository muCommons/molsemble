# TASK-001: Package skeleton

## Status

Completed; pending explicit merge to dev

## Goal

Create the minimal Python package skeleton and verify that the already accepted project-control layer remains consistent.

## Background

The molsemble project-control layer and governance policy have been reviewed before this implementation task. This task should now add only the repository/package skeleton needed to start controlled implementation: package metadata, README, source package placeholder, tests, examples placeholder, and tooling configuration.

This task does not implement workflow logic, chemistry logic, backend contracts, records, config loading, storage, or a real CLI.

## Design references

Read the active project context before implementation:

- `AGENTS.md`
- `project/PROJECT.md`
- `project/DESIGN.md`
- `project/ARCHITECTURE.md`
- `project/STATUS.md`
- `project/BACKLOG.md`
- `project/decisions.md`
- this task file
- the active session file for TASK-001, if present

## Preconditions

- The project-control governance patch has been applied.
- Branch policy is accepted: task branches normally start from `dev` and merge back to `dev`.
- AI Git-operation authorization rules are accepted.
- Active versus historical context lifecycle policy is accepted.
- LGPL-3.0-or-later license choice is accepted.
- Python 3.11+ target is accepted.
- Ruff is accepted as the initial style tool.
- RDKit is accepted as a standard alpha dependency by the first alpha release, but it should not be added or imported in this skeleton task.
- No code implementation task has started yet.

## Branch context

Suggested branch name:

```text
task-001-package-skeleton
```

Base branch:

```text
dev
```

Target branch:

```text
dev
```

Merge policy:

```text
Squash merge to dev only after explicit user command.
```

## Scope

Create or update only the minimal setup surface:

- `README.md`
- `.gitignore`
- `pyproject.toml`
- `src/molsemble/__init__.py`
- `tests/test_import.py`
- `examples/README.md`
- `project/STATUS.md`
- this task file completion notes
- the active TASK-001 session note, if present

Configure:

- package metadata with LGPL-3.0-or-later license expression;
- Python requirement `>=3.11`;
- editable development installation path;
- pytest;
- Ruff.

Verify, but do not broadly rewrite, the existing project-control files:

- `AGENTS.md`
- `LICENSE.md`
- `COPYING`
- `COPYING.LESSER`
- `project/PROJECT.md`
- `project/DESIGN.md`
- `project/ARCHITECTURE.md`
- `project/BACKLOG.md`
- `project/decisions.md`
- `planning/tasks/TASK-template.md`
- `planning/tasks/README.md`
- `planning/sessions/SESSION-template.md`
- `planning/sessions/README.md`
- `docs/adr/ADR-000-template.md`
- `docs/adr/README.md`

## Non-scope

Do not implement:

- workflow engine;
- core records;
- config loader;
- RunStore;
- backend contracts;
- RDKit backend;
- ORCA backend;
- fake backend;
- real CLI behavior.

Do not create target architecture modules before they are needed. In particular, do not create empty `core/`, `workflow/`, `storage/`, `backends/`, `config/`, `execution/`, or `export/` packages in this task.

Do not add ORCA helpers, xTB helpers, Multiwfn helpers, pandas, RDKit, or other chemistry/backend-specific implementation dependencies in this task.

Do not rewrite governance/project-control documents unless a concrete inconsistency is found. If such an inconsistency is found, record the reason in this task's completion notes and update only the smallest necessary project-control surface.

## Expected files or modules

Expected new implementation/setup files:

```text
.gitignore
README.md
pyproject.toml
src/molsemble/__init__.py
tests/test_import.py
examples/README.md
```

Expected project-control updates:

```text
project/STATUS.md
planning/tasks/TASK-001-package-skeleton.md
planning/sessions/2026-05-13-task-001-package-skeleton.md  # if present
```

## Architecture constraints

- Use a `src/` layout.
- Target Python 3.11+.
- Use Ruff as the initial lint/style tool.
- Importing `molsemble` must not import RDKit or any ORCA-specific module.
- Do not create target architecture modules before they are needed.
- Do not introduce implementation logic inside project-control files.
- Keep top-level package imports minimal and side-effect-free.

## Dependency changes

Allowed in this task:

- build backend dependency required by `pyproject.toml`;
- development/test tooling dependencies for pytest and Ruff, preferably as a development extra.

Do not add runtime chemistry dependencies in this task. RDKit should be added later, when the RDKit backend or input path is actually implemented.

Do not add pandas in this task.

## StageKind or backend-operation changes

None allowed.

Do not add StageKinds, backend operations, backend registries, fake backend operations, RDKit operations, or ORCA operations in this task.

## Acceptance criteria

- Package uses `src/` layout.
- `molsemble` can be imported after editable installation.
- Importing `molsemble` does not import RDKit or any ORCA-specific module.
- pytest runs successfully.
- Ruff runs successfully on `src` and `tests`.
- README exists and accurately states alpha/pre-alpha status and limitations.
- `.gitignore` covers common Python, build, test, cache, virtualenv, VSCode, Spyder, and local artifact patterns.
- Project-control files exist and remain consistent with accepted branch, merge, Git-operation authorization, update, and context-lifecycle policies.
- `project/STATUS.md` reflects the repository state after the skeleton is created.
- No chemistry workflow functionality is implemented.

## Suggested final commit

```text
chore: add package skeleton
```

## Tests required

- Minimal import test.
- Test or assertion that top-level import does not import RDKit.

## Documentation required

- `README.md` with concise project identity, current status, installation-mode notes, validation commands, and explicit limitations.
- Update `project/STATUS.md` after implementation.
- Fill this task's completion notes.
- Update the active TASK-001 session note if present.

## Validation commands

```bash
python -m pip install -e '.[dev]'
python -c "import molsemble"
python -m pytest
python -m ruff check src tests
```

Validation commands should run through the same Python environment used for
installation. If the local shell does not support single quotes around extras,
use the platform-appropriate equivalent, for example
`python -m pip install -e .[dev]`.

## Risks and caveats

Avoid overbuilding. This task is only setup. Do not begin Phase 1 core model implementation inside this task.

Avoid accidentally making RDKit or any QChem backend a package-import requirement. RDKit is an accepted standard alpha dependency by the first alpha release, but this skeleton task should not add or import it.

Avoid creating empty architecture packages as placeholders. The architecture document is a target, not a command to create every module now.

## Change-control notes

This task may update `project/STATUS.md`, this task file, and the active session file. It may make a minimal correction to project-control governance docs only if a concrete inconsistency is found during verification.

This task should not change the accepted scientific design or software architecture without adding a decision record or ADR.

## Context promotion and archive notes

Important current setup knowledge discovered during this task must be promoted into active project-control files. Completed task/session notes are historical context and should not be treated as current instructions unless reactivated by a later task or explicit user command.

## Completion notes

Summary:
Created the minimal package skeleton for molsemble using a `src/` layout,
Hatchling build metadata, Python 3.11+ metadata, pytest configuration, Ruff
configuration, a side-effect-free top-level import, import hygiene tests, a
concise README, and an examples placeholder.

Post-review cleanup:

- normalized validation commands to `python -m pytest` and
  `python -m ruff check src tests`;
- strengthened import-isolation tests with clean Python subprocess checks;
- removed patch-history-dependent old task filename notes from task/session
  notes;
- identified reusable task-formulation lessons for the follow-up process-policy
  patch.

Files changed:

- `.gitignore`
- `README.md`
- `pyproject.toml`
- `src/molsemble/__init__.py`
- `tests/test_import.py`
- `examples/README.md`
- `project/STATUS.md`
- `planning/tasks/TASK-001-package-skeleton.md`
- `planning/sessions/2026-05-13-task-001-package-skeleton.md`

Validation commands and results:

```bash
python -m pip install -e '.[dev]'
```

Passed after rerunning with approved network access. The first sandboxed attempt
failed because pip could not resolve/download Hatchling.

```bash
python -c "import molsemble"
python -m pytest
python -m ruff check src tests
git diff --check
```

Passed. Pytest collected 3 tests and all passed. Ruff reported all checks
passed. `git diff --check` reported no whitespace errors.

Deviations from scope:
None. No runtime chemistry dependencies, workflow modules, core records, config
loader, storage layer, backend contracts, fake backend, RDKit backend, ORCA
backend, or real CLI behavior were added. No empty target architecture packages
were created.

Current knowledge promoted to active docs:
`project/STATUS.md` records that TASK-001 is complete, validation passed, and
the branch is pending explicit merge authorization. Reusable lessons about
future task formulation were identified for the separate process-policy patch.

Known limitations:
The package is still a skeleton only. There is no workflow execution, no config
loading, no storage layer, no chemistry backend, no restart/resume behavior, and
no export behavior.

Suggested final squash commit:

```text
chore: add package skeleton
```
