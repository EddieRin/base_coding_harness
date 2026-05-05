# Requirement Brief

- Functional requirements: Bootstrap the full harness template into `/root/chatbot_demo`; preserve existing target content where possible; run post-bootstrap checks.
- Safety requirements: Avoid destructive overwrite behavior; do not fabricate verification; do not copy transient source execution artifacts into the target project.
- Tool constraints: Stay within the repository's shared harness flow and existing authorized template tool policy.
- Bootstrap constraints: Use `scripts/bootstrap_harness.py`; target-side `.harness/bootstrap_record.json` is allowed, template-side record is not.
