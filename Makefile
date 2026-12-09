# Local gates. GitHub Actions is billing-locked for this org, so `make check`
# is the gate before every push. See ENGINEERING.md.
#
# There is deliberately no target for tests/smoke-mcp.sh: it calls the
# production MCP server and is owner only.

PYTHON ?= python3

.PHONY: check validate test

# Every offline gate: structure validation, then the hook and content tests.
check:
	bash tests/run-all.sh --offline

# Manifests, frontmatter, tool names and executable bits only.
validate:
	$(PYTHON) tests/validate.py

# Hook behaviour (guard, audit log, banner) and content rules.
test:
	$(PYTHON) tests/test_hooks.py
	$(PYTHON) tests/test_content.py
