# Coding Harness Entry Point

This repository is a tool-agnostic Coding Harness template for Codex, Claude Code, Cursor, and other coding CLI agents. `AGENTS.md` is the primary instruction entry point for every agent.

## Read Order

Read these files in order before starting substantial work:

1. `AGENTS.md`
2. `.harness/protocol.md`
3. `.harness/lifecycle.md`
4. `.harness/state_machine.md`
5. `.harness/roles.md`
6. `PLANS.md`
7. `.harness/tools/allowed_tools.md`
8. `.harness/tools/tool_policy.md`
9. `docs/index.md`
10. `.harness/bootstrap.md`

## Operating Rules

- Complex or ambiguous work must follow Plan First and Docs First.
- Every task run belongs in `.harness/runs/<run_id>/`.
- Nontrivial work must document `objective.md`, `requirement_brief.md`, `acceptance_criteria.md`, and `plan.json` before entering execution.
- Agents must identify the task type first and then select an appropriate `phase_profile`.
- Different tasks may use different `project_phase` flows. Do not force all tasks through `PROTOTYPE_DESIGN` or `DELIVERY`.
- A run must not move into execution-ready `phase_state` values until the docs-first gate passes.
- A run must not skip the current profile's required ready gate before changing `project_phase`.
- Every phase transition must update `state.json`.
- Phase-internal execution must follow `.harness/lifecycle.md`.
- Agents must not fabricate verification results, test runs, reviews, or tool execution.
- Before declaring completion, run the required repository checks.
- This template repository must not write the current build process into `.harness/memory/`.
- State changes and coordination notes for the current build must not be written into `.harness/memory/`.
- All agents may use only tools explicitly listed in `.harness/tools/allowed_tools.md`.
- Unauthorized tools must not be auto-integrated, auto-configured, or auto-recommended.
- Adding a new tool requires explicit user confirmation before updating `allowed_tools.md` and `tool_registry.yaml`.
- Bootstrap logic lives in `scripts/bootstrap_harness.py` with a shell wrapper at `scripts/bootstrap_harness.sh`.

## Execution Contract

- Use `.harness/protocol.md` for the shared task contract.
- Use `.harness/state_machine.md` for the three-layer `project_phase` / `phase_state` / `gate` model and phase-profile selection rules.
- Use `PLANS.md` to decide when a plan is mandatory and where to store it.
- Use `scripts/check_docs_first.py` and `scripts/reset_coordination.py` to enforce the docs-first execution gate on real runs.
- Use `scripts/init_run.py --profile <profile>` when creating a run that should start from a non-default phase profile.
- Use `.harness/tools/allowed_tools.md` as the single source of truth for permitted tooling.
- Use `.harness/bootstrap.md` when migrating this template into a new project.
- In Claude Code adapters, keep project slash commands under `.claude/commands/` namespaced with `harness-*` names so the harness does not shadow Claude built-ins or mode names such as `plan` and `review`; Claude Code plan mode remains the native `Shift+Tab` permission-mode toggle.
