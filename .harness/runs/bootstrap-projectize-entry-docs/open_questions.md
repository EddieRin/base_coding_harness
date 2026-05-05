# Open Questions

- Question: Which top-level files should become target-scoped during bootstrap?
- Impact: Over-projectizing shared docs could create churn; under-projectizing keeps confusing template language in target repos.
- Blocking: No. Current scope will projectize `AGENTS.md` and `README.md`, the two user-facing entry docs.
