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

## Branch

Suggested branch name:

```text
task-XXX-short-slug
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

List commands that should be run before completing the task.

## Risks and caveats

List design risks, external-tool caveats, or edge cases.

## Change-control notes

State whether this task is allowed to change design/architecture docs. If yes, list required decision-log or ADR updates.

## Completion notes

Fill after implementation. Include:

- summary of changes;
- files changed;
- tests/lint commands run and results;
- deviations from scope, if any;
- project-control files updated;
- known limitations;
- follow-up work;
- suggested final squash commit.
