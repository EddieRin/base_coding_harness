# Lifecycle

## Phase-Internal Lifecycle

This lifecycle defines `phase_state`. It is not the global project flow. It runs inside the current `project_phase`.

`INTAKE -> CONTEXT_GATHERING -> PLANNING -> PLAN_REVIEW -> EXECUTION -> SELF_VERIFICATION -> REVIEW -> FIX_ITERATION -> READY_GATE -> DONE`

1. `INTAKE`
   Clarify the scope, constraints, desired outputs, and approvals for the current `project_phase`.
2. `CONTEXT_GATHERING`
   Read the relevant repository files, existing run artifacts, schemas, and adapter instructions for the current phase.
3. `PLANNING`
   Write or refine the run plan for the current phase when required by `PLANS.md`.
4. `PLAN_REVIEW`
   Confirm the phase plan is actionable, testable, profile-consistent, and compliant with tool policy.
5. `EXECUTION`
   Produce the outputs required for the current phase.
6. `SELF_VERIFICATION`
   Run truthful checks against the outputs created in the current phase.
7. `REVIEW`
   Review correctness, risks, regressions, and phase completeness.
8. `FIX_ITERATION`
   Rework the current phase after review, verification, or gate failures.
9. `READY_GATE`
   Evaluate the named gate for the current `project_phase`. A passing verdict is required before advancing to the next phase.
10. `DONE`
    Mark the current `project_phase` as complete and prepare the transition to the next `project_phase` or to `ARCHIVE`.

## Usage Rules

- The phase-internal lifecycle is reusable and may run in `REQUIREMENTS`, `PROTOTYPE_DESIGN`, `TECH_DESIGN`, `DEVELOPMENT`, `INTEGRATION`, `VERIFICATION`, `DELIVERY`, `RETROSPECTIVE`, or `ARCHIVE`.
- Lightweight phases may skip `CONTEXT_GATHERING`, `PLAN_REVIEW`, `SELF_VERIFICATION`, or `REVIEW` when the selected `phase_profile` explicitly allows that compression.
- Every phase that maps to a named ready gate must reach `READY_GATE` before moving to the next `project_phase`.
- When a gate fails, the run should usually move to `FIX_ITERATION`, increment `retry_count`, and attempt the same `project_phase` again.
- `BLOCKED` is a valid `phase_state` in `state.json`, but it is not part of the happy-path lifecycle. Use it whenever progress stops on an external dependency, unresolved decision, missing approval, or failed prerequisite.

## Specialized Flows

Bootstrap and tool-governance workflows may add domain-specific checklists, but when they use standard run artifacts they should still map work onto the shared `project_phase`, `phase_state`, and `gate` model described in `.harness/state_machine.md`.
