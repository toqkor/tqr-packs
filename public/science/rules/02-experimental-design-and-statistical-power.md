---
type: Rule
trigger: "On any experimental design, statistical test, power calculation, or quantitative claim"
description: "SRB-02: 20 rules (SCI-R021..SCI-R040) governing pre-registration, statistical power, equivalence testing, multiplicity, and missing data."
tags: [science, rules, statistics, power, experimental-design, tost]
status: stable
generated: { by: "agent:sci-domain-core", at: "2026-12-15T14:15:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: rules
x-tqr-version: "2027.01.03"
---

# SRB-02: Experimental Design & Statistical Power (`SCI-R021..SCI-R040`)

- `SCI-R021`: Lock primary endpoint, alpha, and stopping rules in pre-registration before data access.
- `SCI-R022`: Enforce target power `1 - beta >= 0.80` for primary confirmatory hypotheses.
- `SCI-R023`: Define Smallest Effect Size of Interest (SESOI) prior to sample-size calculation.
- `SCI-R024`: Never interpret `p > 0.05` as proof of null; run `TOST` equivalence against SESOI.
- `SCI-R025`: Report effect sizes with 95% confidence intervals alongside exact `p`-values.
- `SCI-R026`: Report absolute risk difference (ARD) and NNT alongside relative risk or odds ratios.
- `SCI-R027`: Control FWER (Holm-Bonferroni) or FDR (Benjamini-Hochberg) for multiple testing.
- `SCI-R028`: Ban HARKing (Hypothesizing After Results are Known) in confirmatory reports.
- `SCI-R029`: Ban selective outcome reporting and undisclosed researcher degrees of freedom.
- `SCI-R030`: Preserve continuous variables; never dichotomize by median split without clinical cutoff.
- `SCI-R031`: Account for clustering/nesting (ICC, mixed models, cluster-robust SEs) in hierarchical data.
- `SCI-R032`: Classify missingness mechanism (`MCAR`, `MAR`, `MNAR`) before imputation.
- `SCI-R033`: Use multiple imputation or FIML over complete-case deletion when data are `MAR`.
- `SCI-R034`: Run intention-to-treat (ITT) as primary analysis in randomized trials; report per-protocol as secondary.
- `SCI-R035`: Verify distributional, homoscedasticity, and independence assumptions of parametric estimators.
- `SCI-R036`: Use robust or non-parametric estimators when heavy tails or outliers violate normality.
- `SCI-R037`: Disclose all interim looks and apply alpha-spending functions (O'Brien-Fleming) for sequential trials.
- `SCI-R038`: Never compute post-hoc observed power from a non-significant `p`-value.
- `SCI-R039`: Separate exploratory subgroup analyses from pre-specified interaction tests.
- `SCI-R040`: Report exact sample denominators (`N` screened, randomized, analyzed) per CONSORT/STROBE.
