# Acceptance Criteria

- Criterion 1: `python3 scripts/bootstrap_harness.py --target /root/chatbot_demo --profile default --adapters codex,claude,cursor --mode merge --dry-run` completes successfully and reports only expected bootstrap actions.
- Criterion 2: The real bootstrap creates the expected harness structure in `/root/chatbot_demo`, including target-scoped `AGENTS.md` and `README.md`, `.harness/`, `docs/`, `templates/`, `scripts/`, and adapter directories.
- Criterion 3: The target repository contains `.harness/bootstrap_record.json` after the real bootstrap.
- Criterion 4: `python3 scripts/check_harness.py` passes when run inside `/root/chatbot_demo`.
- Required checks: `python3 scripts/check_docs_first.py --name bootstrap-chatbot-demo-20260503`; the dry-run bootstrap command; the real bootstrap command; `python3 scripts/check_harness.py` in `/root/chatbot_demo`.
