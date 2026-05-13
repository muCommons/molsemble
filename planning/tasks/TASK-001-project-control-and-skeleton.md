# TASK-001: Project-control layer and package skeleton

## Status

Planned

## Goal

Create or verify the initial project-control layer and minimal Python package skeleton.

## Background

The molsemble design has been stabilized enough to begin controlled implementation. This task creates the repository structure and documentation scaffolding but does not implement workflow logic.

## Design references

- `AGENTS.md`
- `project/PROJECT.md`
- `project/DESIGN.md`
- `project/ARCHITECTURE.md`
- `project/STATUS.md`
- `project/BACKLOG.md`
- `project/decisions.md`

## Preconditions

- The revised project-control package has been reviewed.
- Branch policy is accepted: task branches normally start from `dev` and merge back to `dev`.
- AI Git-operation authorization rules are accepted.
- Active versus historical context lifecycle policy is accepted.
- LGPL-3.0-or-later license choice is accepted.
- Python 3.11+ target is accepted.
- Ruff is accepted as the initial style tool.
- RDKit is accepted as a standard alpha dependency, but not as a top-level import.
- No code implementation task has started yet.

## Branch context

Suggested branch name:

```text
task-001-project-skeleton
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

Create or verify:

- `AGENTS.md`
- `README.md`
- `LICENSE.md`
- `COPYING`
- `COPYING.LESSER`
- `pyproject.toml`
- `project/PROJECT.md`
- `project/DESIGN.md`
- `project/ARCHITECTURE.md`
- `project/STATUS.md`
- `project/BACKLOG.md`
- `project/decisions.md`
- `planning/tasks/TASK-template.md`
- `planning/tasks/README.md`
- `planning/sessions/SESSION-template.md`
- `planning/sessions/README.md`
- `docs/adr/ADR-000-template.md`
- `docs/adr/README.md`
- `src/molsemble/__init__.py`
- `tests/`
- `examples/`

Configure:

- pytest;
- Ruff;
- minimal package metadata with `LGPL-3.0-or-later` license expression;
- Python requirement `>=3.11`.

## Non-scope

Do not implement:

- workflow engine;
- core records;
- config loader;
- RunStore;
- RDKit backend;
- ORCA backend;
- fake backend;
- real CLI behavior beyond a minimal placeholder if needed.

Do not add ORCA helpers, xTB helpers, Multiwfn helpers, pandas, or other backend-specific implementation dependencies in this task.

RDKit may appear as a declared standard alpha dependency in package metadata if the package skeleton includes runtime dependencies, but this task must not implement RDKit backend code or import RDKit from top-level package code.

## Expected files or modules

Expected initial package files:

```text
src/molsemble/__init__.py
tests/test_import.py
pyproject.toml
README.md
LICENSE.md
COPYING
COPYING.LESSER
```

Project-control files are listed in Scope.

Governance checks for this task include:

- branch and merge policy;
- AI Git-operation authorization;
- project-control update policy;
- active versus historical context lifecycle;
- session/task/decision/ADR archive guidance.

## Architecture constraints

- Use a `src/` layout.
- Target Python 3.11+.
- Use Ruff as the initial style tool.
- Importing `molsemble` must not import RDKit or any ORCA-specific module.
- Do not create target architecture modules before they are needed.
- Do not introduce implementation logic inside project-control files.

## Acceptance criteria

- Package uses `src/` layout.
- `molsemble` can be imported.
- Importing `molsemble` does not import RDKit or any ORCA-specific module.
- pytest runs.
- Ruff runs.
- Project-control files exist.
- Branch, merge, Git-operation authorization, update, and context-lifecycle policies are consistent across project-control files.
- `project/STATUS.md` reflects the repository state.
- No chemistry workflow functionality is implemented.

## Suggested final commit

```text
chore: add project-control layer and package skeleton
```

## Tests required

- Minimal import test.

## Documentation required

- `README.md` with concise project identity, alpha status, installation-mode notes, and explicit limitations.
- Project-control docs generated or verified.

## Validation commands

```bash
python -c "import molsemble"
pytest
ruff check src tests
```

## Risks and caveats

Avoid overbuilding. This task is only setup. Do not begin Phase 1 core model implementation inside this task.

Avoid accidentally making RDKit or any QChem backend a package-import requirement. RDKit may be a declared dependency while still being lazily imported only by RDKit-specific modules.

## Change-control notes

This task may update project-control governance wording, including branch policy, AI Git-operation authorization, context lifecycle, and archive guidance. It should not change the accepted scientific design or software architecture without adding a decision record or ADR.

## Context promotion and archive notes

Important current governance rules discovered during this task must be promoted into active project-control files. Completed task/session notes are historical context and should not be treated as current instructions unless reactivated by a later task or explicit user command.

## Completion notes

To be filled after implementation. Include:

- summary of changes;
- files changed;
- validation commands run and results;
- any deviations from scope;
- current knowledge promoted to active docs;
- final suggested squash commit.
