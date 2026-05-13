# Task planning

This directory contains implementation task specifications.

Tasks should be small, explicit, and reviewable. Every task should state scope, non-scope, acceptance criteria, required tests, validation commands, branch context, merge policy, and documentation requirements.

Use `TASK-template.md` for new tasks.

Do not use task files to silently change project design. If a task discovers that the design or architecture must change, update the relevant project document and record the decision in `project/decisions.md` or an ADR.

Default branch policy:

- task branches normally start from `dev`;
- task branches are normally named `task-XXX-short-slug`;
- reviewed task branches are normally squash-merged into `dev` as one task-level commit;
- promotion from `dev` to `main` is handled manually through a GitHub pull request;
- AI assistants must not merge, squash, rebase, tag, release, push, or open pull requests unless explicitly instructed.

Tasks should include a suggested final Conventional Commit-style message for the task-level squash commit.

Task files have a lifecycle. Active and near-future task files may remain in this directory. Completed, superseded, or abandoned task files may be moved to an archive once important current information has been promoted into active project-control files. Completed or archived task files are historical context and should not be read by default during normal implementation.
