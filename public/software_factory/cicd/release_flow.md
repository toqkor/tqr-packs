---
type: Reference
title: "Release Flow Reference"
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

# Release Flow Reference

## Table of Contents

1. [setuptools-scm Configuration](#setuptools-scm-configuration)
2. [Release Candidate Flow](#release-candidate-flow)
3. [Final Release Flow](#final-release-flow)
4. [Hotfix Release](#hotfix-release)
5. [Version Scheme](#version-scheme)
6. [Towncrier Integration](#towncrier-integration)
7. [Troubleshooting](#troubleshooting)

---

## setuptools-scm Configuration

Already in pyproject.toml (see scaffolding.md). Key behaviors:

- **Tagged commit**: version = tag (e.g., `v0.1.0` → `0.1.0`)
- **After tagged commit**: version = `0.1.1.dev1+g{hash}` (distance from tag)
- **Dirty working tree**: appends `.d{date}` suffix
- **RC tag**: `v0.1.0rc1` → `0.1.0rc1` (PEP 440 compliant)

**Requirements:**

- `fetch-depth: 0` in CI checkout — without full history, setuptools-scm can't find tags
- Annotated tags only (`git tag -a`) — lightweight tags are ignored
- Tags must match `v*` pattern

---

## Release Candidate Flow

Use this for testing a release before committing to PyPI.

### Step 1: Prepare the release branch

```bash
# Ensure main is up to date
git checkout main
git pull origin main

# Create release branch (optional but recommended for larger projects)
git checkout -b release/v0.1.0
```

### Step 2: Build changelog

```bash
# Preview what towncrier will generate
towncrier build --version 0.1.0 --draft

# If satisfied, build for real — this deletes fragment files
towncrier build --version 0.1.0 --yes

# Commit the changelog update
git add CHANGELOG.md changelog.d/
git commit -m "Update changelog for v0.1.0"
```

### Step 3: Tag the RC

```bash
# Create annotated RC tag
git tag -a v0.1.0rc1 -m "Release candidate v0.1.0rc1"

# Push tag — this triggers the publish workflow → TestPyPI
git push origin v0.1.0rc1
```

### Step 4: Verify the RC

```bash
# Install from TestPyPI
pip install --index-url https://test.pypi.org/simple/ \
    --extra-index-url https://pypi.org/simple/ \
    {package_name}==0.1.0rc1

# Verify version
python -c "import {package_name}; print({package_name}.__version__)"
# Expected: 0.1.0rc1

# Run smoke tests
pytest tests/ -x
```

**Why `--extra-index-url`?** TestPyPI may not have all dependencies — fall back to real PyPI for those.

### Step 5: Fix issues (if needed)

```bash
# Fix on release branch, commit, then tag next RC
git tag -a v0.1.0rc2 -m "Release candidate v0.1.0rc2"
git push origin v0.1.0rc2
# Repeat verification
```

### Step 6: Final release

When RC is validated, proceed to Final Release Flow below.

---

## Final Release Flow

### Step 1: Merge release branch (if used)

```bash
git checkout main
git merge release/v0.1.0
git push origin main
```

### Step 2: Tag final release

```bash
# Tag on main — the commit should already have the changelog update
git tag -a v0.1.0 -m "Release v0.1.0"

# Push tag — triggers publish workflow → PyPI + GitHub Release
git push origin v0.1.0
```

### Step 3: Verify

```bash
# Wait for CI to complete, then:
pip install {package_name}==0.1.0

# Verify version
python -c "import {package_name}; print({package_name}.__version__)"

# Check GitHub Release exists
# https://github.com/{org}/{package_name}/releases/tag/v0.1.0
```

### Step 4: Post-release

```bash
# Delete release branch if used
git branch -d release/v0.1.0
git push origin --delete release/v0.1.0
```

---

## Hotfix Release

For urgent fixes after a release:

```bash
# Branch from the release tag
git checkout -b hotfix/v0.1.1 v0.1.0

# Make fix, add changelog fragment
echo "Fixed critical auth bypass." > changelog.d/99.bugfix.md
towncrier build --version 0.1.1 --yes

git add -A
git commit -m "Fix critical auth bypass"

# Tag and push
git tag -a v0.1.1 -m "Hotfix v0.1.1"
git push origin hotfix/v0.1.1
git push origin v0.1.1

# Merge back to main
git checkout main
git merge hotfix/v0.1.1
git push origin main
```

---

## Version Scheme

Follows PEP 440 and semantic versioning:

| Tag           | Version      | Where    | Meaning                          |
| ------------- | ------------ | -------- | -------------------------------- |
| `v0.1.0rc1` | `0.1.0rc1` | TestPyPI | Release candidate                |
| `v0.1.0rc2` | `0.1.0rc2` | TestPyPI | Fixed RC                         |
| `v0.1.0`    | `0.1.0`    | PyPI     | Final release                    |
| `v0.1.1`    | `0.1.1`    | PyPI     | Patch/hotfix                     |
| `v0.2.0`    | `0.2.0`    | PyPI     | Minor release (new features)     |
| `v1.0.0`    | `1.0.0`    | PyPI     | Major release (breaking changes) |

Between tags, setuptools-scm generates dev versions:

- `0.1.1.dev3+g1a2b3c4` — 3 commits after v0.1.0, at hash 1a2b3c4

---

## Towncrier Integration

### Fragment types (defined in pyproject.toml)

| Type         | Directory        | When to use              |
| ------------ | ---------------- | ------------------------ |
| `feature`  | `changelog.d/` | New functionality        |
| `bugfix`   | `changelog.d/` | Bug fixes                |
| `breaking` | `changelog.d/` | Breaking changes         |
| `doc`      | `changelog.d/` | Documentation updates    |
| `misc`     | `changelog.d/` | Maintenance, refactoring |

### Creating fragments

```bash
# Format: {issue_number}.{type}.md
towncrier create 42.feature.md
# Edit the created file with a user-facing description

# Or create with content directly
echo "Added support for async operations." > changelog.d/42.feature.md
```

### Fragment best practices

- Write from the user's perspective: "Added X" not "Implemented X in module Y"
- One fragment per change, linked to issue/PR number
- Keep descriptions to one sentence
- Breaking changes should explain migration path

---

## Troubleshooting

### "setuptools-scm can't detect version"

**Cause**: Usually `fetch-depth: 0` missing in CI, or no annotated tags exist.

```bash
# Verify tags are visible
git tag -l
git describe --tags --long
# If empty in CI, check checkout step has fetch-depth: 0
```

### "Version shows 0.0.0 or dev"

**Cause**: Package imported before build, or `_version.py` not generated.

```bash
# Force regenerate
pip install -e ".[dev]"
python -c "from {package_name}._version import __version__; print(__version__)"
```

### "Wheel missing py.typed"

**Cause**: `py.typed` is at project root instead of inside `src/{package_name}/`, or
`package-data` not configured in pyproject.toml.

```bash
# Verify location
ls src/{package_name}/py.typed
# Verify pyproject.toml has:
# [tool.setuptools.package-data]
# {package_name} = ["py.typed"]
```

### "TestPyPI upload fails with 403"

**Cause**: Trusted publisher not configured, or environment name mismatch.

- Check https://test.pypi.org/manage/account/publishing/
- Ensure environment name in workflow matches exactly (`testpypi`)

### "Tag push doesn't trigger workflow"

**Cause**: Tag pattern doesn't match workflow trigger, or tag was created before push.

```bash
# Verify tag pattern matches workflow on.push.tags
git tag -l 'v*'
# Ensure you push the tag explicitly
git push origin v0.1.0
```
