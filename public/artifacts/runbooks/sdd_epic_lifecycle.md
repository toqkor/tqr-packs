---
type: Reference
title: "SDD Epic Lifecycle & Ledger Sealing Runbook"
description: "Operational runbook for validating SDD epic bundles, generating deterministic SHA-256 Merkle ledgers, and verifying zero post-seal tampering."
tags: [tqr, artifacts, runbook, sdd, ledger, merkle]
status: draft
generated: { by: "agent:w11-pub-corpora-a", at: "2026-12-25T12:40:00Z" }
verified: []
stale_after: "2027-06-25"
x-tqr-ccm-layer: runbook
---

# SDD Epic Lifecycle & Ledger Sealing Runbook

## Step 1 — Validate Pre-Implementation Alignment

```bash
tqr artifacts validate <epic_dir> --json
```

Confirm `valid: true`, `missing_stages: []`, and zero `author != verifier` frontmatter errors before implementation begins.

## Step 2 — Generate Deterministic SHA-256 Ledger

```bash
tqr artifacts ledger <epic_dir> --json
```

Record the emitted `merkle_root` and per-file `sha256` entries into `verification.md`.

## Step 3 — Verify Post-Seal Integrity

```bash
tqr artifacts validate <epic_dir> --expected-root <merkle_root> --json
```

Any added, deleted, or modified byte fails validation deterministically with exact diff paths.

## Step 4 — Pack QA & Firewall Gate

```bash
pytest -q -p no:cacheprovider tests
ruff check --no-cache src tests
mypy --strict --warn-unreachable --cache-dir=/dev/null src
tqr publish-audit --strict . --json
```
