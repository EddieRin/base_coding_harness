# Run Decision Log

- Date: 2026-05-03
- Decision: Use bootstrap profile `default`, adapters `codex,claude,cursor`, and file mode `merge`.
- Reason: The target is nearly empty, the default bootstrap profile already includes the full reusable harness surface needed here, and merge mode preserves safety if target files appear during the run.
- Impact: The target should receive the shared harness structure without destructive replacement, and post-bootstrap validation can run directly in the target repository.
