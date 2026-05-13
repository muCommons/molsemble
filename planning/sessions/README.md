# Session notes

This directory contains notes from substantial AI-assisted development sessions.

Session notes preserve handoff context across long-running work: what was inspected, what was changed, which commands were run, what decisions were made, and what remains unfinished.

Session notes are not authoritative project documentation. Important current conclusions from a session must be promoted into the active task file, `project/STATUS.md`, `project/DESIGN.md`, `project/ARCHITECTURE.md`, `project/decisions.md`, an ADR, or another active project-control file as appropriate.

When a session produces user-facing archives or patch bundles, record whether
generated caches and local artifacts were excluded. Archives should not include
`__pycache__/`, `.pytest_cache/`, `.ruff_cache/`, build outputs, virtual
environments, or local run directories.

Use `SESSION-template.md` for new session notes.

Create or update a session note when:

- implementation spans a long chat or work session;
- work is paused before the task is complete;
- work is transferred between chats or agents;
- multiple files are changed and future handoff context may be useful;
- validation commands were run and results should be preserved;
- blockers, deviations, or follow-up tasks were discovered.

For trivial tasks completed in one pass, the task completion notes may be enough.

Use one primary active session note per active task branch when practical. In explicit direct-to-`dev` mode, use one primary session note per active task. Separate session notes may be used for distinct agents, distinct work periods, or explicit process-analysis experiments.

Session notes may include suggested final commit messages and merge notes, but AI assistants must not merge, squash, rebase, tag, release, push, or open pull requests unless explicitly asked.

Completed session notes are historical context. Do not read them by default during normal implementation. Read them only when continuing the same task, investigating a specific past change, or doing explicit process analysis.

If a session reveals a reusable improvement to task formulation, validation
commands, testing style, review criteria, or AI-assisted development workflow,
record it in the session note and promote the general rule to
`planning/tasks/README.md`, `planning/tasks/TASK-template.md`, this README, or
another active project-control file as appropriate.
