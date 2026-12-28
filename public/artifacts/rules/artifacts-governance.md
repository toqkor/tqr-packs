---
type: Rule
title: Artifacts Governance Rule
description: Mandatory SDD artifact bundle completeness, author != verifier separation, and SHA-256 Merkle ledger invariants.
trigger: model_decision
globs: "**/spec.md, **/plan.md, **/tasks.md, **/walkthrough.md, docs/**/*.md"
status: draft
tags: [rule, artifacts, governance, sdd]
generated: { by: "agent:w4-packs-eng", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
---

# Artifacts Governance Rule

1. **Stage Completeness:** Require `spec`, `plan`, and `tasks` documents before declaring an SDD epic ready for implementation.
2. **Independent Verification:** Keep `verified: []` on author-created artifacts until an independent verifier inspects them (`generated.by != verified[].by`).
3. **Immutable Receipts:** Compute and store the SHA-256 `merkle_root` via `build_artifact_ledger()` and reject handoffs with unrecorded file diffs.
4. **Hook Ceiling:** Keep every host asset under `8000` characters per [../docs/SPECIFICATION.md](../docs/SPECIFICATION.md).
