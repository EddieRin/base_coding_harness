# Unified Task Protocol

This file defines the shared execution contract for every coding CLI agent that works in a harnessed repository.

## Goals

- Make work legible across agents and sessions.
- Separate tool-agnostic coordination from tool-specific adapters.
- Preserve truthful verification and explicit tool authorization.
- Keep reusable context in-repo without polluting the template with transient execution history.

## Roles

The harness recognizes these roles:

- `planner`
- `executor`
- `reviewer`
- `archivist`
- `bootstrapper`
- `tool-governor`

Role definitions live in `.harness/roles.md`.

## State Machine

The shared task state follows the lifecycle in `.harness/lifecycle.md`:

`INTAKE -> CONTEXT_GATHERING -> PLANNING -> PLAN_REVIEW -> EXECUTION -> SELF_VERIFICATION -> REVIEW -> FIX_ITERATION -> RETROSPECTIVE -> ARCHIVE`

Bootstrap and tool-integration flows extend the same pattern with their own review gates.

## Run Structure

Every nontrivial task run should use:

`.harness/runs/<run_id>/`

Expected artifacts come from `templates/run/` and typically include:

- `objective.md`
- `context.md`
- `requirement_brief.md`
- `acceptance_criteria.md`
- `open_questions.md`
- `decision_log.md`
- `plan.json`
- `task_queue.json`
- `state.json`
- `verification_report.md`
- `review_report.md`
- `retrospective.md`

## Verification

- Verification must be real, reproducible, and reported truthfully.
- Agents must not claim to have run checks that were not actually run.
- Completion requires the repository checks defined by the task, the harness, or both.

## Bootstrap Requirements

- Bootstrap logic must preserve existing target-project work by default.
- Bootstrap into a target project may create `.harness/bootstrap_record.json`.
- The template repository itself must not create a real bootstrap record during template construction.
- Bootstrap rules live in `.harness/bootstrap.md` and `scripts/bootstrap_harness.py`.

## Tool Authorization

- `.harness/tools/allowed_tools.md` is the only source of truth for allowed tools.
- `.harness/tools/tool_registry.yaml` is the structured registry for the same allowed set.
- Unauthorized tools are prohibited by default.
- Adapters must reference the shared tool policy instead of maintaining separate tool allowlists.

## Memory Boundaries

- `.harness/memory/` stores stable, reusable project knowledge in real projects.
- This template repository stores only templates, field descriptions, and clearly marked examples.
- Do not store transient commands, temporary paths, environment snapshots, or one-off execution logs in memory files.

