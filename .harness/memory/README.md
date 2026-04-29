# Memory Templates

Use `.harness/memory/` in real projects for stable facts, long-lived decisions, recurring failure patterns, and reusable context.

## Template Repository Rule

In this template repository, memory files contain only templates, field definitions, and clearly marked examples. They do not contain the current build history.

## Never Store

- Temporary run logs.
- One-off command output.
- Absolute local paths.
- Private environment details.
- Ephemeral test artifacts.

