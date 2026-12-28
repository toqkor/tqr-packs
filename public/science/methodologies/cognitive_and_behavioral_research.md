---
type: Reference
title: "Cognitive & Behavioral Research Methodology"
description: "Methodological standards for cognitive science, psychometrics, construct validity, measurement invariance, and bias mitigation."
tags: [science, methodology, cognitive, behavioral, psychometrics, cosmin, validity]
status: stable
generated: { by: "agent:sci-domain-core", at: "2026-12-15T14:00:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: methodologies
x-tqr-memory-class: semantic
x-tqr-version: "2027.01.03"
---

# Cognitive & Behavioral Research Methodology

## 1. Measurement & Psychometric Validity (`COSMIN`)
- **Reliability:** Prefer McDonald's omega ($\omega$) or Intraclass Correlation Coefficient (`ICC`) over Cronbach's $\alpha$ alone when tau-equivalence is violated.
- **Construct & Structural Validity:** Verify factor structure via Confirmatory Factor Analysis (`CFA`: `CFI >= 0.95`, `RMSEA <= 0.06`, `SRMR <= 0.08`) on independent samples from Exploratory Factor Analysis (`EFA`).
- **Measurement Invariance:** Before comparing groups across culture, language, or time, establish configural, metric, and scalar invariance.

## 2. Experimental Cognitive Controls
- **Demand Characteristics & Blinding:** Use double-blind administration where feasible, active control conditions matched for expectancy, and post-experiment awareness checks.
- **Ecological & External Validity:** Explicitly flag WEIRD (Western, Educated, Industrialized, Rich, Democratic) sample constraints and laboratory-to-field generalization gaps.
- **Diagnostic Classification Guard (`ScientificEditionAndFreshnessGuard`):** Reference `ICD-11` and `DSM-5-TR` with explicit edition tags; never conflate research-domain constructs (`RDoC`) with clinical diagnostic criteria.

## 3. Cognitive Bias & Reporting Hygiene
- Guard against confirmation bias, availability cascade, base-rate neglect, and ecological fallacy when interpreting behavioral aggregates.
- Require full disclosure of excluded participants, attention-check failure rates, and all measured covariates/outcomes.
