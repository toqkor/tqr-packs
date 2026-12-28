---
type: Rule
title: "Software Factory Governance Rule"
description: "Mandatory ofs/v1 conveyor, fail-closed 4-surface egress gate, AndonQuarantine, and Bernstein pod invariants."
trigger: model_decision
globs: "**/factory.yaml, **/pack.toml, **/PUBLISH_ALLOWLIST.toml, **/PUBLISH_RECEIPT.json, **/workflows/*.yaml"
tags: [tqr, software-factory, governance, rule]
status: draft
generated: { by: "agent:w4-packs-ops", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
---

# Software Factory Governance Rule

1. **Zero Hardcoded Private Lines:** Keep `software_factory` strictly domain-agnostic; load fleet targets dynamically from local configuration or parameters.
2. **Fail-Closed 4-Surface Egress Gate:** Require `allowlist`, `secrets`, `clean_room`, and `docs_receipt` checks to pass simultaneously before permitting external release.
3. **Quarantine Perimeter:** Reject egress unconditionally whenever `private_quarantined` equals `true` or `allow_public_release` equals `false`.
4. **Andon Stop-the-Line:** Trigger `AndonQuarantine` and emit a SHA-256 `EvidenceBundle` at the exact failing conveyor stage.
5. **Bernstein Disjointness:** Verify acyclic DAG ordering and zero overlapping write sets (`W_i & W_j == 0`) across parallel Elastic Pod tasks.
6. **Independence Invariant:** Enforce `author != verifier` on every release dossier and keep `verified: []` until independent sign-off completes.
