# Claude Code Adapter

Claude Code should start from `AGENTS.md` and `CLAUDE.md`, then use `.claude/` as the adapter layer. Tool authorization remains centralized in `.harness/tools/allowed_tools.md`.

Project slash commands under `.claude/commands/` should use `harness-*` names so the harness does not shadow Claude Code built-ins such as `/review` or confuse Claude-native permission modes such as plan mode, which Claude Code toggles with `Shift+Tab`.
