# Verification Report

- Checks run: `python3 scripts/check_docs_first.py --name bootstrap-chatbot-demo-20260503`; dry-run bootstrap command for `/root/chatbot_demo`; real bootstrap command for `/root/chatbot_demo`; built-in bootstrap post-check `python3 scripts/check_harness.py`; explicit `python3 scripts/check_harness.py` in `/root/chatbot_demo`.
- Results: All checks passed. The target contains rendered `AGENTS.md`, rendered `README.md`, and `.harness/bootstrap_record.json` with `profile=default`, `adapters=[codex, claude, cursor]`, and `mode=merge`.
- Failures: None.
- Follow-up: Review the newly created files in `/root/chatbot_demo` and commit them there when ready.
