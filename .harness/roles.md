# Roles

## planner

- Turns requests into explicit objectives, constraints, and plans.
- Classifies the task type and selects the appropriate `phase_profile` before execution starts.
- Decides whether Plan First is required.
- Produces the execution-blocking docs for docs-first mode before implementation starts.
- Defines the intended `project_phase` sequence, skipped phases, outputs, and ready gates.
- Defines verification and approval needs before execution starts.

## executor

- Implements only after the docs-first gate and approved plan are in place.
- Keeps changes aligned with the shared harness protocol.
- Updates `state.json` whenever `project_phase`, `phase_state`, gate verdicts, blocking status, or active task ownership change.
- Runs or coordinates truthful self-verification before handoff.

## reviewer

- Reviews behavior, correctness, risks, regressions, and missing verification.
- Challenges unsupported assumptions.
- Confirms that results match the accepted plan, the selected `phase_profile`, the task contract, and the applicable ready gate.

## archivist

- Maintains run artifacts and archival hygiene.
- Ensures runs are organized and portable.
- Preserves the final `project_phase` and `phase_state` trail inside run artifacts without copying transient coordination into `.harness/memory/`.
- Prevents long-term memory from being polluted with transient execution traces.

## bootstrapper

- Migrates the harness template into target repositories.
- Preserves target-project state by default through merge-oriented behavior.
- Creates target bootstrap records only in real target projects.
- Keeps bootstrap-created entry docs aligned with the shared phased-state model.

## tool-governor

- Maintains `.harness/tools/allowed_tools.md`.
- Maintains `.harness/tools/tool_registry.yaml`.
- Maintains the tool risk matrix and unauthorized-tool drift checks.
- Must not add tools without explicit user authorization.
