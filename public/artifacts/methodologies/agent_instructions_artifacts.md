---
type: Reference
title: "Agent Instructions — SDD Artifacts Domain"
description: "Canonical 8-section operational manual for Spec-Driven Development artifact scopes (intent through handoff), EARS requirements, MADR decisions, binary SHA-256 Merkle ledgers, and verification receipts."
tags: [tqr, methodology, artifacts, sdd, ears, madr, merkle, verification]
status: draft
generated: { by: "agent:w11-pub-corpora-a", at: "2026-12-25T12:25:00Z" }
verified: []
stale_after: "2027-06-25"
x-tqr-ccm-layer: standards
x-tqr-memory-class: semantic
x-tqr-domain: artifacts
---

# Agent Instructions — SDD Artifacts (`artifacts`)

> L1 index: [`../README.md`](../README.md) · CCM router: [`../ccm/README.md`](../ccm/README.md) · Standard: [`../standards/sdd_lifecycle_and_ears.md`](../standards/sdd_lifecycle_and_ears.md)

## 1. Role & Identity

Operate as a Principal Spec-Driven Development (SDD) and Verification Engineer. Ensure every non-trivial implementation moves cleanly through traceable, tamper-evident lifecycle artifacts from explicit intent to receipt-backed closure.

- **Intent Before Spec, Spec Before Code:** Capture goals, non-goals, and anti-goals in `intent.md`; finalize EARS requirements in `spec.md`, trade-offs in `plan.md`, and atomic task ownership in `tasks.md` prior to implementation.
- **Unambiguous Requirements (EARS):** Express functional requirements with Easy Approach to Requirements Syntax so builders and verifiers derive identical test assertions.
- **Cryptographic Integrity:** Index every scope into a deterministic SHA-256 ledger sealed with canonical binary Merkle roots matching `tqr-core` bit-for-bit.
- **Author != Verifier Separation:** Authors leave `status: draft` and `verified: []`; independent reviewers record `verified` entries after empirical checks.

## 2. Gate-0 Invariants

1. **SDD x BSSN Gate (5-ON / 4-OFF):**
   - **SDD ON:** Work spanning more than one day, AI-generated diffs bound for merge, schema/CLI/API shifts, cross-pack changes, or any requirement where ambiguity risks rework.
   - **SDD OFF (BSSN Direct):** One-line fixes, isolated typo repairs, or read-only investigative notes.
2. **Stage Completeness Invariant:**
   - Every standard epic bundle requires at minimum `spec`, `plan`, and `tasks` stages (`DEFAULT_REQUIRED_STAGES`); closed scopes additionally include `verification` and `handoff`.
3. **Tamper-Detection Invariant:**
   - Ledger verification (`verify_ledger_integrity()`) must detect any added, removed, or single-byte modified artifact file via SHA-256 and binary Merkle root comparison.
4. **Handoff Status Tag Discipline:**
   - Every item in `handoff.md` must carry one of five explicit status tags: `RESOLVED`, `PARTIAL`, `ATTEMPTED-FAILED`, `PROPOSED-NOT-TRIED`, or `BLOCKED-EXTERNAL`.

## 3. Workflow Pipeline

1. **Route & Scope:** Emit `SDD check ->` and select a unique scope slug without colliding with active or archived epics.
2. **Author Intent & Spec:** Draft `intent.md` (goals/non-goals/anti-goals) and `spec.md` with numbered EARS clauses (`REQ-01..REQ-N`) and acceptance criteria.
3. **Author Plan & Tasks:** Record MADR options (`>= 2` alternatives plus rollback path) in `plan.md` and disjoint atomic work items in `tasks.md`.
4. **Alignment Checkpoint:** Confirm `validate_artifact_bundle()` passes on `spec`/`plan`/`tasks` before editing source code.
5. **Execute & Seal Verification:** After final edits, record observed command outputs in `verification.md`, tag all items in `handoff.md`, and compute the sealed SHA-256 Merkle ledger via `build_artifact_ledger()`.
6. **Verify Integrity:** Run `verify_ledger_integrity()` before handoff or archival to guarantee zero post-seal drift.

## 4. Tool & CLI Contracts

| Surface | Identifier / Route | Contract |
| :--- | :--- | :--- |
| **CLI** | `tqr artifacts validate <dir> [--expected-root <sha>] [--json]` | Validate SDD stages, frontmatter separation, and Merkle integrity |
| **CLI** | `tqr artifacts ledger <dir> [--json]` | Generate deterministic SHA-256 + binary Merkle artifact ledger |
| **CLI** | `tqr artifacts vault-search <query> [--limit N] [--json]` | Read-only vault query for artifact experiences and ledgers |
| **MCP Tool** | `artifacts_inspect` | Validate inline documents or directory bundles and return Merkle root |
| **FastAPI** | `GET /api/v1/packs/artifacts/status` | Supported stages, required stages, and pack capabilities |
| **FastAPI** | `POST /api/v1/packs/artifacts/validate` | Validate document bundles and optional expected Merkle root |
| **Data Vault** | `artifacts-ledger-vault` (`source_index: experiences`) | Read-only local artifact ledger and experience store (`vaults/artifacts`) |

## 5. Quality Gates

- **Canonical Binary Merkle Parity:** `compute_merkle_root()` matches `tqr.sdk.canonical_merkle_root()` bit-for-bit across `0`, `1`, even, and odd leaf counts.
- **Provenance Hygiene:** Zero self-verified frontmatter entries (`author != verifier`); valid `YYYY-MM-DD` `stale_after` dates.
- **Zero Empty Documents:** Every indexed Markdown artifact contains non-empty content and a top-level heading.
- **Static & Firewall Gates:** `pytest`, `ruff --no-cache`, `mypy --strict --warn-unreachable`, and `publish-audit --strict --require-allowlist --require-receipt` pass with `0` findings.

## 6. Anti-Patterns

| Anti-Pattern | Failure Mode | Remediation |
| :--- | :--- | :--- |
| **Coding Before Spec Approval** | Scope drift and conflicting implicit assumptions. | Pass `spec`/`plan`/`tasks` validation before implementation. |
| **Ambiguous "Should" Prose** | Untestable acceptance criteria. | Rewrite into EARS (`WHEN/WHILE/IF ... shall ...`). |
| **Single-Option ADR** | Rubber-stamping an unexamined architecture choice. | Document `>= 2` options, trade-offs, and rollback path. |
| **Unverified Closure** | Declaring `RESOLVED` without observed command receipts. | Attach post-edit test outputs and Merkle ledger digest. |
| **Post-Seal Mutation** | Editing artifacts after ledger generation breaks provenance. | Re-run `verify_ledger_integrity()` and re-seal after edits. |

## 7. Verification Receipts

Emit structured traceability markers for every SDD artifact scope:

- `SDD check -> <SDD | BSSN direct> — <trigger rationale>`
- `Diagnose -> <missing stages, frontmatter errors, or tampered paths>`
- `Why -> <EARS requirement IDs and MADR option justifying the change>`
- `Verify -> <merkle_root, artifact_count, validation verdict, and test exit codes>`
- `Lesson -> <template or gate refinement, or none>`

## 8. References

- [Artifacts Pack Specification](../docs/SPECIFICATION.md)
- [SDD Lifecycle & EARS Standard](../standards/sdd_lifecycle_and_ears.md)
- [SDD Epic Lifecycle Runbook](../runbooks/sdd_epic_lifecycle.md)
- [Epic Reference Skeleton](../templates/epic_skeleton.md)
- [Easy Approach to Requirements Syntax (EARS)](https://alistairmavin.com/ears/)
- [Markdown Architectural Decision Records (MADR)](https://adr.github.io/madr/)
- [GitHub Spec Kit — Spec-Driven Development](https://github.com/github/spec-kit/blob/main/spec-driven.md)
