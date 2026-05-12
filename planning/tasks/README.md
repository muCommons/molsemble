# Task planning

This directory contains implementation task specifications.

Tasks should be small, explicit, and reviewable. Every task should state scope, non-scope, acceptance criteria, required tests, and validation commands.

Use `TASK-template.md` for new tasks.

Do not use task files to silently change project design. If a task discovers that the design or architecture must change, update the relevant project document and record the decision in `project/decisions.md` or an ADR.

Tasks should include a suggested branch name and final Conventional Commit-style squash message when the work is intended to be merged into `main`.
