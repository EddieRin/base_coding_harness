# Unified Coding Harness

This repository is a reusable Coding Harness template for coding CLI agents. It provides a shared protocol in `.harness/`, adapter layers for `Codex`, `Claude Code`, and `Cursor`, deterministic scripts in `scripts/`, and portable starter templates in `templates/`.

## What It Provides

- `AGENTS.md` as the unified agent entry point.
- `.harness/` as the tool-agnostic protocol, lifecycle, role, workflow, memory, and tool-governance layer.
- `.codex/`, `.claude/`, and `.cursor/` as thin adapter layers that point back to the shared harness contract.
- `scripts/` and `Makefile` targets for repeatable checks, run initialization, archival, adapter sync checks, link validation, and project bootstrap.

## Docs-First Mode

This harness runs in strong docs-first mode for nontrivial work:

- create a run directory first
- complete `objective.md`, `requirement_brief.md`, `acceptance_criteria.md`, and `plan.json`
- pass the docs-first gate before moving the run into `EXECUTION`

The gate is enforced through:

- `python scripts/check_docs_first.py`
- `python scripts/reset_coordination.py --name <run> --phase EXECUTION`

## Using This Harness

### Codex

Start with `AGENTS.md`, then follow `.codex/README.md`.

### Claude Code

Start with `AGENTS.md`, then follow `CLAUDE.md` and `.claude/README.md`.

For Claude Code, project slash commands under `.claude/commands/` are intentionally namespaced with `harness-*`. Plan mode remains the native Claude Code permission mode toggled with `Shift+Tab` and is not redefined by this harness.

### Cursor

Load `.cursor/rules/harness.mdc` and keep `AGENTS.md` as the canonical rule source.

### Generic CLI Agents

Start with `AGENTS.md`, then use `.harness/protocol.md` and `docs/adapters/generic_cli_agent.md`.

## Task Lifecycle

Initialize a new run:

```bash
python scripts/init_run.py --name demo-run
```

Fill the required run docs, then verify docs-first readiness:

```bash
python scripts/check_docs_first.py --name demo-run
```

Advance the run to execution only after the gate passes:

```bash
python scripts/reset_coordination.py --name demo-run --phase EXECUTION
```

Run harness checks:

```bash
python scripts/check_harness.py
python scripts/check_docs_first.py
make check-harness
```

Archive a completed run:

```bash
python scripts/archive_run.py --name demo-run --label demo
```

## Bootstrap Into a New Project

Preview the migration:

```bash
python scripts/bootstrap_harness.py --target ../demo-project --dry-run
```

Run the migration:

```bash
python scripts/bootstrap_harness.py --target ../demo-project --profile default --adapters codex,claude,cursor --mode merge
```

Shell wrapper:

```bash
./scripts/bootstrap_harness.sh ../demo-project
```

## Authorized Tools

This template currently authorizes one concrete tool:

- `agent-browser` for browser automation through the local CLI only
- `agent-browser` is not authorized through MCP in this harness

The shared authorization files remain:

- `.harness/tools/allowed_tools.md`
- `.harness/tools/tool_registry.yaml`

Install or upgrade the CLI locally with:

```bash
./scripts/install_agent_browser_cli.sh
make install-agent-browser-cli
```

If you bootstrap a new project and already have approved tool manifests, pass them with:

```bash
python scripts/bootstrap_harness.py \
  --target ../demo-project \
  --allowed-tools-file /path/to/allowed_tools.md \
  --tool-registry-file /path/to/tool_registry.yaml
```

## Memory Policy

This template repository intentionally does not store the current construction process in `.harness/memory/`. Memory files here are only templates and field definitions. Real history belongs in future project runs or in target projects after bootstrap.
