# Open Questions

- Question: Should the current template bootstrap copy source-side run artifacts into target projects?
- Impact: If yes, the target project is polluted with transient execution history from the template operator.
- Blocking: Yes. Resolved by patching bootstrap selection before the real bootstrap.
