# Verification Report

- Checks run:
  - `python scripts/bootstrap_harness.py --target /root/chatbot_demo --profile default --adapters codex,claude,cursor --mode merge --dry-run`
  - `python scripts/check_harness.py` in `/root/base_coding_harness`
  - `python scripts/check_harness.py` in `/root/chatbot_demo`
  - `python scripts/bootstrap_harness.py --target /root/chatbot_demo --profile default --adapters codex,claude,cursor --mode merge`
  - Final idempotence check with the same `--dry-run` command
- Results:
  - Dry-run after script fixes no longer copied `.harness/runs/bootstrap-chatbot-demo/` into the target.
  - `/root/chatbot_demo` passed `scripts/check_harness.py`.
  - Final dry-run result was `copied: 0`, `merged: 0`, confirming idempotence.
  - Final target bootstrap record exists at `/root/chatbot_demo/.harness/bootstrap_record.json`.
- Failures:
  - The first real bootstrap exposed two harness defects: target-side `bootstrap_record.json` caused a false validation failure, and repeated bootstrap appended duplicate `Makefile` targets.
  - Both defects were fixed in the template and corrected in the target project before final verification.
- Follow-up:
  - None required for the requested bootstrap task.
