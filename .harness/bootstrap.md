# Bootstrap Rules

This template can be migrated into a target project with `scripts/bootstrap_harness.py` or `scripts/bootstrap_harness.sh`.

## Principles

- Default behavior is merge-oriented and non-destructive.
- Existing target files are preserved unless overwrite mode is explicitly requested.
- `Makefile` and `.gitignore` are merged with append-only harness blocks.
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
- If no authorized tools are provided, the target inherits the empty tool template.

