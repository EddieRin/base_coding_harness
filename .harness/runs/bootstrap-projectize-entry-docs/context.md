# Context

- Relevant files: `AGENTS.md`, `README.md`, `scripts/bootstrap_harness.py`, `docs/bootstrap.md`, `.harness/bootstrap.md`, `/root/chatbot_demo/AGENTS.md`, `/root/chatbot_demo/README.md`.
- Existing constraints: Bootstrap remains merge-oriented and non-destructive; user-customized target files should be preserved; verification must be truthful.
- Prior decisions: The bootstrap flow already excludes transient run artifacts and writes a target bootstrap record; `/root/chatbot_demo` is an existing bootstrapped target.
- External dependencies: Local Python runtime and writable access to `/root/chatbot_demo`.
