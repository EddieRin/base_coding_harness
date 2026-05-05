# Documentation First

Nontrivial implementation must be preceded by explicit run documentation. In this harness, `objective.md`, `requirement_brief.md`, `acceptance_criteria.md`, and `plan.json` are not optional notes; they are execution-blocking artifacts.

The docs-first rule becomes real only when the harness can refuse execution without those artifacts. That is why this repository couples the principle to:

- the phase-internal `READY_GATE` state
- the selected `phase_profile` and its required ready gates
- script-level checks that block execution-ready `phase_state` transitions until the docs-first gate passes
