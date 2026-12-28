---
type: Reference
title: "Replication Ledgers and Negative Results Vault"
description: "Append-only ledger architecture for tracking direct/conceptual replications, null findings, and retraction cascades."
tags: [science, memory, replication, negative_results, retraction]
status: stable
generated: { by: "sci-subsystems", at: "2026-12-15T14:00:00Z" }
verified: []
stale_after: "2027-06-15"
---

# Replication Ledgers & Negative Results Vault

## 1. Combating the File-Drawer Effect
- **Mandatory Null Logging:** Every preregistered analysis—positive, null, or inconclusive—must be recorded in the ledger with exact sample size, effect size, and 95% CI.
- **Direct vs. Conceptual Replication:** Distinguish exact protocol reproductions (testing reliability) from conceptual extensions (testing generalizability).

## 2. Retraction & Erratum Cascade
- Maintain a **Retraction Watch / Crossref** check before synthesizing claims.
- When a foundational paper is retracted or corrected, mark its FDO node `retracted` / `superseded` and flag all downstream dependent synthesis notes for re-adjudication.
