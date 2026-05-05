# Objective

- Run ID: `phase-state-machine-upgrade`
- Request summary: Replace the template's fixed global task lifecycle with a three-layer model composed of `project_phase`, `phase_state`, and `gate`, while preserving the existing lifecycle concepts as stage-internal behavior instead of deleting them.
- Desired outcome: The harness docs, schemas, templates, and scripts describe and enforce phase-aware execution, profile-driven stage selection, and per-phase ready gates for different task types.
- Non-goals: Do not write current execution history into `.harness/memory/`, do not authorize new tools, and do not collapse the new design back into a single mandatory global chain.
