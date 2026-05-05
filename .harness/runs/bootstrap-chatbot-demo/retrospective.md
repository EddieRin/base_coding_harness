# Retrospective

- What worked:
  - Running a dry-run before the real bootstrap surfaced selection and idempotence issues early.
  - Using `merge` mode preserved the existing partial target bootstrap while completing the missing top-level structure.
- What failed:
  - The original bootstrap flow was not safe against active source run artifacts.
  - The original validator conflated template repositories and bootstrapped target repositories.
- Durable lessons:
  - Bootstrap tooling in a self-hosted harness template must explicitly exclude transient run state from copied artifacts.
  - Post-bootstrap validation must distinguish template-only invariants from target-project invariants.
- Follow-up actions:
  - None required for this task; the fixes were applied directly.
