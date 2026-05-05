# Bootstrap Execution

- Dry-run command: `python3 scripts/bootstrap_harness.py --target /root/chatbot_demo --profile default --adapters codex,claude,cursor --mode merge --dry-run`
- Dry-run result: Passed. Summary reported `155` copied files, `2` rendered merges for target entry docs, and no skipped, overwritten, backed-up, or missing files.
- Real bootstrap command: `python3 scripts/bootstrap_harness.py --target /root/chatbot_demo --profile default --adapters codex,claude,cursor --mode merge`
- Real bootstrap result: Passed. Summary reported `156` copied files, including target `.harness/bootstrap_record.json`, plus `2` rendered merges for target entry docs.
- Post-bootstrap note: The target repository now contains the full harness scaffold and shows the expected untracked files in `git status --short`.
