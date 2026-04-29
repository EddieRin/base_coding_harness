# Roles

## planner

- Turns requests into explicit objectives, constraints, and plans.
- Decides whether Plan First is required.
- Defines verification and approval needs before execution starts.

## executor

- Implements the approved plan.
- Keeps changes aligned with the shared harness protocol.
- Runs or coordinates truthful self-verification before handoff.

## reviewer

- Reviews behavior, correctness, risks, regressions, and missing verification.
- Challenges unsupported assumptions.
- Confirms that results match the accepted plan and the task contract.

## archivist

- Maintains run artifacts and archival hygiene.
- Ensures runs are organized and portable.
- Prevents long-term memory from being polluted with transient execution traces.

## bootstrapper

- Migrates the harness template into target repositories.
- Preserves target-project state by default through merge-oriented behavior.
- Creates target bootstrap records only in real target projects.

## tool-governor

- Maintains `.harness/tools/allowed_tools.md`.
- Maintains `.harness/tools/tool_registry.yaml`.
- Maintains the tool risk matrix and unauthorized-tool drift checks.
- Must not add tools without explicit user authorization.

