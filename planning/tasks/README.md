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

During private solo pre-alpha development, the user may explicitly choose a
direct-to-`dev` mode for small chat-led tasks. In that mode, keep task files,
validation, and completion notes, but integrate through one atomic user-made
commit on `dev` or an amend to the current task commit instead of a task-branch
squash. Task branches remain the safer default for larger, parallel, or public
work.

Tasks should include a suggested final Conventional Commit-style message for the task-level squash or direct commit.

Task files have a lifecycle. Active and near-future task files may remain in this directory. Completed, superseded, or abandoned task files may be moved to an archive once important current information has been promoted into active project-control files. Completed or archived task files are historical context and should not be read by default during normal implementation.

## Future task formulation checklist

When writing or finalizing future task specs:

- Make acceptance criteria testable where practical.
- Include setup commands before validation commands, especially for `src/`
  layout packages.
- Prefer `python -m pytest` and `python -m ruff ...` over bare `pytest` and
  `ruff` so validation runs in the same Python environment used for
  installation.
- If the requirement is about clean-import side effects, require a
  subprocess-based test.
- Record failed validation commands and distinguish code failures from
  environment, network, or dependency-resolution failures.
- Record review findings and reusable task-formulation lessons in completion
  notes.
- Promote reusable lessons from completed tasks into this README, the task
  template, or another active project-control file.
- When returning archives or patch bundles, exclude generated caches and local
  artifacts such as `__pycache__/`, `.pytest_cache/`, `.ruff_cache/`, build
  outputs, virtual environments, and local run directories.
