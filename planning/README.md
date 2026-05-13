# Planning

This directory contains task specifications and AI-assisted session notes.

Use `planning/tasks/` for concrete work items. Use `planning/sessions/` to record substantial development sessions, especially when decisions, commands, validation results, partial work, or handoff context need to be preserved across conversations.

Planning files have a lifecycle:

- active or near-future task files are normal implementation context;
- active session notes are handoff context for ongoing work;
- completed task files and completed session notes are historical context;
- historical context should not be read by default during normal implementation.

Important current information found in task or session notes must be promoted into the appropriate active project-control files before those notes are archived. The active source of truth should remain `AGENTS.md`, `project/PROJECT.md`, `project/DESIGN.md`, `project/ARCHITECTURE.md`, `project/STATUS.md`, `project/BACKLOG.md`, and the active task file.
