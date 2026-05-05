# Retrospective

- What worked:
  - Limiting projectization to the two top-level entry docs fixed the user-facing confusion without destabilizing the shared protocol layer.
  - Dry-run plus direct file inspection exposed both the missing projectization and the later refresh edge case.
- What failed:
  - The first rendering pass did not provide a durable way to identify bootstrap-managed target docs for later refreshes.
  - A multiline shell example in the rendered README lost its formatting because of Python string escaping.
- Durable lessons:
  - Bootstrap-generated scaffolding that is meant to evolve over time needs an explicit ownership marker.
  - For rendered Markdown examples, verify the literal file output rather than trusting the source string visually.
- Follow-up actions:
  - None required; the bootstrap path is now projectized and idempotent for the target entry docs.
