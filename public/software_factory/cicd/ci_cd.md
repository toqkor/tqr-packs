---
type: Reference
title: "CI/CD Reference"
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

# CI/CD Reference

## Table of Contents

1. [Test &amp; Lint Workflow](#test--lint-workflow)
2. [Publish Workflow](#publish-workflow)
3. [Linting Configuration Details](#linting-configuration-details)
4. [Matrix Strategy](#matrix-strategy)
5. [Caching](#caching)
6. [CodeQL Analysis](#codeql-analysis)

---

## Test & Lint Workflow

This runs on every push and PR. Validates code quality before merge.

```yaml
# .github/workflows/ci.yml
name: CI

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: "{default_python_version}"

      - name: Install dependencies
        run: pip install -e ".[dev]"

      - name: Ruff lint
        run: ruff check .

      - name: Ruff format check
        run: ruff format --check .

      - name: mypy
        run: mypy src/

      - name: bandit
        run: bandit -c pyproject.toml -r src/

  test:
    runs-on: ${{ matrix.os }}
    strategy:
      fail-fast: false
      matrix:
        os: [ubuntu-latest, macos-latest, windows-latest]
        python-version: ["{min_python_version}", "{max_python_version}"]
    steps:
      - uses: actions/checkout@v4
        with:
          # setuptools-scm needs full history to derive version from tags
          fetch-depth: 0

      - uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python-version }}

      - name: Install dependencies
        run: pip install -e ".[dev]"

      - name: Run tests
        run: pytest --cov=src/{package_name} --cov-report=xml

      - name: Upload coverage
        if: matrix.os == 'ubuntu-latest' && matrix.python-version == '{max_python_version}'
        uses: actions/upload-artifact@v4
        with:
          name: coverage-report
          path: coverage.xml
```

---

## Publish Workflow

Triggered by tag push. Uses trusted publisher (OIDC) — no API tokens stored as secrets.

```yaml
# .github/workflows/publish.yml
name: Publish

on:
  push:
    tags:
      - "v*"

permissions:
  contents: write    # needed for GitHub Release creation
  id-token: write    # needed for PyPI trusted publisher (OIDC)

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0  # setuptools-scm needs full history

      - uses: actions/setup-python@v5
        with:
          python-version: "{default_python_version}"

      - name: Install build tools
        run: pip install build twine

      - name: Build package
        run: python -m build

      - name: Verify package
        run: twine check dist/*

      - name: Verify wheel contents
        run: |
          # Ensure py.typed and expected modules are in the wheel
          unzip -l dist/*.whl
          unzip -l dist/*.whl | grep -q "py.typed" || (echo "ERROR: py.typed missing from wheel" && exit 1)

      - uses: actions/upload-artifact@v4
        with:
          name: dist
          path: dist/

  # RC tags (e.g., v0.1.0rc1) → TestPyPI
  publish-testpypi:
    needs: build
    if: contains(github.ref_name, 'rc')
    runs-on: ubuntu-latest
    environment: testpypi  # configure environment protection rules in GitHub
    steps:
      - uses: actions/download-artifact@v4
        with:
          name: dist
          path: dist/

      - name: Publish to TestPyPI
        uses: pypa/gh-action-pypi-publish@release/v1
        with:
          repository-url: https://test.pypi.org/legacy/

  # Final tags (e.g., v0.1.0) → PyPI
  publish-pypi:
    needs: build
    if: "!contains(github.ref_name, 'rc')"
    runs-on: ubuntu-latest
    environment: production  # require manual approval for production releases
    steps:
      - uses: actions/download-artifact@v4
        with:
          name: dist
          path: dist/

      - name: Publish to PyPI
        uses: pypa/gh-action-pypi-publish@release/v1

  # Create GitHub Release with changelog
  github-release:
    needs: [build]
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: actions/download-artifact@v4
        with:
          name: dist
          path: dist/

      - name: Create GitHub Release
        uses: softprops/action-gh-release@v2
        with:
          files: dist/*
          generate_release_notes: true
          # RC tags are marked as prerelease
          prerelease: ${{ contains(github.ref_name, 'rc') }}
          draft: false
```

---

## Trusted Publisher Setup

Before the first publish, configure trusted publishers on PyPI/TestPyPI:

### PyPI

1. Go to https://pypi.org/manage/account/publishing/
2. Add new pending publisher:
   - PyPI project name: `{package_name}`
   - Owner: `{org}`
   - Repository: `{package_name}`
   - Workflow name: `publish.yml`
   - Environment: `production`

### TestPyPI

1. Go to https://test.pypi.org/manage/account/publishing/
2. Same settings but:
   - Environment: `testpypi`

This eliminates API tokens entirely — GitHub Actions authenticates via OIDC.

---

## Linting Configuration Details

### Ruff

Primary linter and formatter. The `select` rules in pyproject.toml cover:

- `E/W` — pycodestyle errors/warnings
- `F` — pyflakes
- `I` — isort (import sorting)
- `UP` — pyupgrade
- `B` — flake8-bugbear
- `SIM` — flake8-simplify
- `S` — flake8-bandit (overlaps with standalone bandit for defense-in-depth)

### mypy

Strict mode catches type errors. Add type stubs to `additional_dependencies` in
pre-commit or `dev` extras when third-party packages lack inline types.

### bandit

Security linter. Runs separately from Ruff's `S` rules because bandit has deeper
analysis for some patterns. Exclude `tests/` to avoid false positives on `assert`.

---

## Matrix Strategy

Default matrix covers:

- **OS**: ubuntu-latest, macos-latest, windows-latest
- **Python**: minimum supported + latest stable

Expand for broader coverage:

```yaml
python-version: ["3.10", "3.11", "3.12", "3.13"]
```

Use `fail-fast: false` so all matrix jobs run even if one fails — you want to see
ALL platform/version failures, not just the first.

---

## Caching

Add pip caching to speed up CI:

```yaml
- uses: actions/setup-python@v5
  with:
    python-version: ${{ matrix.python-version }}
    cache: 'pip'
    cache-dependency-path: pyproject.toml
```

This caches pip's download cache (not installed packages), keyed on pyproject.toml
contents. Cache invalidates when dependencies change.

---

## CodeQL Analysis

Automated security scanning via GitHub's CodeQL. Catches vulnerabilities, injection flaws,
and insecure patterns that static linters miss.

```yaml
# .github/workflows/codeql.yml
name: CodeQL

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
  schedule:
    # Weekly scan catches issues in dependencies even without code changes
    - cron: '0 6 * * 1'

permissions:
  security-events: write  # required to upload SARIF results
  contents: read

jobs:
  analyze:
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        language: ['python']

    steps:
      - uses: actions/checkout@v4

      - name: Initialize CodeQL
        uses: github/codeql-action/init@v3
        with:
          languages: ${{ matrix.language }}
          # Use extended queries for deeper analysis
          queries: +security-extended

      - name: Autobuild
        uses: github/codeql-action/autobuild@v3

      - name: Perform CodeQL Analysis
        uses: github/codeql-action/analyze@v3
        with:
          category: "/language:${{ matrix.language }}"
```

**Why schedule + push + PR?**

- Push/PR catches issues at code-change time
- Weekly schedule catches newly discovered vulnerability patterns in existing code
- `security-extended` query suite covers more rules than the default, with low false-positive rate

**Interpreting results**: Findings appear in the Security tab → Code scanning alerts.
Dismiss false positives with a reason — CodeQL learns from dismissals over time.

---

## Workflow Permissions

Follow least-privilege:

- **CI workflow**: needs only `contents: read` (default)
- **Publish workflow**: needs `contents: write` (for GitHub Release) and `id-token: write` (for OIDC)
- Never grant `write` permissions to PR-triggered workflows from forks
