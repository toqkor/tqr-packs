---
type: Rule
trigger: "On any cognitive, behavioral, psychological, or psychometric task"
description: "SRB-04: 20 rules (SCI-R061..SCI-R080) enforcing COSMIN psychometrics, measurement invariance, blinding, and ICD-11/DSM-5-TR freshness."
tags: [science, rules, cognitive, psychometrics, cosmin, icd11, dsm5tr]
status: stable
generated: { by: "agent:sci-domain-core", at: "2026-12-15T14:15:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: rules
x-tqr-version: "2027.01.03"
---

# SRB-04: Cognitive Bias & Psychometric Validity (`SCI-R061..SCI-R080`)

- `SCI-R061`: Define latent constructs operationally before selecting or adapting measurement scales.
- `SCI-R062`: Prefer McDonald's omega (`omega`) over Cronbach's `alpha` when tau-equivalence fails.
- `SCI-R063`: Report test-retest reliability (`ICC`) with exact retest interval for longitudinal instruments.
- `SCI-R064`: Validate factor structure via CFA on an independent sample from EFA (`CFI >= 0.95`, `RMSEA <= 0.06`).
- `SCI-R065`: Establish configural, metric, and scalar invariance before cross-group mean comparisons.
- `SCI-R066`: Verify convergent and discriminant validity (HTMT < 0.85, AVE) per `COSMIN`.
- `SCI-R067`: Guard against common-method bias when predictor and outcome share self-report source.
- `SCI-R068`: Implement active expectancy-matched controls and blinding in behavioral interventions.
- `SCI-R069`: Include manipulation and attention checks; disclose exact exclusion counts.
- `SCI-R070`: Flag WEIRD sample constraints before generalizing cognitive findings globally.
- `SCI-R071`: Enforce `DSM-5-TR` and `ICD-11` edition tags (`ScientificEditionAndFreshnessGuard`).
- `SCI-R072`: Ban citing `DSM-IV` or `ICD-10` as current clinical criteria without explicit legacy mapping.
- `SCI-R073`: Separate dimensional `RDoC` research constructs from categorical clinical diagnoses.
- `SCI-R074`: Guard against base-rate neglect in diagnostic screening and Bayes-factor interpretation.
- `SCI-R075`: Guard against confirmation bias and availability cascade in qualitative coding; require inter-rater `kappa >= 0.75`.
- `SCI-R076`: Report floor and ceiling effects (`>= 15%` at extremes) for psychometric instruments.
- `SCI-R077`: Verify linguistic and cultural adaptation (forward-back translation, cognitive interviewing) for translated scales.
- `SCI-R078`: Never infer individual clinical diagnosis from group-level screening thresholds.
- `SCI-R079`: Account for practice/learning effects and regression to the mean in repeated cognitive testing.
- `SCI-R080`: Abstain from causal claims about cognitive mechanisms from single-session correlational surveys.
