# Documentation Index

## Principles

- [Harness Engineering](principles/harness_engineering.md)
- [Agent Legibility](principles/agent_legibility.md)
- [Documentation First](principles/documentation_first.md)
- [Repo as Memory](principles/repo_as_memory.md)
- [Verification First](principles/verification_first.md)
- [Tool-Agnostic Design](principles/tool_agnostic_design.md)
- [Explicit Tool Authorization](principles/explicit_tool_authorization.md)

## Workflows

- [Harness Workflows](../.harness/workflows/intake.md)
- [Planning](../.harness/workflows/planning.md)
- [Execution](../.harness/workflows/execution.md)
- [Verification](../.harness/workflows/verification.md)
- [Review](../.harness/workflows/review.md)
- [Retrospective](../.harness/workflows/retrospective.md)
- [Bootstrap](../.harness/workflows/bootstrap.md)

## State Machine

- [State Machine Overview](../.harness/state_machine.md)
- [Phase Profiles](../.harness/phase_profiles/README.md)
- [Default Profile](../.harness/phase_profiles/default.yaml)
- [UI Feature Profile](../.harness/phase_profiles/ui_feature.yaml)
- [Backend Feature Profile](../.harness/phase_profiles/backend_feature.yaml)
- [Bugfix Profile](../.harness/phase_profiles/bugfix.yaml)
- [Docs Only Profile](../.harness/phase_profiles/docs_only.yaml)
- [LLM Data Task Profile](../.harness/phase_profiles/llm_data_task.yaml)

## Memory Templates

- [Memory Overview](../.harness/memory/README.md)
- [Project Facts](../.harness/memory/project_facts.md)
- [Decision Log](../.harness/memory/decision_log.md)
- [Failure Patterns](../.harness/memory/failure_patterns.md)
- [Lessons Learned](../.harness/memory/lessons_learned.md)

## Tools

- [Tool Integration](tool_integration.md)
- [Allowed Tools](../.harness/tools/allowed_tools.md)
- [Tool Policy](../.harness/tools/tool_policy.md)
- [Tool Usage Protocol](../.harness/tools/tool_usage_protocol.md)

## Templates

- [Run Templates](../templates/run/objective.md)
- [Doc Templates](../templates/docs/exec_plan.template.md)
- [Bootstrap Templates](../templates/bootstrap/bootstrap_config.example.yaml)
- [Tool Templates](../templates/tools/allowed_tools.template.md)

## Checklists

- [Intake Checklist](checklists/intake_checklist.md)
- [Plan Review Checklist](checklists/plan_review_checklist.md)
- [Execution Checklist](checklists/execution_checklist.md)
- [Verification Checklist](checklists/verification_checklist.md)
- [Code Review Checklist](checklists/code_review_checklist.md)
- [Done Definition](checklists/done_definition.md)
- [Bootstrap Checklist](checklists/bootstrap_checklist.md)
- [Tool Integration Checklist](checklists/tool_integration_checklist.md)

## Prompts

- [Universal Task Prompt](prompts/universal_task_prompt.md)
- [Universal Review Prompt](prompts/universal_review_prompt.md)
- [Universal Retrospective Prompt](prompts/universal_retrospective_prompt.md)
- [Migrate Existing Project Prompt](prompts/migrate_existing_project_prompt.md)
- [Bootstrap New Project Prompt](prompts/bootstrap_new_project_prompt.md)
- [Tool Integration Prompt](prompts/tool_integration_prompt.md)

## Adapters

- [Codex Adapter](adapters/codex.md)
- [Claude Code Adapter](adapters/claude_code.md)
- [Cursor Adapter](adapters/cursor.md)
- [Generic CLI Agent Adapter](adapters/generic_cli_agent.md)

## Bootstrap

- [Bootstrap Guide](bootstrap.md)
- [Harness Bootstrap Rules](../.harness/bootstrap.md)

## Validation

- [Glossary](glossary.md)
- [Repository Check Script](../scripts/check_harness.py)
- [Docs-First Check Script](../scripts/check_docs_first.py)
- [Link Verification Script](../scripts/verify_links.py)
