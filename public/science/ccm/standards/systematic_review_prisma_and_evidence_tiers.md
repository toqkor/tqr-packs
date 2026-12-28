---
type: Standard
title: Systematic Review, PRISMA 2020, GRADE, and Open Science Evidence Tiers
description: Normative standard for PRISMA 2020 reporting, Cochrane methodology, GRADE certainty ratings, COS TOP Guidelines, and Registered Reports.
tags: [science, prisma, cochrane, grade, cos-top, registered-reports, power]
status: draft
generated: { by: "antigravity:sci-deep-research", at: "2026-12-15T14:00:00Z" }
verified: []
stale_after: "2027-06-15"
tqr_version: "2027.01.03"
---

# Systematic Review, PRISMA 2020, GRADE & Evidence Tiers

## 1. Principle
Evidence synthesis and empirical evaluation in `domain:science` MUST separate *reporting transparency* (**PRISMA 2020**), *methodological rigor* (**Cochrane Handbook**), *certainty grading* (**GRADE**), and *reproducibility safeguards* (**COS TOP** & **Registered Reports**).

## 2. PRISMA 2020 & Cochrane Synthesis
- **PRISMA 2020 (`DOI:10.1136/bmj.n71`):** All systematic reviews and meta-analyses MUST document search strings, databases, inclusion/exclusion criteria, screening counts (PRISMA flow diagram), and Risk of Bias tools.
- **Cochrane Handbook (`https://training.cochrane.org/handbook`):** Syntheses of interventions must assess internal validity (RoB 2 for randomized trials, ROBINS-I for non-randomized studies) and heterogeneity (`I^2`, prediction intervals) rather than vote-counting *p*-values.

## 3. GRADE Certainty of Evidence Tiers
Rate the certainty of a body of evidence across 4 explicit tiers (`https://gdt.gradepro.org/app/handbook/handbook.html`):
- **High / Moderate / Low / Very Low:** Randomized trials start at *High*; observational studies start at *Low*.
- **Downgrade Factors (5):** Risk of bias, inconsistency, indirectness, imprecision (wide CIs / low sample size), and publication bias.
- **Upgrade Factors (3, observational):** Large magnitude of effect, plausible dose-response gradient, and residual confounding that would reduce a demonstrated effect.

## 4. COS TOP Guidelines, Registered Reports & Statistical Power
- **COS TOP Guidelines (`DOI:10.1126/science.aab2374`):** Require explicit disclosure of data, analytic code, materials, study preregistration, and analysis plans (targeting TOP Level 2+ sharing where feasible).
- **Registered Reports (`https://cos.io/initiatives/registered-reports`):** Prioritize Stage-1 In-Principle Acceptance (IPA) protocols and preregistered replications over exploratory post-hoc findings to prevent *p*-hacking and HARKing.
- **Statistical Power & PPV (`DOI:10.1371/journal.pmed.0020124`, `DOI:10.1038/nrn3475`):** Flag studies with `<80%` a priori power or small-sample "Winner's Curse" effect inflation; never treat a non-significant result (`p >= 0.05`) in an underpowered study as evidence of no effect.

## 5. Verification Gate
- Reject literature syntheses that cherry-pick single primary studies when a recent PRISMA-compliant meta-analysis or Cochrane review exists.
- Require explicit GRADE certainty labels whenever summarizing clinical, policy, or empirical intervention efficacy.
- Verify that meta-analytic syntheses report heterogeneity metrics (`I^2`, `tau^2`, or prediction intervals) and small-study/publication-bias diagnostics (e.g., funnel plots or Egger's test where applicable).

## 6. Open-Science Evidence Hierarchy
1. **Tier 1 (Highest):** Registered Reports / Cochrane / PRISMA-2020 meta-analyses of low-RoB RCTs with High GRADE certainty.
2. **Tier 2:** Individual well-powered, preregistered RCTs or TOP-compliant multi-site replications.
3. **Tier 3:** Observational cohorts with explicit DAG/sensitivity controls and Moderate/Low GRADE certainty.
4. **Tier 4 (Lowest):** Underpowered, non-preregistered, exploratory, or un-replicated single studies (flag as hypothesis-generating only).

## 7. Reporting Checklist
- State exact search date, database coverage, inclusion/exclusion rules, and screening counts.
- Disclose funding sources, conflicts of interest, and deviations from preregistered protocols.
