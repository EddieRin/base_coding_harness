# Requirement Brief

- Functional requirements: Add a project-phase state machine, keep lifecycle states as reusable phase-internal states, add named ready gates, introduce phase profiles for task-type-specific flows, and update all requested docs/templates/scripts to use the new model.
- Safety requirements: Preserve truthful validation behavior, keep phase skipping explicit and profile-based, and avoid breaking the docs-first gate by leaving validation scripts unaware of the new state shape.
- Tool constraints: Follow `.harness/tools/allowed_tools.md`; do not integrate or recommend unauthorized tools; use only repository-local edits and checks needed for this migration.
- Bootstrap constraints: Keep bootstrap guidance aligned with the shared harness model without creating template bootstrap records or transient memory entries.
