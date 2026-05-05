# >>> coding-harness targets >>>
PYTHON ?= python

check:
	$(PYTHON) scripts/check_harness.py

check-harness:
	$(PYTHON) scripts/check_harness.py

check-docs-first:
	$(PYTHON) scripts/check_docs_first.py

init-run:
	$(PYTHON) scripts/init_run.py --name demo-run

archive-run:
	$(PYTHON) scripts/archive_run.py --name demo-run --label demo

sync-check:
	$(PYTHON) scripts/sync_tool_adapters.py

verify-links:
	$(PYTHON) scripts/verify_links.py

install-agent-browser-cli:
	./scripts/install_agent_browser_cli.sh

bootstrap-dry-run:
	$(PYTHON) scripts/bootstrap_harness.py --target ../demo-project --dry-run

bootstrap:
	$(PYTHON) scripts/bootstrap_harness.py --target ../demo-project --profile default --adapters codex,claude,cursor --mode merge
# <<< coding-harness targets <<<
