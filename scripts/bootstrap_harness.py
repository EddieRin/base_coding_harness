#!/usr/bin/env python3
"""Bootstrap the harness template into a target project."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable


ROOT_FILES = ["AGENTS.md", "CLAUDE.md", "README.md", "PLANS.md"]
COMMON_DIRS = [".harness", "docs", "templates", "scripts"]
PROFILE_EXTRA_DIRS = {
    "minimal": [],
    "default": ["examples"],
    "full": ["examples"],
}
ADAPTER_DIRS = {
    "codex": ".codex",
    "claude": ".claude",
    "cursor": ".cursor",
}

MAKEFILE_MARKER_START = "# >>> coding-harness targets >>>"
MAKEFILE_MARKER_END = "# <<< coding-harness targets <<<"
GITIGNORE_BLOCK = """# >>> coding-harness ignores >>>
.harness/archive/
.harness/runs/*/tmp/
.harness/runs/*/.cache/
__pycache__/
*.pyc
.claude/settings.local.json
*.bak-*
# <<< coding-harness ignores <<<
"""


def timestamp_slug() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def project_name(target_root: Path) -> str:
    return target_root.name or "project"


def project_title(target_root: Path) -> str:
    tokens = [token for token in re.split(r"[-_.\s]+", project_name(target_root)) if token]
    if not tokens:
        return "Project"
    return " ".join(token.capitalize() for token in tokens)


def target_doc_marker(relative: str) -> str:
    return f"<!-- Managed by bootstrap_harness.py: target-entry-doc {relative} -->\n\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--template",
        default=str(Path(__file__).resolve().parent.parent),
        help="Harness template repository path",
    )
    parser.add_argument("--target", required=True, help="Target project path")
    parser.add_argument(
        "--profile",
        choices=["minimal", "default", "full"],
        default="default",
        help="Bootstrap profile",
    )
    parser.add_argument(
        "--adapters",
        default="codex,claude,cursor",
        help="Comma-separated adapters to include",
    )
    parser.add_argument(
        "--mode",
        choices=["merge", "overwrite", "skip-existing"],
        default="merge",
        help="File handling mode",
    )
    parser.add_argument(
        "--backup",
        action="store_true",
        help="Create .bak-<timestamp> backups when overwrite mode replaces files",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview actions without writing files",
    )
    parser.add_argument(
        "--no-post-check",
        action="store_true",
        help="Skip post-bootstrap harness checks in the target project",
    )
    parser.add_argument(
        "--no-makefile",
        action="store_true",
        help="Do not migrate or merge Makefile",
    )
    parser.add_argument(
        "--no-gitignore",
        action="store_true",
        help="Do not migrate or merge .gitignore",
    )
    parser.add_argument(
        "--allowed-tools-file",
        help="Optional source file to copy into target .harness/tools/allowed_tools.md",
    )
    parser.add_argument(
        "--tool-registry-file",
        help="Optional source file to copy into target .harness/tools/tool_registry.yaml",
    )
    return parser.parse_args()


def list_files(directory: Path) -> list[Path]:
    return sorted(path for path in directory.rglob("*") if path.is_file())


def should_copy_path(relative: Path) -> bool:
    parts = relative.parts
    if relative == Path(".harness/bootstrap_record.json"):
        return False
    if "__pycache__" in parts:
        return False
    if relative.suffix == ".pyc":
        return False
    if relative == Path(".claude/settings.local.json"):
        return False
    if len(parts) >= 3 and parts[0] == ".harness" and parts[1] == "runs" and parts[2] != ".gitkeep":
        return False
    return True


def build_selection(template_root: Path, profile: str, adapters: list[str]) -> list[tuple[Path, str]]:
    selected: list[tuple[Path, str]] = []

    for relative in ROOT_FILES:
        selected.append((template_root / relative, relative))
    for relative in COMMON_DIRS:
        base = template_root / relative
        for path in list_files(base):
            relpath = path.relative_to(template_root)
            if should_copy_path(relpath):
                selected.append((path, str(relpath)))
    for relative in PROFILE_EXTRA_DIRS[profile]:
        base = template_root / relative
        for path in list_files(base):
            relpath = path.relative_to(template_root)
            if should_copy_path(relpath):
                selected.append((path, str(relpath)))
    for adapter in adapters:
        base = template_root / ADAPTER_DIRS[adapter]
        for path in list_files(base):
            relpath = path.relative_to(template_root)
            if should_copy_path(relpath):
                selected.append((path, str(relpath)))

    return selected


def ensure_parent(path: Path, dry_run: bool) -> None:
    if dry_run:
        return
    path.parent.mkdir(parents=True, exist_ok=True)


def backup_path(path: Path) -> Path:
    return path.with_name(f"{path.name}.bak-{timestamp_slug()}")


def record(summary: dict[str, list[str]], key: str, item: str) -> None:
    summary[key].append(item)


def copy_file(
    source: Path,
    destination: Path,
    relative: str,
    mode: str,
    summary: dict[str, list[str]],
    dry_run: bool,
    backup: bool,
    existed_before: bool,
    merge_uses_preexisting_only: bool = False,
) -> None:
    if not source.is_file():
        record(summary, "missing", relative)
        return

    destination_exists_now = destination.exists()
    should_skip_on_merge = destination_exists_now
    if merge_uses_preexisting_only:
        should_skip_on_merge = existed_before

    if mode in {"merge", "skip-existing"} and should_skip_on_merge:
        record(summary, "skipped", relative)
        return

    if destination_exists_now and mode == "overwrite":
        if backup:
            bak = backup_path(destination)
            record(summary, "backed_up", f"{relative} -> {bak.name}")
            if not dry_run:
                if destination.is_file():
                    shutil.copy2(destination, bak)
                else:
                    shutil.copytree(destination, bak)
        record(summary, "overwritten", relative)
    else:
        record(summary, "copied", relative)

    if dry_run:
        return

    ensure_parent(destination, dry_run=False)
    shutil.copy2(source, destination)


def render_target_agents_md(target_root: Path) -> str:
    name = project_name(target_root)
    return f"""{target_doc_marker("AGENTS.md")}# Project Agent Entry Point

This repository is `{name}`. It uses the Coding Harness to coordinate Codex, Claude Code, Cursor, and other coding CLI agents. `AGENTS.md` is the primary instruction entry point for every agent working in this project.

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
- Keep `.harness/memory/` for stable, reusable project knowledge. Do not store transient commands, temporary paths, environment snapshots, or one-off execution logs there.
- All agents may use only tools explicitly listed in `.harness/tools/allowed_tools.md`.
- Unauthorized tools must not be auto-integrated, auto-configured, or auto-recommended.
- Adding a new tool requires explicit user confirmation before updating `allowed_tools.md` and `tool_registry.yaml`.
- Bootstrap logic lives in `scripts/bootstrap_harness.py` with a shell wrapper at `scripts/bootstrap_harness.sh` when this project is used to seed another repository.

## Execution Contract

- Use `.harness/protocol.md` for the shared task contract.
- Use `.harness/state_machine.md` for the three-layer `project_phase` / `phase_state` / `gate` model and phase-profile selection rules.
- Use `PLANS.md` to decide when a plan is mandatory and where to store it.
- Use `scripts/check_docs_first.py` and `scripts/reset_coordination.py` to enforce the docs-first execution gate on real runs.
- Use `scripts/init_run.py --profile <profile>` when creating a run that should start from a non-default phase profile.
- Use `.harness/tools/allowed_tools.md` as the single source of truth for permitted tooling.
- Use `.harness/bootstrap.md` when bootstrapping this harness into another project.
- Keep `.claude/commands/` namespaced with `harness-*` names so target projects do not shadow Claude Code built-ins or mode names; Claude Code plan mode remains the native `Shift+Tab` permission-mode toggle.
"""


def render_target_readme_md(target_root: Path) -> str:
    name = project_name(target_root)
    title = project_title(target_root)
    return f"""{target_doc_marker("README.md")}# {title}

This repository is `{name}`. It uses the Coding Harness to coordinate coding CLI agents through a shared protocol in `.harness/`, adapter layers for `Codex`, `Claude Code`, and `Cursor`, deterministic scripts in `scripts/`, and portable templates in `templates/`.

## What It Provides

- `AGENTS.md` as the unified entry point for agents working in this project.
- `.harness/` as the shared protocol, lifecycle, role, workflow, memory, and tool-governance layer.
- `.codex/`, `.claude/`, and `.cursor/` as thin adapter layers that point back to the shared harness contract.
- `scripts/` and `Makefile` targets for repeatable checks, run initialization, archival, adapter sync checks, link validation, and project bootstrap.

## Using This Repository

### Codex

Start with `AGENTS.md`, then follow `.codex/README.md`.

### Claude Code

Start with `AGENTS.md`, then follow `CLAUDE.md` and `.claude/README.md`.

Project slash commands under `.claude/commands/` should stay namespaced with `harness-*`. Plan mode remains the native Claude Code permission mode toggled with `Shift+Tab` and is not redefined by this harness.

### Cursor

Load `.cursor/rules/harness.mdc` and keep `AGENTS.md` as the canonical rule source.

### Generic CLI Agents

Start with `AGENTS.md`, then use `.harness/protocol.md` and `docs/adapters/generic_cli_agent.md`.

## Task Lifecycle

Initialize a new run:

```bash
python scripts/init_run.py --name demo-run
```

Complete the required run docs and verify docs-first readiness:

```bash
python scripts/check_docs_first.py --name demo-run
python scripts/reset_coordination.py --name demo-run --project-phase DEVELOPMENT --phase-state EXECUTION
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

## Harness Bootstrap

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

Check `.harness/tools/allowed_tools.md` and `.harness/tools/tool_registry.yaml` for the current tool authorization set in this project.

If `agent-browser` is authorized, install or upgrade the local CLI with:

```bash
./scripts/install_agent_browser_cli.sh
make install-agent-browser-cli
```

If you bootstrap a new project and already have approved tool manifests, pass them with:

```bash
python scripts/bootstrap_harness.py \\
  --target ../demo-project \\
  --allowed-tools-file /path/to/allowed_tools.md \\
  --tool-registry-file /path/to/tool_registry.yaml
```

## Memory Policy

Use `.harness/memory/` for stable, reusable project knowledge. Do not store transient execution traces there.
"""


TARGET_RENDERERS = {
    "AGENTS.md": render_target_agents_md,
    "README.md": render_target_readme_md,
}


def looks_like_bootstrap_rendered_doc(relative: str, text: str, target_root: Path) -> bool:
    if text.startswith(target_doc_marker(relative)):
        return True

    name = project_name(target_root)
    if relative == "AGENTS.md":
        legacy_prefix = (
            "# Project Agent Entry Point\n\n"
            f"This repository is `{name}`. It uses the Coding Harness to coordinate Codex, Claude Code, "
            "Cursor, and other coding CLI agents."
        )
        return text.startswith(legacy_prefix)

    if relative == "README.md":
        title = project_title(target_root)
        legacy_prefix = (
            f"# {title}\n\n"
            f"This repository is `{name}`. It uses the Coding Harness to coordinate coding CLI agents "
            "through a shared protocol in `.harness/`, adapter layers for `Codex`, `Claude Code`, "
            "and `Cursor`, deterministic scripts in `scripts/`, and portable templates in `templates/`."
        )
        return text.startswith(legacy_prefix)

    return False


def makefile_block(existing_text: str) -> str:
    lines = [MAKEFILE_MARKER_START]
    if "PYTHON ?= python" not in existing_text:
        lines.append("PYTHON ?= python")
        lines.append("")
    if "\ncheck:\n" not in f"\n{existing_text}":
        lines.extend(
            [
                "check:",
                "\t$(PYTHON) scripts/check_harness.py",
                "",
            ]
        )
    lines.extend(
        [
            "check-harness:",
            "\t$(PYTHON) scripts/check_harness.py",
            "",
            "check-docs-first:",
            "\t$(PYTHON) scripts/check_docs_first.py",
            "",
            "init-run:",
            "\t$(PYTHON) scripts/init_run.py --name demo-run",
            "",
            "archive-run:",
            "\t$(PYTHON) scripts/archive_run.py --name demo-run --label demo",
            "",
            "sync-check:",
            "\t$(PYTHON) scripts/sync_tool_adapters.py",
            "",
            "verify-links:",
            "\t$(PYTHON) scripts/verify_links.py",
            "",
            "install-agent-browser-cli:",
            "\t./scripts/install_agent_browser_cli.sh",
            "",
            "bootstrap-dry-run:",
            "\t$(PYTHON) scripts/bootstrap_harness.py --target ../demo-project --dry-run",
            "",
            "bootstrap:",
            "\t$(PYTHON) scripts/bootstrap_harness.py --target ../demo-project --profile default --adapters codex,claude,cursor --mode merge",
            MAKEFILE_MARKER_END,
            "",
        ]
    )
    return "\n".join(lines)


def replace_managed_block(text: str, start_marker: str, end_marker: str, replacement: str) -> str:
    pattern = re.compile(rf"{re.escape(start_marker)}.*?{re.escape(end_marker)}\n?", re.DOTALL)
    return pattern.sub(replacement.rstrip() + "\n", text, count=1)


def merge_makefile(template_root: Path, target_root: Path, summary: dict[str, list[str]], dry_run: bool) -> None:
    relative = "Makefile"
    destination = target_root / relative
    source = template_root / relative

    if not destination.exists():
        record(summary, "copied", relative)
        if not dry_run:
            shutil.copy2(source, destination)
        return

    existing = destination.read_text(encoding="utf-8")
    source_text = source.read_text(encoding="utf-8")
    if existing.strip() == source_text.strip():
        record(summary, "skipped", relative)
        return
    if MAKEFILE_MARKER_START in existing:
        refreshed = replace_managed_block(existing, MAKEFILE_MARKER_START, MAKEFILE_MARKER_END, makefile_block(existing))
        if refreshed == existing:
            record(summary, "skipped", relative)
            return
        record(summary, "merged", relative)
        if not dry_run:
            destination.write_text(refreshed, encoding="utf-8")
        return

    merged_text = existing.rstrip() + "\n\n" + makefile_block(existing)
    record(summary, "merged", relative)
    if not dry_run:
        destination.write_text(merged_text, encoding="utf-8")


def merge_gitignore(template_root: Path, target_root: Path, summary: dict[str, list[str]], dry_run: bool) -> None:
    relative = ".gitignore"
    destination = target_root / relative
    source = template_root / relative

    if not destination.exists():
        record(summary, "copied", relative)
        if not dry_run:
            shutil.copy2(source, destination)
        return

    existing = destination.read_text(encoding="utf-8")
    if "# >>> coding-harness ignores >>>" in existing:
        refreshed = replace_managed_block(
            existing,
            "# >>> coding-harness ignores >>>",
            "# <<< coding-harness ignores <<<",
            GITIGNORE_BLOCK,
        )
        if refreshed == existing:
            record(summary, "skipped", relative)
            return
        record(summary, "merged", relative)
        if not dry_run:
            destination.write_text(refreshed, encoding="utf-8")
        return

    merged_text = existing.rstrip() + "\n\n" + GITIGNORE_BLOCK
    record(summary, "merged", relative)
    if not dry_run:
        destination.write_text(merged_text, encoding="utf-8")


def render_target_entry_docs(
    template_root: Path,
    target_root: Path,
    summary: dict[str, list[str]],
    dry_run: bool,
    existed_before: Callable[[Path], bool],
) -> None:
    for relative, renderer in TARGET_RENDERERS.items():
        source = template_root / relative
        if not source.is_file():
            continue

        destination = target_root / relative
        source_text = source.read_text(encoding="utf-8")
        desired_text = renderer(target_root)

        if destination.exists():
            current_text = destination.read_text(encoding="utf-8")
        elif not existed_before(destination):
            current_text = source_text
        else:
            continue

        if current_text == desired_text:
            continue

        if existed_before(destination) and current_text != source_text and not looks_like_bootstrap_rendered_doc(
            relative, current_text, target_root
        ):
            continue

        record(summary, "merged", f"{relative} (rendered for target)")
        if dry_run:
            continue

        ensure_parent(destination, dry_run=False)
        destination.write_text(desired_text, encoding="utf-8")


def write_bootstrap_record(
    template_root: Path,
    target_root: Path,
    args: argparse.Namespace,
    summary: dict[str, list[str]],
) -> None:
    record_path = target_root / ".harness/bootstrap_record.json"
    payload = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "template": str(template_root),
        "target": str(target_root),
        "profile": args.profile,
        "adapters": [item.strip() for item in args.adapters.split(",") if item.strip()],
        "mode": args.mode,
        "allowed_tools_file": args.allowed_tools_file,
        "tool_registry_file": args.tool_registry_file,
        "summary": {key: len(value) for key, value in summary.items()},
    }
    record(summary, "copied", ".harness/bootstrap_record.json")
    record_path.parent.mkdir(parents=True, exist_ok=True)
    record_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def run_post_check(target_root: Path, summary: dict[str, list[str]]) -> int:
    command = [sys.executable, "scripts/check_harness.py"]
    print(f"Post-check: {' '.join(command)}")
    result = subprocess.run(command, cwd=target_root, check=False)
    if result.returncode == 0:
        record(summary, "merged", "post-check")
    return result.returncode


def print_summary(summary: dict[str, list[str]]) -> None:
    print("Summary:")
    for key in ["copied", "merged", "skipped", "overwritten", "backed_up", "missing"]:
        values = summary[key]
        print(f"- {key}: {len(values)}")
        for value in values:
            print(f"  - {value}")


def main() -> int:
    args = parse_args()
    template_root = Path(args.template).resolve()
    target_root = Path(args.target).resolve()
    adapters = [item.strip() for item in args.adapters.split(",") if item.strip()]

    invalid_adapters = [adapter for adapter in adapters if adapter not in ADAPTER_DIRS]
    if invalid_adapters:
        print(f"Unsupported adapters: {', '.join(invalid_adapters)}", file=sys.stderr)
        return 1
    if not template_root.is_dir():
        print(f"Template path does not exist: {template_root}", file=sys.stderr)
        return 1

    summary: dict[str, list[str]] = defaultdict(list)
    target_preexisting: dict[Path, bool] = {}

    def existed_before(path: Path) -> bool:
        if path not in target_preexisting:
            target_preexisting[path] = path.exists()
        return target_preexisting[path]

    selection = build_selection(template_root, args.profile, adapters)

    if not args.dry_run:
        target_root.mkdir(parents=True, exist_ok=True)

    for source, relative in selection:
        destination = target_root / relative
        copy_file(
            source=source,
            destination=destination,
            relative=relative,
            mode=args.mode,
            summary=summary,
            dry_run=args.dry_run,
            backup=args.backup,
            existed_before=existed_before(destination),
        )

    if not args.no_makefile:
        merge_makefile(template_root, target_root, summary, args.dry_run)
    if not args.no_gitignore:
        merge_gitignore(template_root, target_root, summary, args.dry_run)
    render_target_entry_docs(template_root, target_root, summary, args.dry_run, existed_before)

    custom_files = [
        (args.allowed_tools_file, ".harness/tools/allowed_tools.md"),
        (args.tool_registry_file, ".harness/tools/tool_registry.yaml"),
    ]
    for source_name, relative in custom_files:
        if not source_name:
            continue
        source = Path(source_name).resolve()
        destination = target_root / relative
        copy_file(
            source=source,
            destination=destination,
            relative=relative,
            mode=args.mode,
            summary=summary,
            dry_run=args.dry_run,
            backup=args.backup,
            existed_before=existed_before(destination),
            merge_uses_preexisting_only=True,
        )

    if not args.dry_run:
        write_bootstrap_record(template_root, target_root, args, summary)

    print_summary(summary)

    if args.dry_run or args.no_post_check:
        return 0

    return run_post_check(target_root, summary)


if __name__ == "__main__":
    sys.exit(main())
