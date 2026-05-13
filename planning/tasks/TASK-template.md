# TASK: Short title

## Status

Planned / Active / Blocked / Completed / Superseded

## Goal

Describe the concrete goal of this task.

## Background

Summarize the relevant design/architecture context. Link to project docs, decisions, or ADRs if applicable.

## Design references

List relevant sections from:

- `project/PROJECT.md`
- `project/DESIGN.md`
- `project/ARCHITECTURE.md`
- `project/decisions.md`
- ADRs, if any

## Preconditions

List what must already be true before starting this task.

## Branch context

Implementation mode:

```text
Task branch / direct-to-dev / other explicit user-selected mode
```

Suggested branch name, if using a task branch:

```text
task-XXX-short-slug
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
Squash merge to dev only after explicit user command, or direct user-made atomic
commit/amend on dev when the user explicitly chooses direct-to-dev mode.
```

## Scope

List what this task includes.

## Non-scope

List what this task explicitly must not include.

## Expected files or modules

List files or modules likely to be created or changed.

## Architecture constraints

List constraints from `project/DESIGN.md` and `project/ARCHITECTURE.md` that must be respected.

## Dependency changes

State whether this task may add or change dependencies. If yes, specify:

- dependency name;
- runtime/dev/optional classification;
- reason;
- required `pyproject.toml` changes;
- required decision-log or ADR update.

If the task does not explicitly allow dependency changes, do not add dependencies.

## StageKind or backend-operation changes

State whether this task may add new StageKinds or backend operations. New StageKinds require design review because they may affect workflow validation, planning, and expansion semantics. New backend operations under existing StageKinds must satisfy the backend-operation contract.

## Acceptance criteria

List concrete conditions that must be true for the task to be complete.

## Suggested final commit

Use Conventional Commit format:

```text
type(optional-scope): imperative summary
```

Example:

```text
feat(core): add record models
```

## Tests required

List required tests. State whether tests are unit, integration, parser-fixture, fake-backend, or external-backend tests.

## Documentation required

List documentation updates required by this task.

## Validation commands

List commands that should be run before completing the task. Prefer
`python -m ...` commands where practical so validation runs in the same Python
environment used for installation. For `src/` layout packages, include the
editable-install command before tests unless the task intentionally validates
another installation mode.

## Risks and caveats

List design risks, external-tool caveats, or edge cases.

## Change-control notes

State whether this task is allowed to change design/architecture/governance docs. If yes, list required decision-log or ADR updates.

## Context promotion and archive notes

State what current knowledge, if any, must be promoted to active project-control files before this task is completed or archived.

Completed or superseded task files are historical context. They should not be treated as current instructions unless reactivated by a later task or explicit user command.

## Completion notes

Fill after implementation. Include:

- summary of changes;
- files changed;
- tests/lint commands run and results;
- deviations from scope, if any;
- review findings, if any;
- project-control files updated;
- current knowledge promoted to active docs;
- reusable task-formulation lessons promoted to templates/docs;
- artifact/archive hygiene notes, if user-facing patches or archives were produced;
- known limitations;
- follow-up work;
- suggested final squash commit.
