# Coding Harness Entry Point

This repository is a tool-agnostic Coding Harness template for Codex, Claude Code, Cursor, and other coding CLI agents. `AGENTS.md` is the primary instruction entry point for every agent.

## Read Order

Read these files in order before starting substantial work:

1. `AGENTS.md`
2. `.harness/protocol.md`
3. `.harness/lifecycle.md`
4. `.harness/roles.md`
5. `PLANS.md`
6. `.harness/tools/allowed_tools.md`
7. `.harness/tools/tool_policy.md`
8. `docs/index.md`
9. `.harness/bootstrap.md`

## Operating Rules

- Complex or ambiguous work must follow Plan First.
- Every task run belongs in `.harness/runs/<run_id>/`.
- Agents must not fabricate verification results, test runs, reviews, or tool execution.
- Before declaring completion, run the required repository checks.
- This template repository must not write the current build process into `.harness/memory/`.
- All agents may use only tools explicitly listed in `.harness/tools/allowed_tools.md`.
- Unauthorized tools must not be auto-integrated, auto-configured, or auto-recommended.
- Adding a new tool requires explicit user confirmation before updating `allowed_tools.md` and `tool_registry.yaml`.
- Bootstrap logic lives in `scripts/bootstrap_harness.py` with a shell wrapper at `scripts/bootstrap_harness.sh`.

## Execution Contract

- Use `.harness/protocol.md` for the shared task contract.
- Use `PLANS.md` to decide when a plan is mandatory and where to store it.
- Use `.harness/tools/allowed_tools.md` as the single source of truth for permitted tooling.
- Use `.harness/bootstrap.md` when migrating this template into a new project.

