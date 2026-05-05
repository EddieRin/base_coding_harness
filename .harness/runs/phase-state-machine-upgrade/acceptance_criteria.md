# Acceptance Criteria

- Criterion 1: The repository contains the new three-layer state-machine documentation, phase-profile files, updated schemas, updated templates, and updated initialization/check scripts requested by the user.
- Criterion 2: The updated harness clearly distinguishes `project_phase` from `phase_state`, requires the appropriate ready gate before phase advancement, and allows profile-driven phase skipping without reintroducing a fixed single global chain.
- Required checks: `python scripts/check_harness.py` and `make check`, or `make check-harness` only if `make check` is unavailable.
