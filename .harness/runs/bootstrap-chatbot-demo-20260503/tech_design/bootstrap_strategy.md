# Bootstrap Strategy

- Target: `/root/chatbot_demo`
- Bootstrap profile: `default`
- Adapters: `codex,claude,cursor`
- File mode: `merge`
- Entry doc behavior: Let `scripts/bootstrap_harness.py` render target-specific `AGENTS.md` and `README.md`.
- Tool manifest behavior: Inherit the template defaults because the user did not supply replacement manifests.
- Verification approach: Review the dry-run summary, run the real bootstrap, and require a passing `python3 scripts/check_harness.py` in the target.
- Safety rationale: The target is nearly empty, so `merge` mode keeps the run non-destructive while still producing a complete harness install.
