# Verification Report

- Checks run:
  - `python scripts/bootstrap_harness.py --target /root/chatbot_demo --profile default --adapters codex,claude,cursor --mode merge --dry-run`
  - `python scripts/bootstrap_harness.py --target /root/chatbot_demo --profile default --adapters codex,claude,cursor --mode merge`
  - `python scripts/check_harness.py` in `/root/base_coding_harness`
  - `python scripts/check_harness.py` in `/root/chatbot_demo`
  - Final `--dry-run` idempotence check after the managed-marker migration
- Results:
  - `/root/chatbot_demo/AGENTS.md` now starts with `# Project Agent Entry Point` and describes `chatbot_demo` as the repository.
  - `/root/chatbot_demo/README.md` now describes `chatbot_demo` as a project using the Coding Harness rather than as the template repository.
  - Both files now include a hidden bootstrap-managed marker that allows safe future refreshes.
  - Final dry-run result was `copied: 0`, `merged: 0`.
  - Both repositories passed `python scripts/check_harness.py`.
- Failures:
  - A rendered README command block initially collapsed a multiline command into one line because backslashes were not escaped in the Python string literal.
  - The first target-doc rendering approach could not refresh already rendered scaffold files.
  - Both issues were corrected before final verification.
- Follow-up:
  - None required for this task.
