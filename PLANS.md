# Planning Rules

Plan files are mandatory for:

- Multi-step tasks that touch multiple directories or multiple roles.
- Tasks with unclear requirements or open design choices.
- Tool integration changes.
- Bootstrap logic changes.
- Any task with nontrivial verification or rollback concerns.

## Plan Location

Store run plans in `.harness/runs/<run_id>/plan.json`.

Supporting notes may live beside the plan in:

- `.harness/runs/<run_id>/objective.md`
- `.harness/runs/<run_id>/context.md`
- `.harness/runs/<run_id>/open_questions.md`
- `.harness/runs/<run_id>/decision_log.md`

## Required Plan Fields

Each plan should define at least:

- `run_id`
- `title`
- `goal`
- `selected_phase_profile`
- `current_project_phase`
- `phase_outputs`
- `ready_gates`
- `skipped_phases`
- `skip_reason`
- `assumptions`
- `constraints`
- `steps`
- `verification_plan`
- `verification`
- `risks`
- `approvals_required`
- `status`

`selected_phase_profile` should match the run's `active_phase_profile` unless a pending plan revision explicitly says otherwise.

`phase_outputs` should describe what the current and upcoming `project_phase` values must produce.

`ready_gates` should list the named gates that must pass before the next `project_phase` transition.

`skipped_phases` and `skip_reason` should make every intentional phase omission explicit. Use empty lists when nothing is skipped.

Recommended `status` values:

- `draft`
- `in_review`
- `approved`
- `in_progress`
- `completed`

## Plan Review

- The planner writes the initial plan.
- The executor works only from an accepted plan unless the task is truly trivial.
- The reviewer checks that the plan covers verification, failure handling, ready gates, and phase-profile fit.
- Significant scope changes require a plan update before continuing.
- A run must not enter execution-ready `phase_state` values until `objective.md`, `requirement_brief.md`, `acceptance_criteria.md`, and `plan.json` are complete and the plan status is at least `approved`.

## Special Cases

- Tool integration changes must explain why the requested tool is authorized and how the adapter references stay aligned with `.harness/tools/allowed_tools.md`.
- Bootstrap changes must define migration impact, merge behavior, verification, and target-project compatibility.
- Phase-heavy tasks should name the chosen `phase_profile` directly and explain any phase trimming that deviates from the profile default.
