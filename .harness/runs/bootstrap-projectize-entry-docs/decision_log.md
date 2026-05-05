# Run Decision Log

- Date: 2026-04-29
- Decision: Projectize `AGENTS.md` and `README.md` during bootstrap, but leave protocol-layer docs unchanged.
- Reason: These two files are the target repository's primary human/agent entry points and currently read like the template repository.
- Impact: Bootstrapped projects get clearer top-level guidance without rewriting the shared harness internals.

- Date: 2026-04-29
- Decision: Rewrite target entry docs only when they are freshly copied from the template, still equal to template text, or still look like bootstrap-managed scaffold output.
- Reason: Merge mode should preserve project-owned docs while still allowing harmless upgrades of generated scaffolding.
- Impact: `/root/chatbot_demo` could be migrated safely without broad overwrite semantics.

- Date: 2026-04-29
- Decision: Add a hidden managed marker to rendered target `AGENTS.md` and `README.md`.
- Reason: Future bootstrap runs need a reliable way to refresh generated entry docs while giving projects an explicit opt-out path.
- Impact: Rerunning bootstrap is now idempotent and can keep bootstrap-managed entry docs current.
