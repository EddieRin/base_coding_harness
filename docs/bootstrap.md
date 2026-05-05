# Bootstrap Guide

Use `scripts/bootstrap_harness.py` to migrate this harness into a target project.

## Recommended Flow

1. Decide on `--profile`, `--adapters`, and `--mode`.
2. If the target project already has approved tool manifests, prepare them for `--allowed-tools-file` and `--tool-registry-file`.
3. Run a preview with `--dry-run`.
4. Run the real bootstrap.
5. Review the target project checks.

## Docs-First Enforcement

- Bootstrapped target projects inherit the docs-first execution gate from this template.
- New runs in the target project should pass `python scripts/check_docs_first.py --name <run>` before moving into execution-ready `phase_state` values.
- `python scripts/reset_coordination.py --name <run> --project-phase DEVELOPMENT --phase-state EXECUTION` should fail when the required run docs are incomplete.

## Entry Doc Rendering

- When bootstrap copies the template's top-level `AGENTS.md` or `README.md` into a target project, it rewrites those files into target-scoped entry docs using the target directory name.
- Those rendered entry docs carry a hidden managed marker so future bootstrap runs can refresh them safely.
- Remove or replace that managed marker if the target project wants to take full manual ownership of those top-level docs.
- In `merge` mode, already customized target versions are preserved.
- If a target still has the untouched generic template text, a later bootstrap run may safely rewrite it into the target-scoped form.

## Example

```bash
python scripts/bootstrap_harness.py \
  --target ../my-project \
  --profile default \
  --adapters codex,claude,cursor \
  --mode merge
```

## Tool Authorization in New Projects

This template currently ships with `agent-browser` authorized as a CLI-only browser automation tool. It does not ship any MCP configuration for that tool.

A new project may inherit that authorization or override it by updating:

- `.harness/tools/allowed_tools.md`
- `.harness/tools/tool_registry.yaml`

Only after explicit approval of the concrete tools to be used in that target project.

To prepare the local CLI in a target project environment:

```bash
./scripts/install_agent_browser_cli.sh
```
