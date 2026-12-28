---
type: Knowledge
kind: canon-rulebook
rulebook_id: SRB-02
title: "SRB-02: Experimental Design & Statistical Power (SCI-R021..SCI-R040)"
status: draft
verified: []
---

# SRB-02: Experimental Design & Statistical Power

- `SCI-R021` [error]: Lock primary endpoint, alpha, and stopping rules in pre-registration before data access.
- `SCI-R022` [error]: Enforce target power `1 - beta >= 0.80` for primary confirmatory hypotheses.
- `SCI-R023` [error]: Define Smallest Effect Size of Interest (SESOI) prior to sample-size calculation.
- `SCI-R024` [error]: Never interpret `p > 0.05` as proof of null; run `TOST` equivalence against SESOI.
- `SCI-R025` [error]: Report effect sizes with 95% confidence intervals alongside exact `p`-values.
- `SCI-R026` [error]: Report absolute risk difference (ARD) and NNT alongside relative risk or odds ratios.
- `SCI-R027` [error]: Control FWER (Holm-Bonferroni) or FDR (Benjamini-Hochberg) for multiple testing.
- `SCI-R028` [error]: Ban HARKing (Hypothesizing After Results are Known) in confirmatory reports.
- `SCI-R029` [error]: Ban selective outcome reporting and undisclosed researcher degrees of freedom.
- `SCI-R030` [error]: Preserve continuous variables; never dichotomize by median split without clinical cutoff.
- `SCI-R031` [error]: Account for clustering/nesting (ICC, mixed models, cluster-robust SEs) in hierarchical data.
- `SCI-R032` [error]: Classify missingness mechanism (`MCAR`, `MAR`, `MNAR`) before imputation.
- `SCI-R033` [error]: Use multiple imputation or FIML over complete-case deletion when data are `MAR`.
- `SCI-R034` [error]: Run intention-to-treat (ITT) as primary analysis in randomized trials; report per-protocol as secondary.
- `SCI-R035` [error]: Verify distributional, homoscedasticity, and independence assumptions of parametric estimators.
- `SCI-R036` [error]: Use robust or non-parametric estimators when heavy tails or outliers violate normality.
- `SCI-R037` [error]: Disclose all interim looks and apply alpha-spending functions (O'Brien-Fleming) for sequential trials.
- `SCI-R038` [error]: Never compute post-hoc observed power from a non-significant `p`-value.
- `SCI-R039` [error]: Separate exploratory subgroup analyses from pre-specified interaction tests.
- `SCI-R040` [error]: Report exact sample denominators (`N` screened, randomized, analyzed) per CONSORT/STROBE.
