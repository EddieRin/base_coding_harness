# Claude Code Compatibility Entry

`AGENTS.md` is the primary rule set for this repository.

Claude Code should start with:

1. `AGENTS.md`
2. `.claude/README.md`
3. `.harness/protocol.md`
4. `.harness/tools/allowed_tools.md`

Do not duplicate or replace the global rules here. Claude-specific command, agent, skill, and hook adapters live under `.claude/`.

Claude Code plan mode remains the native Claude permission mode toggled inside Claude Code with `Shift+Tab`. Project slash commands in `.claude/commands/` must stay namespaced with `harness-*` names and must not reuse Claude built-in command names or mode terms such as `plan` and `review`.
