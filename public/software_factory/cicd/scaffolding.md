---
type: Reference
title: "Scaffolding Reference"
description: "Coding and security engineering standard."
tags: [coding, python, security]
status: stable
generated: { by: "process:tqr-consolidation", at: "2026-09-06T08:48:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-09-06T08:48:00Z" }
stale_after: "2027-03-06"
ccm_layer: standards
tqr_version: "2026.10.20"
---

# Scaffolding Reference

## Table of Contents

1. [Project Structure](#project-structure)
2. [pyproject.toml Template](#pyprojecttoml-template)
3. [Pre-commit Configuration](#pre-commit-configuration)
4. [PEP 561 Typing](#pep-561-typing)
5. [.gitignore](#gitignore)
6. [README Template](#readme-template)

---

## Project Structure

Use src layout — it prevents importing uninstalled code during development.

```
{package_name}/
├── src/
│   └── {package_name}/
│       ├── __init__.py
│       ├── py.typed          # PEP 561 marker — MUST be here, not project root
│       └── ...
├── tests/
│   ├── __init__.py
│   └── test_example.py
├── docs/
├── .github/
│   ├── workflows/
│   ├── ISSUE_TEMPLATE/
│   └── PULL_REQUEST_TEMPLATE.md
├── .pre-commit-config.yaml
├── pyproject.toml
├── CHANGELOG.md
├── LICENSE
├── README.md
└── .gitignore
```

---

## pyproject.toml Template

```toml
# pyproject.toml — {package_name}
[build-system]
requires = ["setuptools>=77.0", "setuptools-scm>=8"]
build-backend = "setuptools.build_meta"

[project]
name = "{package_name}"
description = "{short_description}"
readme = "README.md"
license = "MIT"
requires-python = ">={min_python_version}"
# Version derived from git tags by setuptools-scm — do not hardcode
dynamic = ["version"]
authors = [
    {name = "{author_name}", email = "{author_email}"},
]
classifiers = [
    "Development Status :: 3 - Alpha",
    "Programming Language :: Python :: 3",
    "License :: OSI Approved :: MIT License",
    "Operating System :: OS Independent",
    "Typing :: Typed",
]
dependencies = [
    # runtime dependencies here
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "pytest-cov>=6.0",
    "ruff>=0.11",
    "mypy>=1.14",
    "bandit[toml]>=1.8",
    "pre-commit>=4.0",
    "towncrier>=24.8",
    "build>=1.2",
    "twine>=6.0",
]

[project.urls]
Homepage = "https://github.com/{org}/{package_name}"
Repository = "https://github.com/{org}/{package_name}"
Issues = "https://github.com/{org}/{package_name}/issues"
Changelog = "https://github.com/{org}/{package_name}/blob/main/CHANGELOG.md"

# setuptools-scm: derive version from git tags
[tool.setuptools-scm]
# Writes version to a file so it's available at runtime
version_file = "src/{package_name}/_version.py"

[tool.setuptools.packages.find]
where = ["src"]

# Include py.typed in wheel
[tool.setuptools.package-data]
{package_name} = ["py.typed"]

[tool.ruff]
line-length = 120
target-version = "py{min_python_version_nodot}"

[tool.ruff.lint]
select = ["E", "F", "W", "I", "UP", "B", "SIM", "S"]
# S rules overlap with bandit — keep both for layered security
ignore = []

[tool.ruff.lint.per-file-ignores]
"tests/**" = ["S101"]  # allow assert in tests

[tool.mypy]
python_version = "{min_python_version}"
strict = true
warn_return_any = true
warn_unused_configs = true

[tool.bandit]
exclude_dirs = ["tests"]
skips = []

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-v --tb=short"

[tool.towncrier]
package = "{package_name}"
package_dir = "src"
directory = "changelog.d"
filename = "CHANGELOG.md"
title_format = "## [{version}] - {project_date}"
template = "changelog.d/_template.md"

[[tool.towncrier.type]]
directory = "feature"
name = "Features"
showcontent = true

[[tool.towncrier.type]]
directory = "bugfix"
name = "Bug Fixes"
showcontent = true

[[tool.towncrier.type]]
directory = "breaking"
name = "Breaking Changes"
showcontent = true

[[tool.towncrier.type]]
directory = "doc"
name = "Documentation"
showcontent = true

[[tool.towncrier.type]]
directory = "misc"
name = "Miscellaneous"
showcontent = true
```

---

## Pre-commit Configuration

```yaml
# .pre-commit-config.yaml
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
        additional_dependencies: []  # add stubs here if needed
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

After creating, run:

```bash
pre-commit install
pre-commit run --all-files
```

---

## PEP 561 Typing

The `py.typed` marker file tells type checkers this package ships inline types.

**Critical**: Place it inside `src/{package_name}/py.typed`, NOT project root.

```bash
# Create the marker
touch src/{package_name}/py.typed
```

**Why inside the package?** sdist includes everything tracked by git, but wheel only includes
what setuptools is told to package. `py.typed` at root goes in sdist but NOT the wheel.
Users install wheels. The `[tool.setuptools.package-data]` section above ensures it's included.

**Verify after building:**

```bash
python -m build
unzip -l dist/*.whl | grep py.typed
# Should show: src/{package_name}/py.typed
```

---

## .gitignore

```gitignore
# .gitignore
# Build artifacts
dist/
build/
*.egg-info/
src/*.egg-info/

# Python
__pycache__/
*.py[cod]
*.so
.Python

# Virtual environments
.venv/
venv/
env/

# IDE
.idea/
.vscode/
*.swp
*.swo

# Testing
.pytest_cache/
.coverage
htmlcov/
.mypy_cache/

# setuptools-scm generated
src/{package_name}/_version.py

# OS
.DS_Store
Thumbs.db

# Environment
.env
.env.local
```

---

## README Template

```markdown
# {package_name}

{short_description}

## Installation

```bash
pip install {package_name}
```

## Development

```bash
git clone https://github.com/{org}/{package_name}.git
cd {package_name}
pip install -e ".[dev]"
pre-commit install
```

## Testing

```bash
pytest
```

## License

MIT

```

---

## __init__.py Template

```python
# src/{package_name}/__init__.py
"""Top-level package for {package_name}."""

try:
    from {package_name}._version import (  # type: ignore[import-not-found]
        __version__,
        __version_tuple__,
    )
except ImportError:
    __version__ = "0.0.0.dev0"
    __version_tuple__ = (0, 0, 0, "dev0")
```

The try/except handles the case where the package is imported without being installed
(e.g., in editable mode before first build). setuptools-scm generates `_version.py`
during build.

---

## Towncrier Setup

Create the changelog fragment directory and template:

```bash
mkdir -p changelog.d
```

```markdown
<!-- changelog.d/_template.md -->
{% for section, _ in sections.items() %}
{% set underline = "#" * (section|length + 2) %}
{% if sections[section] %}

### {{ section }}

{% for category, val in sections[section].items() %}
{% if val %}
#### {{ category }}

{% for text, values in val.items() %}
- {{ text }} ({{ values|join(', ') }})
{% endfor %}
{% endif %}
{% endfor %}
{% endif %}
{% endfor %}
```

Create fragments for changelog entries:

```bash
# Format: {issue_number}.{type}.md
# Types: feature, bugfix, breaking, doc, misc
echo "Added user authentication support." > changelog.d/42.feature.md
echo "Fixed crash on empty input." > changelog.d/55.bugfix.md
```

Build changelog before release:

```bash
towncrier build --version 0.1.0 --yes
```

This consumes fragments and updates CHANGELOG.md.
