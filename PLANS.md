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
- `assumptions`
- `constraints`
- `steps`
- `verification`
- `risks`
- `approvals_required`
- `status`

## Plan Review

- The planner writes the initial plan.
- The executor works only from an accepted plan unless the task is truly trivial.
- The reviewer checks that the plan covers verification and failure handling.
- Significant scope changes require a plan update before continuing.

## Special Cases

- Tool integration changes must explain why the requested tool is authorized and how the adapter references stay aligned with `.harness/tools/allowed_tools.md`.
- Bootstrap changes must define migration impact, merge behavior, verification, and target-project compatibility.

