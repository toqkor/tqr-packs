---
type: Reference
title: Modern Python Tooling Deep-Dive (2026)
description: Why → The Astral stack (uv + Ruff + ty) reduced what used to be 6+ tools (pip, pip-tools/poetry, black, isort, flake8, mypy) to 2-3 fast Rust binaries. Skipping this consolidation.
tags:
- tqr
- coding
- python
- tooling-and-versions
status: stable
generated:
  by: process:tqr-import-pipeline
  at: '2026-11-14T21:20:00Z'
verified:
- by: human:maintainer
  at: '2026-11-14T21:20:00Z'
stale_after: '2027-05-14'
ccm_layer: L3
tqr_version: 2026.11.13
---

# Modern Python Tooling Deep-Dive (2026)

> **Scope:** uv, Ruff, ty/mypy/pyright, pre-commit, pytest advanced. The canonical 2026 daily stack.

**Why →** The Astral stack (uv + Ruff + ty) reduced what used to be 6+ tools (pip, pip-tools/poetry, black, isort, flake8, mypy) to 2-3 fast Rust binaries. Skipping this consolidation costs hours per week and credibility per PR.

---

## The 2026 default stack

| Concern | Tool | Version (May 2026) |
|---|---|---|
| Env + deps | **uv** | 0.11.16 |
| Lint + format | **ruff** | 0.15.14 |
| Type check (fast) | **ty** (Astral) | Beta |
| Type check (safety net) | mypy 2.0+ or pyright | mypy 2.1.0 / pyright 1.1.409 |
| Test runner | **pytest** | 8.x |
| Test parallelism | pytest-xdist | 3.8.0 |
| Test coverage | pytest-cov | 7.1.0 |
| Test async | pytest-asyncio | 1.4.0 |
| Pre-commit | pre-commit | 4.x |

**Drop:** poetry, pip-tools, rye (deprecated Feb 2025), black, isort, flake8, pylint, autopep8, pyflakes.

---

## uv — the dep + env tool

```toml
# pyproject.toml
# Why: PEP 621 + uv workspace config in one file
[project]
name = "conda-graph-service"
version = "0.1.0"
requires-python = ">=3.13"
dependencies = ["pydantic>=2.13", "fastapi>=0.136", "sqlalchemy[asyncio]>=2.0"]

[dependency-groups]  # PEP 735
dev = ["pytest>=8", "pytest-cov>=7", "pytest-xdist>=3.8", "ruff>=0.15", "ty"]
test = ["hypothesis>=6.153", "schemathesis>=4.18"]

[tool.uv]
package = true
default-groups = ["dev"]
```

```bash
# Daily commands
uv sync --all-groups        # install everything
uv run pytest -n auto       # run via uv-managed env
uv add httpx                # add dep + update lockfile
uv lock --upgrade-package fastapi   # bump one dep
uv audit                    # preview: OSV-based CVE scan
uv tool install ruff        # install standalone tools globally
```

**uv 0.11.16 highlights:**
- `uv audit` (preview)
- abi3t tags for free-threaded ABI3
- Astral mirror for `python-build-standalone`
- Direct archive Git deps

---

## Ruff — lint + format in one binary

```toml
# pyproject.toml (continued)
[tool.ruff]
target-version = "py313"
line-length = 100

[tool.ruff.lint]
select = [
    "E", "F", "W",   # pycodestyle, pyflakes
    "I",             # isort
    "B",             # bugbear
    "UP",            # pyupgrade
    "N",             # pep8-naming
    "S",             # bandit-equivalent security checks
    "ASYNC",         # async correctness
    "RUF",           # ruff-specific
]
ignore = ["E501"]  # line-length handled by formatter

[tool.ruff.format]
quote-style = "double"
docstring-code-format = true
```

**Ruff 0.15 highlights:**
- 2026 style guide (lambda params, PEP 758 unparenthesized except)
- Block suppression: `# ruff: disable[N803]` ... `# ruff: enable[N803]`
- Debian 13 / Alpine 3.23 base images for Docker users

Single binary replaces black + isort + flake8 + pylint + bandit + pyupgrade + autopep8.

---

## Type checking — ty vs mypy 2.0 vs pyright

| Tool | Speed | Strictness | When |
|---|---|---|---|
| **ty** (beta) | **80× pyright on incremental edits** (per Astral) | Strict by default | IDE LSP; CI when stable |
| **mypy 2.0+** | 5× single-process when using `--num-workers 8` | Configurable | Established codebases; CI safety net |
| **pyright** | Fast | Strict but configurable | VS Code users (Pylance) |

```bash
# CI: run both as safety net during ty beta
ruff check . && ruff format --check . && mypy --num-workers 8 src/ && pytest -n auto
```

`ty` is beta as of Dec 16, 2025. Watch for 1.0; in the meantime keep mypy or pyright in CI.

---

## pytest advanced patterns

### Parallel tests with pytest-xdist
```bash
pytest -n auto              # one worker per CPU
pytest -n 4 --dist=loadfile # group tests by file (avoids fixture re-creation)
```

### Coverage with branch + parallel
```toml
[tool.coverage.run]
source = ["src"]
branch = true
parallel = true              # required when using -n auto
concurrency = ["thread", "multiprocessing"]
```

### Async tests
```python
# tests/test_graph.py
# Why: pytest-asyncio 1.4+ - mode='auto' removes the @pytest.mark.asyncio noise
import pytest

@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"

async def test_build_graph(db_session):
    graph = await build_dependency_graph(db_session, "numpy")
    assert "blas" in graph.dependencies
```

```toml
# pyproject.toml
[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]
addopts = ["-n", "auto", "--cov=src", "--cov-branch", "--cov-report=term-missing"]
```

### Fixtures: factory pattern over copy-paste
```python
# tests/conftest.py
# Why: factory fixtures avoid N copies of "create a pkg with these defaults"
import pytest
from src.models import Package

@pytest.fixture
def package_factory():
    def _make(name: str = "default", version: str = "1.0.0", **kw):
        return Package(name=name, version=version, **kw)
    return _make

# Usage:
def test_resolve(package_factory):
    pkg = package_factory(name="numpy", version="2.4.6")
```

---

## Pre-commit — single source of CI consistency

```yaml
# .pre-commit-config.yaml
# Why: same checks pre-push and in CI; --all-files in CI catches drift
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.15.14
    hooks:
      - id: ruff-check
        args: [--fix]
      - id: ruff-format
  - repo: https://github.com/astral-sh/uv-pre-commit
    rev: 0.11.16
    hooks:
      - id: uv-lock
  - repo: https://github.com/gitleaks/gitleaks
    rev: v8.21.4
    hooks:
      - id: gitleaks
```

In CI: `pre-commit run --all-files`.

---

## Migration paths

| From | To | How |
|---|---|---|
| poetry | uv | `uv init`, copy deps from `pyproject.toml`, delete `poetry.lock`, run `uv sync` |
| pip + requirements.txt | uv | `uv add -r requirements.txt`, delete file |
| black + isort + flake8 | ruff | Add ruff config above, delete other configs |
| mypy (single-process) | mypy 2.0 `--num-workers 8` | Add to CI args; expect 5× speedup on large repos |
| Rye | uv | `rye sync` → `uv sync`; layouts compatible |

---

## Closing sections

**Lesson →** Tool consolidation is a force multiplier. Three Astral binaries replace ten Python tools. The compound time saving over a year is one full sprint.

**For future →** When `ty` hits 1.0, drop mypy from the inner loop and keep one as CI safety net. Re-evaluate every 6 months — this stack is evolving fast.

**Automate it →** `conda-helpers/tooling/migrate_to_uv.py` — Typer CLI that reads `poetry.lock` or `requirements.txt` and emits a `pyproject.toml` with `[tool.uv]` + `[dependency-groups]`.

**Watch out for →**
1. Mixing pip and uv installs in the same env. Pick one.
2. Running both Ruff and Black (they may disagree on edge cases).
3. Pinning to `latest` Ruff without `pre-commit autoupdate` — silent style drift.
4. `pytest -n auto` with coverage but no `parallel = true`. Coverage will lose data.

**Post-mortem →** When CI is slower than local: is uv cache configured? Are tests parallel? Is mypy using workers? Each is a one-line fix.

**Utility improvement →** `conda-helpers/tooling/{migrate_to_uv.py, ruff_baseline.py, pytest_distribution_advisor.py}`.

**Docs →** This playbook lives at `~/leadership/docs/reference/22-modern-python-tooling.md`.
