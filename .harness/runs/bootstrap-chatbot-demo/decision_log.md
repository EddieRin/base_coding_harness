# Run Decision Log

- Date: 2026-04-29
- Decision: Use `default` profile with adapters `codex,claude,cursor` and `merge` mode for `/root/chatbot_demo`.
- Reason: The target already contains partial harness files, so non-destructive synchronization is safer than overwrite.
- Impact: Missing harness files will be added while pre-existing target files remain intact.

- Date: 2026-04-29
- Decision: Exclude source-side `.harness/runs/*` and `.harness/bootstrap_record.json` from bootstrap file selection.
- Reason: Dry-run showed the template's active run artifacts would otherwise be copied into the target project.
- Impact: Target bootstrap stays free of transient source execution history.

- Date: 2026-04-29
- Decision: Allow `check_harness.py` to accept `.harness/bootstrap_record.json` when the current repository matches the record's `target` path.
- Reason: A bootstrapped target project legitimately owns this record, but the previous validator treated every repository as the template.
- Impact: Target-side post-bootstrap checks now succeed without weakening the template repository rule.

- Date: 2026-04-29
- Decision: Make `Makefile` bootstrap idempotent by marking the template file and skipping re-merge when the destination already matches the template.
- Reason: Re-running bootstrap appended duplicate harness targets to targets that had received a copied template `Makefile`.
- Impact: Repeated bootstrap runs no longer duplicate `Makefile` targets.
