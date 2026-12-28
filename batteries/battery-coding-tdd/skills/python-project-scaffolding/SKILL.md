---
type: Skill
name: python-project-scaffolding
title: "Python Project Scaffolding"
description: "Modern Python project layout (src-layout), PEP 561 typing marker (py.typed), pyproject.toml packaging, and pre-commit security quality gates."
status: draft
tags: [tqr, skill, battery-coding-tdd]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

## 📐 TQR Concept Contract

```yaml
routing:
  when:
    [
      python-project-scaffolding,
      scaffolding,
      src-layout,
      pep-561,
      py-typed,
      pyproject,
      pre-commit,
      python-packaging,
      toolchain-setup,
    ]
  reads:
    - domains/coding/runbooks/engineering/python-project-scaffolding.md
    - domains/coding/runbooks/engineering/pep561-and-typing-marker.md
    - domains/coding/runbooks/engineering/precommit-and-linting-toolchain.md
  never_load:
    - artifacts/omega/soil/
  tools: [run_command, view_file, write_to_file, replace_file_content]
  computations: []
  artifact: optional
```

# Skill: Modern Python Project Scaffolding & Packaging

Standardized layout, packaging configuration, PEP 561 typing compliance, and automated quality gates for Python projects.

---

## 🏗️ 1. Modern `src/` Layout Architecture

Always employ the `src/` layout. Flat layouts (where the package directory sits directly in the project root) permit tests to import uninstalled source code, hiding packaging and missing file defects during development.

```text
{package_name}/
├── src/
│   └── {package_name}/
│       ├── __init__.py
│       ├── py.typed              # PEP 561 typing marker (MUST be here!)
│       └── core.py
├── tests/
│   ├── __init__.py
│   └── test_core.py
├── docs/
├── .github/
│   └── workflows/
│       └── ci.yml
├── .gitignore
├── .pre-commit-config.yaml
├── CHANGELOG.md
├── LICENSE
├── README.md
└── pyproject.toml
```

---

## 📜 2. Canonical `pyproject.toml` Standard (PEP 517 / 518 / 621)

```toml
[build-system]
requires = ["setuptools>=77.0", "setuptools-scm>=8.0"]
build-backend = "setuptools.build_meta"

[project]
name = "{package_name}"
description = "Modern Python package engineered with TQR standards"
readme = "README.md"
license = "MIT"
requires-python = ">=3.10"
dynamic = ["version"]
authors = [
    {name = "{author_name}", email = "{author_email}"},
]
classifiers = [
    "Development Status :: 4 - Beta",
    "Programming Language :: Python :: 3",
    "Programming Language :: Python :: 3.10",
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
    "License :: OSI Approved :: MIT License",
    "Operating System :: OS Independent",
    "Typing :: Typed",
]
dependencies = []

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "pytest-cov>=6.0",
    "ruff>=0.11",
    "mypy>=1.14",
    "bandit[toml]>=1.8",
    "pre-commit>=4.0",
    "build>=1.2",
    "twine>=6.0",
]

[tool.setuptools-scm]
version_file = "src/{package_name}/_version.py"

[tool.setuptools.packages.find]
where = ["src"]

# CRITICAL: Include py.typed marker in wheel distributions
[tool.setuptools.package-data]
"{package_name}" = ["py.typed"]

[tool.ruff]
line-length = 120
target-version = "py310"

[tool.ruff.lint]
select = ["E", "F", "W", "I", "UP", "B", "SIM", "S"]
ignore = []

[tool.ruff.lint.per-file-ignores]
"tests/**" = ["S101"]  # Allow assert statements in tests

[tool.mypy]
python_version = "3.10"
strict = true
warn_return_any = true
warn_unused_configs = true

[tool.bandit]
exclude_dirs = ["tests"]
skips = []

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-v --tb=short"
```

---

## 🏷️ 3. PEP 561 Typing Marker (`py.typed`)

The `py.typed` marker file informs type checkers (Mypy, Pyright) that the package provides inline type annotations.

### Critical Placement Invariant:
- Place `py.typed` strictly inside `src/{package_name}/py.typed`.
- **Never** place it in the project root. A root-level `py.typed` is packaged into source distributions (`sdist`), but excluded from binary wheels (`.whl`), depriving downstream consumers of type checking.

### Creation & Wheel Verification:
```bash
# 1. Create the marker file
touch src/{package_name}/py.typed

# 2. Build distributions
python3 -m build

# 3. Verify marker exists in wheel
unzip -l dist/*.whl | grep py.typed
# Output MUST include: src/{package_name}/py.typed or {package_name}/py.typed
```

---

## 🛡️ 4. Modern Pre-Commit Quality Gate (`.pre-commit-config.yaml`)

```yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v5.0.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-toml
      - id: check-added-large-files
        args: ['--maxkb=500']
      - id: check-merge-conflict
      - id: debug-statements

  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.11.0
    hooks:
      - id: ruff
        args: [--fix, --exit-non-zero-on-fix]
      - id: ruff-format

  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.14.0
    hooks:
      - id: mypy
        additional_dependencies: []
        args: [--strict]

  - repo: https://github.com/PyCQA/bandit
    rev: 1.8.3
    hooks:
      - id: bandit
        args: ["-c", "pyproject.toml"]
        additional_dependencies: ["bandit[toml]"]

  - repo: https://github.com/codespell-project/codespell
    rev: v2.4.1
    hooks:
      - id: codespell
        args: [--skip, "*.lock,*.min.js"]
```

### Installation & Execution:
```bash
pre-commit install
pre-commit run --all-files
```

---

## 🚫 Standard `.gitignore` Checklist
Ensure `.gitignore` excludes:
- `dist/`, `build/`, `*.egg-info/`
- `__pycache__/`, `*.py[cod]`
- `.pytest_cache/`, `.mypy_cache/`, `.ruff_cache/`
- `.venv/`, `env/`, `*.env`

---

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and must always use the `tqr` Python package (`import tqr`, `from tqr import TQRClient`, or `tqr.batteries`) and the unified CLI (`tqr battery run python-project-scaffolding`) for all subroutines, verification checks, and state transitions. Never bypass the `tqr` runtime or Gate 0 security invariants.
