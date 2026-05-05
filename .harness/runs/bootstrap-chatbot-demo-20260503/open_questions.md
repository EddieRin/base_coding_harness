# Open Questions

- Question: Should the bootstrap use replacement allowed-tool manifests?
- Impact: If replacement manifests existed, they would override the template defaults in the target.
- Blocking: No. The user did not supply replacement manifests, so this run will inherit the template defaults.
