---
type: Reference
title: "Sealed Holdout & Canary Drift Audit Runbook"
description: "Step-by-step operational runbook for executing holdout SHA-256 verification, canary z-score checks, and Goodhart/risk-tier audits via CLI, MCP, and HTTP."
tags: [tqr, evals-governance, runbook, holdout, canary, audit]
status: draft
generated: { by: "agent:w11-pub-corpora-a", at: "2026-12-25T12:45:00Z" }
verified: []
stale_after: "2027-06-25"
x-tqr-ccm-layer: runbook
---

# Sealed Holdout & Canary Drift Audit Runbook

## Step 1 — Verify Sealed Holdout Integrity

```bash
tqr eval verify <suite.json> --expected-sha <sha256> --json
```

Confirm `integrity_verified: true` and `tampered: false`.

## Step 2 — Run Canary Z-Score Drift Check

```bash
tqr eval canary --metric accuracy --mean 0.95 --std 0.01 --observed 0.94 --z-threshold 2.5 --json
```

Halt promotion whenever `drift_detected: true` or `severity` is `warning`/`critical`.

## Step 3 — Audit Goodhart Divergence & Risk Tier

```bash
tqr eval rubric --author builder-1 --verifier verifier-2 --proxy 0.92 --holdout 0.89 --json
```

Confirm `author_verifier_separated: true`, `goodhart_gaming_detected: false`, and `passed: true`.

## Step 4 — Verification & Firewall Gate

```bash
pytest -q -p no:cacheprovider tests
ruff check --no-cache src tests
mypy --strict --warn-unreachable --cache-dir=/dev/null src
tqr publish-audit --strict . --json
```
