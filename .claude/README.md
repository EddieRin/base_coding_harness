# Claude Code Adapter

This directory is the Claude Code-specific adapter layer.

Primary references:

- `../AGENTS.md`
- `../CLAUDE.md`
- `../.harness/protocol.md`
- `../.harness/tools/allowed_tools.md`

Claude-specific commands, agents, skills, and hooks here must remain thin wrappers around the shared harness policy.

## Command Naming

Project slash commands in `.claude/commands/` are intentionally namespaced with `harness-*`.

- Do not use built-in Claude Code slash-command names such as `review`.
- Do not use mode terms such as `plan`.
- Claude Code plan mode remains the native permission mode toggled inside Claude Code with `Shift+Tab`, not a project command supplied by this harness.
- `.claude/settings.example.json` is an adapter example stub and does not redefine Claude Code permission modes.
