---
type: Skill
name: python-release-workflow
title: "Python Release Workflow"
description: "End-to-end Python package release workflow: src-layout scaffolding, PEP 561 typing markers, Ruff/mypy/pytest CI gates, RC-first TestPyPI to PyPI releases, Keep a Changelog notes, and GitHub Releases."
status: stable
tags: [tqr, skill, battery-coding-tdd]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: ["human:maintainer"]
stale_after: "2027-06-28"
---

## 📐 TQR Concept Contract

```yaml
routing:
  when: [pypi, testpypi, setuptools-scm, towncrier, python release, tag release, github workflow, package publish]
  reads:
    - ../../ccm/README.md
    - ../../rules/battery-coding-tdd.md
  never_load:
    - references/resources/
  tools: [read_file, write_file, edit_file, run_command]
  computations: ["tqr doctor --json", "tqr publish-audit --strict --json"]
  artifact: optional
```

### Runtime Integration (`tqr` Battery)
Invoke or audit this skill directly via `tqr` CLI or `tqr-maintenance`:
- CLI audit: `tqr publish-audit --strict --json` and `tqr-maintenance semver --json`.
- Packaging checks: verify `py.typed`, `ruff check --no-cache`, `mypy --strict`, and isolated wheel builds before tagging final releases.

# Python Release Workflow

A complete workflow for packaging, releasing, and managing Python projects using setuptools +
setuptools-scm, with CI/CD via GitHub Actions and publishing to PyPI/TestPyPI.

## Workflow Overview

The skill covers four interconnected stages. Determine which stage the user needs and
consult the appropriate reference file for detailed templates and instructions.

```
┌─────────────────────────────────────────────────────────────┐
│  1. SCAFFOLD          pyproject.toml, src layout,           │
│                       pre-commit, PEP 561 typing            │
│                       → references/scaffolding.md           │
├─────────────────────────────────────────────────────────────┤
│  2. CI/CD             GitHub Actions: test, lint, publish    │
│                       Ruff + mypy + bandit + CodeQL          │
│                       → references/ci-cd.md                  │
├─────────────────────────────────────────────────────────────┤
│  3. RELEASE           git tags, setuptools-scm versioning,   │
│                       RC → final flow, towncrier changelog   │
│                       → references/release-flow.md           │
├─────────────────────────────────────────────────────────────┤
│  4. GITHUB MGMT       Repo settings, branch protection,     │
│                       issue/PR templates, labels             │
│                       → references/github-management.md      │
└─────────────────────────────────────────────────────────────┘
```

## Decision Flow

When the user asks for help, determine which stage(s) apply:

1. **New project from scratch** → Start at Stage 1, work through all four
2. **Existing project, needs CI** → Stage 2, then review Stage 3 for release pipeline
3. **Ready to release** → Stage 3 (verify Stage 1 prerequisites first)
4. **Repo setup/governance** → Stage 4 (can be done independently)
5. **Specific question** → Jump to the relevant reference file

Always check prerequisites before jumping into a stage:
- Stage 2 assumes Stage 1 is complete (pyproject.toml exists, src layout)
- Stage 3 assumes Stage 2 is complete (CI pipeline exists)
- Stage 4 is independent but best done early

## Core Principles

These principles apply across all stages:

### Version Management
- **Single source of truth**: setuptools-scm derives version from git tags — never hardcode
- **Tag format**: `v{major}.{minor}.{patch}` for final, `v{major}.{minor}.{patch}rc{n}` for RCs
- **Annotated tags only**: `git tag -a` — setuptools-scm needs annotated tags to work correctly

### Project Layout
- **src layout** (`src/package_name/`): isolates installed package from source, prevents accidental imports of uninstalled code
- **PEP 561**: `py.typed` marker goes INSIDE `src/package_name/`, not project root — it must be in the wheel, and sdist inclusion does not guarantee wheel inclusion

### CI Requirements
- **`fetch-depth: 0`** in `actions/checkout` — setuptools-scm needs full git history for version derivation
- **Trusted publisher** for PyPI uploads — no API tokens, use OIDC via GitHub Actions
- **Environment-based protection** for publish jobs — require approval for production PyPI

### Security
- Never print, log, or expose secrets in CI output
- Pin GitHub Actions by SHA, not tag, for supply chain safety
- Use `--break-system-packages` for pip in CI only when no venv is available

## Quick Reference: Common Tasks

| Task | Command / Action |
|---|---|
| Create annotated tag | `git tag -a v0.1.0 -m "Release v0.1.0"` |
| Push tag | `git push origin v0.1.0` |
| Build package | `python -m build` |
| Check package | `twine check dist/*` |
| Upload to TestPyPI | `twine upload --repository testpypi dist/*` |
| Upload to PyPI | `twine upload dist/*` |
| Add changelog entry | `towncrier create 42.feature.md` |
| Build changelog | `towncrier build --version 0.1.0` |
| Verify wheel contents | `unzip -l dist/*.whl` |
| Check version | `python -c "import package_name; print(package_name.__version__)"` |

## How to Use Reference Files

Each reference file is self-contained with templates ready to copy. Read the relevant file
based on the user's needs:

- **`references/scaffolding.md`** — pyproject.toml template, src layout, pre-commit config, PEP 561 setup, .gitignore
- **`references/ci-cd.md`** — GitHub Actions workflows (test, lint, publish), Ruff/mypy/bandit config, matrix testing
- **`references/release-flow.md`** — Step-by-step RC and final release process, towncrier setup, setuptools-scm config, tag management
- **`references/github-management.md`** — Branch protection, issue/PR templates, labels, repo settings, CODEOWNERS

When generating files for the user:
1. Read the appropriate reference file
2. Replace placeholder values (`{package_name}`, `{author}`, etc.) with user's actual values
3. Explain WHY each configuration choice matters, not just what it does
4. Include verification steps after each generated file
5. If the user's project already has some files, merge/adapt rather than overwrite

## Verification Checklist

After completing any stage, verify:

### Stage 1 — Scaffold
- [ ] `pip install -e ".[dev]"` succeeds
- [ ] `python -c "import package_name"` works
- [ ] `pre-commit run --all-files` passes
- [ ] `python -m build` produces wheel and sdist
- [ ] `unzip -l dist/*.whl` shows `py.typed` inside package

### Stage 2 — CI/CD
- [ ] Push to feature branch triggers test + lint workflows
- [ ] All matrix jobs pass (Python versions × OS)
- [ ] Tag push triggers publish workflow

### Stage 3 — Release
- [ ] RC tag (`v0.1.0rc1`) publishes to TestPyPI
- [ ] `pip install --index-url https://test.pypi.org/simple/ package_name==0.1.0rc1` works
- [ ] Final tag (`v0.1.0`) publishes to PyPI
- [ ] GitHub Release is created with changelog

### Stage 4 — GitHub Management
- [ ] Branch protection prevents direct push to main
- [ ] PR template appears on new PRs
- [ ] Issue templates appear in issue picker
- [ ] Labels exist for standard categories
