# Bootstrap Guide

Use `scripts/bootstrap_harness.py` to migrate this harness into a target project.

## Recommended Flow

1. Decide on `--profile`, `--adapters`, and `--mode`.
2. If the target project already has approved tool manifests, prepare them for `--allowed-tools-file` and `--tool-registry-file`.
3. Run a preview with `--dry-run`.
4. Run the real bootstrap.
5. Review the target project checks.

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
