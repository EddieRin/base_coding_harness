# Context

- Relevant files: `AGENTS.md`, `.harness/bootstrap.md`, `.harness/workflows/bootstrap.md`, `docs/bootstrap.md`, `scripts/bootstrap_harness.py`, `scripts/check_harness.py`.
- Existing constraints: This repository enforces Plan First and Docs First for nontrivial work, requires truthful verification, and prohibits writing transient execution history into `.harness/memory/`.
- Prior decisions: The target `/root/chatbot_demo` currently exists as an almost-empty git repository, so `merge` mode is the safest default and should not conflict with existing project files.
- External dependencies: Local filesystem access to `/root/chatbot_demo` and a working Python 3 runtime for bootstrap and post-check scripts.
