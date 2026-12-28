---
type: Reference
title: "GitHub Management Reference"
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

# GitHub Management Reference

## Table of Contents

1. [Branch Protection](#branch-protection)
2. [Issue Templates](#issue-templates)
3. [PR Template](#pr-template)
4. [Labels](#labels)
5. [CODEOWNERS](#codeowners)
6. [Repository Settings](#repository-settings)

---

## Branch Protection

Configure via GitHub UI: Settings → Branches → Add rule for `main`.

Recommended settings:

- **Require pull request before merging**: yes
  - Required approvals: 1 (adjust for team size)
  - Dismiss stale reviews on new pushes: yes
- **Require status checks to pass**: yes
  - Required checks: `lint`, `test` (match job names from ci.yml)
- **Require conversation resolution**: yes
- **Require signed commits**: optional (recommended for high-security)
- **Do not allow bypassing**: yes (even admins go through PRs)
- **Allow force pushes**: no
- **Allow deletions**: no

For solo projects, you can relax approvals but keep status checks required.

---

## Issue Templates

### Bug Report

```yaml
# .github/ISSUE_TEMPLATE/bug_report.yml
name: Bug Report
description: Report a bug or unexpected behavior
labels: ["bug", "triage"]
body:
  - type: markdown
    attributes:
      value: |
        Thanks for reporting! Please fill in the details below.

  - type: textarea
    id: description
    attributes:
      label: Description
      description: What happened? What did you expect?
    validations:
      required: true

  - type: textarea
    id: reproduce
    attributes:
      label: Steps to Reproduce
      description: Minimal steps to reproduce the issue
      placeholder: |
        1. Install package version X
        2. Run command Y
        3. See error Z
    validations:
      required: true

  - type: textarea
    id: expected
    attributes:
      label: Expected Behavior
      description: What should have happened instead?
    validations:
      required: true

  - type: input
    id: version
    attributes:
      label: Package Version
      placeholder: "0.1.0"
    validations:
      required: true

  - type: dropdown
    id: os
    attributes:
      label: Operating System
      options:
        - Linux
        - macOS
        - Windows
    validations:
      required: true

  - type: input
    id: python-version
    attributes:
      label: Python Version
      placeholder: "3.12"
    validations:
      required: true

  - type: textarea
    id: logs
    attributes:
      label: Error Output / Logs
      description: Paste any relevant logs or error messages
      render: shell
```

### Feature Request

```yaml
# .github/ISSUE_TEMPLATE/feature_request.yml
name: Feature Request
description: Suggest a new feature or improvement
labels: ["enhancement"]
body:
  - type: textarea
    id: problem
    attributes:
      label: Problem
      description: What problem does this solve?
    validations:
      required: true

  - type: textarea
    id: solution
    attributes:
      label: Proposed Solution
      description: How should it work?
    validations:
      required: true

  - type: textarea
    id: alternatives
    attributes:
      label: Alternatives Considered
      description: Other approaches you've thought about
    validations:
      required: false
```

### Config to hide blank issues

```yaml
# .github/ISSUE_TEMPLATE/config.yml
blank_issues_enabled: false
contact_links:
  - name: Question / Discussion
    url: https://github.com/{org}/{package_name}/discussions
    about: Ask questions in Discussions instead of filing issues
```

---

## PR Template

```markdown
<!-- .github/PULL_REQUEST_TEMPLATE.md -->
## Summary

Brief description of changes.

## Changes

- What was changed and why

## Related Issues

Closes #{issue_number}

## Checklist

- [ ] Tests pass locally (`pytest`)
- [ ] Linting passes (`ruff check . && ruff format --check .`)
- [ ] Type checking passes (`mypy src/`)
- [ ] Changelog fragment added (`changelog.d/{issue}.{type}.md`)
- [ ] Documentation updated (if applicable)
```

---

## Labels

Create these labels for consistent issue/PR tracking:

```
# Category labels
bug           #d73a4a    Something isn't working
enhancement   #a2eeef    New feature or request
documentation #0075ca    Documentation improvements
breaking      #e11d48    Breaking change
security      #ff0000    Security vulnerability

# Status labels
triage        #fbca04    Needs triage
in-progress   #1d76db    Work in progress
blocked       #b60205    Blocked by dependency
wontfix       #ffffff    Will not be fixed

# Priority labels
priority:high   #d93f0b  High priority
priority:low    #c5def5  Low priority

# Release labels
release:rc      #5319e7  Release candidate
release:final   #0e8a16  Final release
```

Create with GitHub CLI:

```bash
# Example: create all labels
gh label create "bug" --color "d73a4a" --description "Something isn't working"
gh label create "enhancement" --color "a2eeef" --description "New feature or request"
gh label create "documentation" --color "0075ca" --description "Documentation improvements"
gh label create "breaking" --color "e11d48" --description "Breaking change"
gh label create "security" --color "ff0000" --description "Security vulnerability"
gh label create "triage" --color "fbca04" --description "Needs triage"
gh label create "in-progress" --color "1d76db" --description "Work in progress"
gh label create "blocked" --color "b60205" --description "Blocked by dependency"
gh label create "priority:high" --color "d93f0b" --description "High priority"
gh label create "priority:low" --color "c5def5" --description "Low priority"
gh label create "release:rc" --color "5319e7" --description "Release candidate"
gh label create "release:final" --color "0e8a16" --description "Final release"
```

---

## CODEOWNERS

```
# .github/CODEOWNERS
# Default owners for everything
*       @{org}/{team-name}

# Specific paths (optional)
# /docs/  @{org}/docs-team
```

CODEOWNERS requires branch protection with "Require review from Code Owners" enabled.

---

## Repository Settings

Recommended settings (Settings → General):

### Features

- **Wikis**: off (use docs/ in repo instead)
- **Issues**: on
- **Discussions**: on (for questions, not bugs)
- **Projects**: optional

### Pull Requests

- **Allow merge commits**: yes
- **Allow squash merging**: yes (default for most PRs)
- **Allow rebase merging**: yes
- **Always suggest updating PR branches**: yes
- **Automatically delete head branches**: yes (clean up after merge)

### Environments

Create two environments for the publish workflow:

**`testpypi`**:

- No protection rules needed (RCs can deploy freely)
- Add PyPI trusted publisher for this environment

**`production`**:

- Required reviewers: add yourself / team leads
- Wait timer: 0 (manual approval is enough)
- Deployment branches: tags only (`v*`)
- Add PyPI trusted publisher for this environment

---

## Dependabot

```yaml
# .github/dependabot.yml
version: 2
updates:
  # Python dependencies
  - package-ecosystem: "pip"
    directory: "/"
    schedule:
      interval: "weekly"
    labels:
      - "dependencies"
    open-pull-requests-limit: 10

  # GitHub Actions
  - package-ecosystem: "github-actions"
    directory: "/"
    schedule:
      interval: "weekly"
    labels:
      - "dependencies"
      - "ci"
```
