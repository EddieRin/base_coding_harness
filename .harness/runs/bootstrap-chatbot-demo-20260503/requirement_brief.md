# Requirement Brief

- Functional requirements: Run a dry-run preview, run the real bootstrap into `/root/chatbot_demo`, render target entry docs, create target `.harness/bootstrap_record.json`, and keep the target ready for normal harness usage.
- Safety requirements: Use non-destructive `merge` mode, preserve any pre-existing target files, avoid copying transient source-side run artifacts, and report verification truthfully.
- Tool constraints: Do not add or recommend unauthorized tools, do not change the shared allowed-tool manifests beyond the template defaults, and keep `agent-browser` CLI-only if inherited.
- Bootstrap constraints: Use bootstrap profile `default`, include adapters `codex,claude,cursor`, and keep post-bootstrap checks enabled unless a real blocker appears.
