# Week 3 workspace

This is the only working directory the Week 3 safety demos use.

- `setting_sources=[]` keeps user/project/local Claude Code settings out of the session.
- `Bash` is disabled so shell commands cannot bypass the file policy.
- A `PreToolUse` hook denies built-in `Write`/`Edit` calls targeting `.env` and secret files.
- Built-in writes and the custom `write_incident_note` MCP tool require approval through `can_use_tool` unless a caller injects a different callback in tests.
- Files created by an approved live demo stay here as harmless scratch output.
