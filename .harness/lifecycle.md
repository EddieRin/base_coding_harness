# Lifecycle

## Core Lifecycle

1. `INTAKE`
   Clarify the request, constraints, success criteria, and required approvals.
2. `CONTEXT_GATHERING`
   Read the relevant repository files, schemas, and adapter instructions.
3. `PLANNING`
   Write or update the plan when required by `PLANS.md`.
4. `PLAN_REVIEW`
   Confirm the plan is actionable, testable, and consistent with tool policy.
5. `EXECUTION`
   Make the required changes in the repository.
6. `SELF_VERIFICATION`
   Run checks and record truthful outcomes in the current run artifacts.
7. `REVIEW`
   Perform code, behavior, and risk review.
8. `FIX_ITERATION`
   Resolve defects found during verification or review.
9. `RETROSPECTIVE`
   Capture reusable lessons in the run artifacts or future project memory, not in this template's current build history.
10. `ARCHIVE`
    Archive the completed run when appropriate.

## Bootstrap Lifecycle

1. `BOOTSTRAP_INTAKE`
2. `BOOTSTRAP_SCOPE`
3. `BOOTSTRAP_PLAN`
4. `BOOTSTRAP_COPY_OR_MERGE`
5. `BOOTSTRAP_POST_CHECK`
6. `BOOTSTRAP_RECORD`
7. `BOOTSTRAP_HANDOFF`

`BOOTSTRAP_RECORD` is created only in target projects after a real bootstrap, never as part of constructing this template repository.

## Tool Integration Lifecycle

1. `TOOL_AUTH_REQUEST`
2. `TOOL_SCOPE_REVIEW`
3. `TOOL_PLAN`
4. `TOOL_REGISTRY_UPDATE`
5. `TOOL_ADAPTER_SYNC`
6. `TOOL_VERIFICATION`
7. `TOOL_APPROVAL_CLOSE`

If a tool is not explicitly authorized by the user, the lifecycle stops before any registry or adapter change.

