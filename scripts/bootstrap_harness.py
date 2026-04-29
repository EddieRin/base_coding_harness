#!/usr/bin/env python3
"""Bootstrap the harness template into a target project."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path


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
*.bak-*
# <<< coding-harness ignores <<<
"""


def timestamp_slug() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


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


def build_selection(template_root: Path, profile: str, adapters: list[str]) -> list[tuple[Path, str]]:
    selected: list[tuple[Path, str]] = []

    for relative in ROOT_FILES:
        selected.append((template_root / relative, relative))
    for relative in COMMON_DIRS:
        base = template_root / relative
        for path in list_files(base):
            selected.append((path, str(path.relative_to(template_root))))
    for relative in PROFILE_EXTRA_DIRS[profile]:
        base = template_root / relative
        for path in list_files(base):
            selected.append((path, str(path.relative_to(template_root))))
    for adapter in adapters:
        base = template_root / ADAPTER_DIRS[adapter]
        for path in list_files(base):
            selected.append((path, str(path.relative_to(template_root))))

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
    if MAKEFILE_MARKER_START in existing:
        record(summary, "skipped", relative)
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
        record(summary, "skipped", relative)
        return

    merged_text = existing.rstrip() + "\n\n" + GITIGNORE_BLOCK
    record(summary, "merged", relative)
    if not dry_run:
        destination.write_text(merged_text, encoding="utf-8")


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

