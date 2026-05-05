# Acceptance Criteria

- Criterion 1: `/root/chatbot_demo` contains the expected top-level harness files and directories after bootstrap.
- Criterion 2: Existing target files are preserved unless merge helpers intentionally append harness blocks.
- Criterion 3: No source-side transient run artifacts are copied into `/root/chatbot_demo/.harness/runs/`.
- Required checks: Dry-run summary review; real bootstrap completion; `python scripts/check_harness.py` in `/root/chatbot_demo`.
