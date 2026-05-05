# Retrospective

- What worked: Converting the design docs, JSON templates, and validation scripts together prevented schema drift and let the docs-first gate remain truthful.
- What failed: Leaving bootstrap-rendered entry-doc text unchanged would have preserved the old lifecycle externally, so bootstrap-facing strings also needed migration.
- Durable lessons: When the harness changes a core coordination primitive, update the human-facing protocol, the generated templates, and the enforcement scripts in the same pass.
- Follow-up actions: If future work adds profile-aware automation beyond initialization and validation, extend it from `.harness/phase_profiles/` instead of reintroducing hard-coded global chains.
