# Bootstrap Rules

This template can be migrated into a target project with `scripts/bootstrap_harness.py` or `scripts/bootstrap_harness.sh`.

## Principles

- Default behavior is merge-oriented and non-destructive.
- Existing target files are preserved unless overwrite mode is explicitly requested.
- `Makefile` and `.gitignore` are merged with append-only harness blocks.
- Top-level `AGENTS.md` and `README.md` should read like target-project entry docs, not like the template repository, when they originate from the template copy.
- Bootstrap-managed target entry docs may include a hidden marker so future runs can refresh them while still allowing projects to remove the marker and take manual ownership.
- Bootstrapped target projects should inherit the docs-first execution gate and the related scripts.
- Bootstrap must not write transient execution history into `.harness/memory/`.

## Target Output

A real bootstrap into a target project may create:

- `.harness/`
- adapter directories selected by `--adapters`
- `scripts/`
- `templates/`
- `docs/`
- `.harness/bootstrap_record.json`

## Template Repository Rule

While constructing or maintaining this template repository, do not create a real `.harness/bootstrap_record.json`. That record belongs only to future target projects.

## Tool Authorization During Bootstrap

- If a target project already has approved tool manifests, pass them with `--allowed-tools-file` and `--tool-registry-file`.
- If no replacement manifests are provided, the target inherits the template's current tool authorization files.
