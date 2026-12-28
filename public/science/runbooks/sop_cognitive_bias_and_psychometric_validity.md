---
type: Reference
title: "SOP: Cognitive Bias & Psychometric Validity Audit"
description: "Step-by-step SOP for COSMIN reliability, CFA/invariance verification, blinding/expectancy controls, and ICD-11/DSM-5-TR freshness."
tags: [science, runbook, sop, psychometrics, cosmin, icd11, dsm5tr]
status: stable
generated: { by: "agent:sci-domain-core", at: "2026-12-15T14:20:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: runbooks
x-tqr-version: "2027.01.03"
---

# SOP: Cognitive Bias & Psychometric Validity

1. **Edition & Construct Guard (`ScientificEditionAndFreshnessGuard`):** Verify `ICD-11` / `DSM-5-TR` edition tags and separate `RDoC` constructs from clinical diagnoses (`SCI-R071..R073`).
2. **Reliability & Structural Validity:** Check McDonald's $\omega$, test-retest `ICC`, and independent-sample `CFA` fit (`CFI >= 0.95`, `RMSEA <= 0.06`) (`SCI-R062..R064`).
3. **Invariance & Bias Controls:** Verify configural/metric/scalar invariance before group comparisons; check `HTMT < 0.85` and floor/ceiling effects (`SCI-R065..R066`, `SCI-R076`).
4. **Experimental Hygiene:** Confirm blinding, active expectancy controls, attention-check disclosures, and WEIRD generalization caveats (`SCI-R068..R070`).
5. **Inter-Rater & Causal Guard:** Require qualitative coding $\kappa \ge 0.75$ and block causal claims from single-session correlational surveys (`SCI-R075`, `SCI-R080`).
