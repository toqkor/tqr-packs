# Domain-agnostic reference Makefile for TQR pack QA, linting, typing, and firewall audits.
.PHONY: help test lint typecheck audit qa clean doctor

PYTHON ?= python3
PYTEST ?= $(PYTHON) -m pytest
RUFF ?= ruff
MYPY ?= mypy
TQR ?= tqr

export PYTHONDONTWRITEBYTECODE := 1

help: ## Show available factory QA targets
	@echo "Targets: test lint typecheck audit qa doctor clean"

test: ## Run isolated unit and integration tests without cache writes
	$(PYTEST) -q -p no:cacheprovider tests

lint: ## Run Ruff linter with cache disabled
	$(RUFF) check --no-cache src tests

typecheck: ## Run strict MyPy type verification with unreachable check
	$(MYPY) --strict --warn-unreachable --cache-dir=/dev/null src

audit: ## Execute strict 5-layer zero-leakage publication audit
	$(TQR) publish-audit --strict --require-allowlist --require-receipt . --json

qa: test lint typecheck audit ## Run full deterministic QA and publication firewall matrix

doctor: ## Inspect active TQR microkernel and pack discovery health
	$(TQR) doctor --json

clean: ## Remove ephemeral build and cache directories
	rm -rf build dist .pytest_cache .mypy_cache .ruff_cache
