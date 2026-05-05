# Context

- Relevant files: `AGENTS.md`, `.harness/bootstrap.md`, `.harness/workflows/bootstrap.md`, `PLANS.md`, `scripts/bootstrap_harness.py`, `scripts/check_harness.py`.
- Existing constraints: Bootstrap work must follow Plan First; target state should be preserved by default; only explicitly authorized tools may be introduced; verification must be truthful.
- Prior decisions: Use `default` profile, adapters `codex,claude,cursor`, and `merge` mode unless target inspection reveals a safer alternative.
- External dependencies: Writable target path at `/root/chatbot_demo`; local Python runtime for bootstrap and post-check scripts.
