---
type: Standard
title: "Operational Blast-Radius Tier Envelope Standard (Evals Mirror)"
description: "Evals-wing mirror of the three-tier blast-radius envelope separating read-only evaluation, scoped mutation, and isolated untrusted execution."
tags: [tqr, evals-governance, standard, blast-radius, governance]
status: draft
generated: { by: "agent:w11-pub-corpora-a", at: "2026-12-25T12:45:00Z" }
verified: []
stale_after: "2027-06-25"
x-tqr-ccm-layer: standards
---

# Operational Blast-Radius Tier Envelope Standard (Evals Mirror)

## Blast-Radius Classification for Evaluation Runs

- **Tier 1 (Read-Only):** Inspecting transcripts, computing z-scores, verifying holdout SHA-256 digests.
- **Tier 2 (Scoped Mutation):** Adding regression cases or updating rubric definitions inside a staged workspace with receipts.
- **Tier 3 (Untrusted Execution):** Executing adversarial payloads or external tool calls under strict canary isolation plus explicit approval.
