# Phase Profiles

Phase profiles define the allowed `project_phase` sequence for a task type.

Each profile file must describe:

- the task types it applies to
- the ordered `phase_list`
- each phase's `required_outputs`
- each phase's `ready_gate`
- each phase's `skip_conditions`
- each phase's `pass_criteria`

Selection rules:

- Choose the smallest honest profile that matches the work.
- Record the selected profile in both `plan.json` as `selected_phase_profile` and `state.json` as `active_phase_profile`.
- If a profile omits a phase, that omission is structural and does not need a separate one-off exception.
- If a task trims a phase that normally exists in the selected profile, document the trim in `skipped_phases` and `skip_reason`.
- Never skip a ready gate that still exists in the selected profile.

Available profiles:

- `default`
- `ui_feature`
- `backend_feature`
- `bugfix`
- `docs_only`
- `llm_data_task`
