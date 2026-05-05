# Phased State Machine

The harness uses a three-layer state model so it can represent different kinds of work without forcing every task through one rigid global chain.

## Why Three Layers

- `project_phase` models the macro stage of the task, such as `REQUIREMENTS`, `TECH_DESIGN`, or `VERIFICATION`.
- `phase_state` models the reusable lifecycle inside the active phase, such as `PLANNING`, `EXECUTION`, or `REVIEW`.
- `gate` models the explicit checkpoint that must pass before the run may leave the current phase.

This split keeps the old lifecycle concepts, but moves them into the inside of a phase instead of treating them as the only allowed end-to-end project sequence.

## `project_phase`

`project_phase` defines where the task is in the overall project flow.

- `REQUIREMENTS`: clarify goals, constraints, acceptance criteria, and phase selection.
- `PROTOTYPE_DESIGN`: create UX, flow, or interaction prototypes before implementation.
- `TECH_DESIGN`: define technical design, architecture, contracts, migration notes, and implementation structure.
- `DEVELOPMENT`: implement the main change set.
- `INTEGRATION`: connect the work with neighboring systems, modules, environments, or release surfaces.
- `VERIFICATION`: run checks, validate behavior, and gather evidence.
- `DELIVERY`: prepare handoff, release notes, packaging, or downstream consumption assets.
- `RETROSPECTIVE`: capture reusable lessons after delivery-level work is done.
- `ARCHIVE`: close and preserve the run.

## `phase_state`

`phase_state` defines the current lifecycle position inside the active `project_phase`.

- `INTAKE`: define the current phase scope.
- `CONTEXT_GATHERING`: collect inputs for the phase.
- `PLANNING`: plan the phase outputs and verification.
- `PLAN_REVIEW`: confirm the plan is actionable and complete.
- `EXECUTION`: create the required outputs for the phase.
- `SELF_VERIFICATION`: run direct checks on the phase outputs.
- `REVIEW`: perform correctness and risk review.
- `FIX_ITERATION`: rework after failed checks or review findings.
- `READY_GATE`: evaluate the current phase's ready gate.
- `DONE`: mark the phase complete and prepare phase advancement.
- `BLOCKED`: record that work is paused by an external blocker or unresolved dependency.

The reusable happy-path lifecycle is defined in `.harness/lifecycle.md`.

## `gate`

`gate` names the phase exit checkpoint:

| Project phase | Gate |
| --- | --- |
| `REQUIREMENTS` | `REQUIREMENTS_READY_GATE` |
| `PROTOTYPE_DESIGN` | `PROTOTYPE_READY_GATE` |
| `TECH_DESIGN` | `TECH_DESIGN_READY_GATE` |
| `DEVELOPMENT` | `DEVELOPMENT_READY_GATE` |
| `INTEGRATION` | `INTEGRATION_READY_GATE` |
| `VERIFICATION` | `VERIFICATION_READY_GATE` |
| `DELIVERY` | `DELIVERY_READY_GATE` |

`RETROSPECTIVE` and `ARCHIVE` are closeout phases and do not have separate named ready gates in the shared schema.

## Phase Transition Rules

1. Start with a selected `phase_profile`.
2. Enter the first `project_phase` listed by that profile, usually `REQUIREMENTS`.
3. Move through the needed `phase_state` values inside the current phase.
4. Before leaving any gated phase, enter `READY_GATE` and evaluate the matching named gate.
5. If the gate passes, record `last_gate` and `last_verdict: passed`, then advance to the next `project_phase`.
6. If the gate fails, record `last_verdict: failed`, increment `retry_count`, and return to `FIX_ITERATION` or an earlier corrective state within the same phase.
7. When a closeout phase completes, move to `ARCHIVE` and finish with `phase_state: DONE`.

## Phase Trimming Rules

- The harness does not force every task through every `project_phase`.
- Phase trimming happens through the selected `phase_profile`, not through undocumented ad hoc shortcuts.
- Skipped phases must be declared in `plan.json` with `skipped_phases` and `skip_reason`.
- Skipping a phase never grants permission to skip the gates that still exist in the selected profile.

Examples:

- A pure backend bugfix can use `bugfix` and skip `PROTOTYPE_DESIGN`.
- A UI page redesign often uses `ui_feature`, which includes `PROTOTYPE_DESIGN` and `INTEGRATION`.
- A docs-only task can use `docs_only` and move from `REQUIREMENTS` to `DEVELOPMENT` to `VERIFICATION` to `ARCHIVE`.

## Choosing a `phase_profile`

Pick the smallest profile that honestly matches the task:

- `default`: general repository work with requirements, tech design, development, verification, retrospective, and archive.
- `ui_feature`: interface-heavy work that benefits from prototype and integration phases.
- `backend_feature`: service or backend feature work that usually needs technical design and integration but not UI prototyping.
- `bugfix`: targeted defect work with compressed phase coverage.
- `docs_only`: documentation changes with no separate prototype or delivery stage.
- `llm_data_task`: prompt, dataset, eval, or LLM/data-pipeline work that still needs design, verification, and delivery assets.

If no specialized profile fits, use `default` and explain any trimmed phases in the plan.

## Handling `BLOCKED`

- Any `project_phase` may enter `phase_state: BLOCKED`.
- Set `blocked: true` and record a non-empty `block_reason`.
- Clear `blocked` only after the blocker is resolved and the run is moved back to a concrete working `phase_state`.
- A blocked run should not silently advance its phase or gate.

## Handling `FIX_ITERATION`

- `FIX_ITERATION` is local to the current `project_phase`.
- Use it after failed verification, failed review, or failed gate evaluation.
- Increment `retry_count` when re-entering the same phase after a failed gate or failed corrective pass.
- Return to `SELF_VERIFICATION`, `REVIEW`, or `READY_GATE` only after the corrective work is complete.

## Entering `ARCHIVE`

- `ARCHIVE` is the terminal `project_phase`.
- Enter it only after the selected profile's required phases are complete and any closeout artifacts are written.
- The usual terminal state is `project_phase: ARCHIVE` with `phase_state: DONE`.
- Archival closeout belongs in the run directory, not in `.harness/memory/`.

## Avoiding Rigidity

- `project_phase` gives structure without forcing a universal chain.
- `phase_state` preserves familiar execution discipline inside each phase.
- `phase_profile` keeps the default workflow honest while allowing task-specific phase sets.
- Gates stay explicit so trimming phases does not weaken verification or review discipline.
