---
type: Reference
title: "Runbook - Markov Drift, Convergence, and Orthography Audit"
description: "Operational runbook for executing orthography checks, idempotent convergence checks, and Markov bigram terminology-drift audits."
tags: [tqr, linguistics, runbook, markov, convergence, orthography]
status: draft
generated: { by: "agent:w11-pub-corpora-b", at: "2026-12-25T12:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Runbook: Markov Drift, Convergence, and Orthography Audit

## Procedure

1. **Check orthography, typography, and CNL active voice:**
   ```bash
   tqr orthography check --file README.md --strict --json
   ```
2. **Verify idempotent normalization and exception-depth preservation:**
   ```bash
   tqr convergence verify \
     --anchor "Operators MUST verify receipts unless an emergency halt applies." \
     --candidate "Operators MUST verify receipts unless an emergency halt applies." \
     --json
   ```
   Confirm `passed == true`, `idempotent == true`, and `exception_depth_preserved == true`.
3. **Measure Markov bigram terminology drift:**
   ```bash
   tqr orthography drift --threshold 0.35 --json
   ```
   Confirm `drift_detected == false` (`js_divergence < 0.35`).
