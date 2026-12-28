---
type: Skill
title: Artifacts Host Asset Skill
name: artifacts
description: Validate SDD epic bundles, enforce author != verifier metadata rules, and seal SHA-256 artifact ledgers.
status: draft
tags: [artifacts, sdd, ledger, host-asset]
generated: { by: "agent:w4-packs-eng", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
---

# Artifacts Host Skill

Run `artifacts_inspect` before closing any SDD epic or handoff milestone.

## Checklist

1. Confirm `spec`, `plan`, and `tasks` stages exist in the epic bundle.
2. Verify `generated.by` differs from every entry in `verified`.
3. Record `merkle_root` in the handoff receipt and verify zero tampered files before release.

See [../../docs/SPECIFICATION.md](../../docs/SPECIFICATION.md) for full schemas.
