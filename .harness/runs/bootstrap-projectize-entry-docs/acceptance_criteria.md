# Acceptance Criteria

- Criterion 1: Fresh or generic copied target `AGENTS.md` is rewritten to describe the target project rather than the template repository.
- Criterion 2: Target `README.md` is also rendered as a project-scoped repository overview when it still matches the generic template content.
- Criterion 3: Already customized target docs are preserved in merge mode.
- Required checks: `python scripts/check_harness.py` in both repositories; bootstrap dry-run or real run shows expected rendering behavior; inspect `/root/chatbot_demo/AGENTS.md`.
