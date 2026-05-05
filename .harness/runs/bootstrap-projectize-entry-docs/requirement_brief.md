# Requirement Brief

- Functional requirements: Render target-scoped entry docs during bootstrap; update `/root/chatbot_demo` to use the new rendering; keep the shared read order and protocol links intact.
- Safety requirements: Do not clobber customized target docs unless they still match the generic template content; keep bootstrap idempotent.
- Tool constraints: Stay within the repository's existing harness/tool policy.
- Bootstrap constraints: Preserve merge semantics while allowing safe rewrite of copied generic entry docs.
