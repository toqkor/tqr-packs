---
type: Standard
title: "SDD Lifecycle, EARS Requirements & Merkle Ledger Standard"
description: "Normative standard for Spec-Driven Development epic bundles (`intent`, `spec`, `plan`, `tasks`, `verification`, `handoff`), EARS clause templates, and canonical SHA-256 Merkle verification."
tags: [tqr, artifacts, standard, sdd, ears, madr, merkle]
status: draft
generated: { by: "agent:w11-pub-corpora-a", at: "2026-12-25T12:40:00Z" }
verified: []
stale_after: "2027-06-25"
x-tqr-ccm-layer: standards
---

# SDD Lifecycle, EARS Requirements & Merkle Ledger Standard

## Canonical SDD Stages

| Stage | Artifact File | Purpose |
| :--- | :--- | :--- |
| `intent` | `intent.md` | Goals, non-goals, and anti-goals |
| `spec` | `spec.md` | Numbered EARS requirements (`REQ-01..REQ-N`) |
| `plan` | `plan.md` | MADR options (`>= 2`), trade-offs, rollback path |
| `tasks` | `tasks.md` | Ordered atomic work items with disjoint write sets |
| `verification` | `verification.md` | Post-edit observed outputs and command receipts |
| `handoff` | `handoff.md` | Status-tagged closure (`RESOLVED`, `PARTIAL`, `ATTEMPTED-FAILED`, `PROPOSED-NOT-TRIED`, `BLOCKED-EXTERNAL`) |

## EARS Clause Templates

- **Ubiquitous:** `The <system> shall <response>.`
- **Event-Driven:** `WHEN <trigger>, the <system> shall <response>.`
- **State-Driven:** `WHILE <state>, the <system> shall <response>.`
- **Unwanted Behavior:** `IF <fault>, THEN the <system> shall <mitigation>.`
- **Optional Feature:** `WHERE <feature is included>, the <system> shall <response>.`

## Cryptographic Seal

All files in a scope index into a sorted SHA-256 ledger combined via canonical binary SHA-256 Merkle root matching `tqr.sdk.canonical_merkle_root`.
