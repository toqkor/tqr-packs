---
type: Reference
title: CI/CD for Python (2026)
description: Why → A modern Python release pipeline is 95% boilerplate. Getting the 5% right (matrix builds, attestations, multi-platform wheels, semantic version bumps) is what separates "I pu.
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

# CI/CD for Python (2026)

> **Scope:** GitHub Actions patterns, Trusted Publishers, cibuildwheel, semantic-release, towncrier, hatch.

**Why →** A modern Python release pipeline is 95% boilerplate. Getting the 5% right (matrix builds, attestations, multi-platform wheels, semantic version bumps) is what separates "I push to PyPI manually" from "tag a commit, get a signed wheel on PyPI in 5 minutes."

---

## Current versions (May 2026)

| Tool | Version |
|---|---|
| astral-sh/setup-uv | v8.1.0 |
| cibuildwheel | 3.x (supports cp38-cp314, cp314t) |
| python-semantic-release | 10.5.3 |
| towncrier | 25.8.0 (CalVer) |
| hatch | 1.16.5 |
| hatchling | 1.29.0 (PEP 770 SBOM-in-wheel) |
| pypa/gh-action-pypi-publish | v1.11+ (auto-attests) |

---

## Canonical GitHub Actions release workflow

```yaml
# .github/workflows/release.yml
# Why: tag → matrix build → multi-platform wheels → Trusted Publisher → PEP 740 attestation
name: Release
on:
  push:
    tags: ['v*']

permissions:
  id-token: write       # PyPI OIDC
  attestations: write   # PEP 740
  contents: write       # GitHub release

jobs:
  wheels:
    strategy:
      fail-fast: false
      matrix:
        os: [ubuntu-latest, ubuntu-24.04-arm, macos-latest, windows-latest]
    runs-on: ${{ matrix.os }}
    steps:
      - uses: actions/checkout@v4
      - uses: pypa/cibuildwheel@v3
        env:
          CIBW_BUILD_FRONTEND: "uv"
          CIBW_BUILD: "cp310-* cp311-* cp312-* cp313-* cp314-* cp314t-*"
      - uses: actions/upload-artifact@v4
        with: { name: wheels-${{ matrix.os }}, path: wheelhouse/*.whl }

  sdist:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v8
      - run: uv build --sdist
      - uses: actions/upload-artifact@v4
        with: { name: sdist, path: dist/*.tar.gz }

  publish:
    needs: [wheels, sdist]
    environment: pypi    # configured as Trusted Publisher in PyPI
    runs-on: ubuntu-latest
    steps:
      - uses: actions/download-artifact@v4
        with: { merge-multiple: true, path: dist }
      - uses: pypa/[email protected]  # auto-attests PEP 740
```

**Key points:**
1. `id-token: write` enables OIDC; no PyPI token needed.
2. `ubuntu-24.04-arm` is the native ARM64 runner (GA in 2025).
3. `CIBW_BUILD_FRONTEND: "uv"` is much faster than the pip default.
4. `cp314t-*` builds free-threaded wheels.

---

## Multi-platform wheels (cibuildwheel)

```toml
# pyproject.toml
[tool.cibuildwheel]
build = "cp310-* cp311-* cp312-* cp313-* cp314-* cp314t-*"
skip = "*-musllinux_i686 *-win32"
test-command = "pytest {project}/tests"
test-requires = ["pytest", "hypothesis"]

[tool.cibuildwheel.linux]
archs = ["x86_64", "aarch64"]
manylinux-x86_64-image = "manylinux_2_28"

[tool.cibuildwheel.macos]
archs = ["x86_64", "arm64"]

[tool.cibuildwheel.windows]
archs = ["AMD64", "ARM64"]
```

For pure-Python: skip cibuildwheel, use `uv build`.
For Rust+Python (PyO3+maturin): maturin handles cross-platform, but cibuildwheel orchestrates the matrix.

---

## Semantic versioning automation

```toml
# pyproject.toml
[tool.semantic_release]
version_variable = ["src/conda_graph/__init__.py:__version__"]
version_toml = ["pyproject.toml:project.version"]
build_command = "uv build"
commit_parser = "conventional"  # parses Conventional Commits
upload_to_pypi = false  # handled by separate workflow

[tool.semantic_release.changelog]
mode = "init"  # uses default template
exclude_commit_patterns = ['''chore.*''', '''docs.*''']
```

Conventional Commits:
- `feat:` → minor bump
- `fix:` → patch bump
- `feat!:` or `BREAKING CHANGE:` → major bump
- `chore:`, `docs:`, `test:` → no version bump

```yaml
# .github/workflows/release-bump.yml
- uses: python-semantic-release/python-semantic-release@v10
  with:
    github_token: ${{ secrets.GITHUB_TOKEN }}
```

---

## Changelogs with towncrier

```toml
# pyproject.toml
[tool.towncrier]
package = "conda_graph"
filename = "CHANGELOG.md"
directory = "changes/"
title_format = "## [{version}] - {project_date}"
issue_format = "[#{issue}](https://github.com/owner/repo/issues/{issue})"

[[tool.towncrier.type]]
directory = "feature"
name = "Features"
showcontent = true

[[tool.towncrier.type]]
directory = "bugfix"
name = "Bug Fixes"
showcontent = true
```

Workflow:
1. Create `changes/123.feature.md` with description.
2. PR review.
3. At release: `towncrier build` consolidates into CHANGELOG.md.

---

## hatch — modern project management

```toml
# pyproject.toml
[build-system]
requires = ["hatchling>=1.29"]
build-backend = "hatchling.build"

[tool.hatch.envs.default]
dependencies = ["pytest>=8", "ruff>=0.15"]

[tool.hatch.envs.default.scripts]
test = "pytest -n auto --cov=src"
lint = "ruff check && ruff format --check"
typecheck = "mypy --num-workers 8 src/"

[tool.hatch.version]
path = "src/conda_graph/__init__.py"
```

`hatchling 1.29` adds **PEP 770 SBOM-in-wheel** — CycloneDX SBOM bundled inside the `.whl`.

---

## Pre-merge checks (.github/workflows/ci.yml)

```yaml
# Why: same checks pre-push and in CI; matrix Python versions catch surprises
name: CI
on: [pull_request]

jobs:
  test:
    strategy:
      matrix:
        python-version: ["3.13", "3.14", "3.14t"]
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v8
        with: { python-version: ${{ matrix.python-version }} }
      - run: uv sync --all-groups
      - run: uv run ruff check && uv run ruff format --check
      - run: uv run mypy --num-workers 8 src/
      - run: uv run pytest -n auto --cov=src --cov-fail-under=85
      - run: uv audit
```

---

## Release checklist (BSSN)

The minimum a v1 release needs:
1. ✅ Trusted Publishers configured in PyPI.
2. ✅ Tag triggers workflow.
3. ✅ Wheels + sdist built.
4. ✅ Tests pass on all platforms.
5. ✅ PEP 740 attestation auto-generated.
6. ✅ CHANGELOG.md updated.
7. ✅ GitHub Release created with artifacts.

Don't add until you need: separate test-PyPI staging, pre-release channels, version-specific docs (unless really required).

---

## Closing sections

**Lesson →** A working release pipeline is a 100-line YAML file. Trying to "automate everything" before you've shipped twice manually leads to over-engineering.

**For future →** When the OSS utility launches, ship v0.1.0 with the canonical workflow above on day one. Every release thereafter is free.

**Automate it →** `conda-helpers/ci/release_template.py` — Typer CLI that scaffolds `.github/workflows/release.yml` + `pyproject.toml` config for any new project.

**Watch out for →**
1. `permissions:` at workflow level instead of job level. Scope creep.
2. Forgetting `fetch-depth: 0` when using semantic-release — needs git history.
3. Building wheels for Python versions you don't actually support. Wasted CI minutes.
4. Manual version bumps. Conventional Commits + semantic-release removes the human error.
5. Skipping ARM64 wheel builds because "no one uses ARM." macOS M-series + AWS Graviton say otherwise.

**Post-mortem →** Release failed? Order: 1) workflow permissions, 2) Trusted Publisher config drift, 3) cibuildwheel matrix limit reached, 4) actual code issue. Almost never code.

**Utility improvement →** `conda-helpers/ci/{release_template.py, version_check.py, changelog_assemble.py}`.

**Docs →** This playbook lives at `~/leadership/docs/reference/29-cicd-python.md`.
