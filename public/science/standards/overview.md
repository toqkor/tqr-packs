---
type: Reference
title: "Science Standards Overview"
description: "Index of active scientific rigor standards covering statistical power, metrology alignment, PRISMA/GRADE synthesis, causal identification, and holdout evaluation."
tags: [tqr, science, standards, overview, statistics, causality, prisma, grade]
status: draft
generated: { by: "agent:w11-pub-corpora-b", at: "2026-12-25T12:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Science Standards Overview

This standard anchors cross-domain scientific verification across metrology, statistical inference, causal econometrics, and sealed evaluation harnesses.

## 1. Statistical Rigor and Metrology Alignment

- Pair experimental hypothesis tests with pre-registered sample-size power analysis, exact 95% confidence intervals, and `TOST` equivalence bounds (Smallest Effect Size of Interest, SESOI).
- Validate measurement repeatability, reproducibility, and VIM/GUM expanded uncertainty before interpreting small effect sizes.
- Guard observational estimates with VanderWeele `E-value` sensitivity bounds against unmeasured confounding.

## 2. Systematic Evidence Grading (`PRISMA 2020` and `GRADE`)

- Record deterministic identification, screening, eligibility, and inclusion counts (`PRISMA 2020`).
- Separate study-level risk of bias (`RoB 2` / `ROBINS-I`) from outcome-level certainty (`GRADE`: High, Moderate, Low, Very Low).
- Quarantine retracted studies and superseded reporting checklists (`PRISMA 2009`, `CONSORT 2010`).

## 3. Sealed Holdout Evaluation Alignment

When evaluating software or agentic benchmarks, apply Popperian falsification and statistical rigor:

- Separate training/tuning fixtures from sealed holdout oracles (`author != verifier`).
- Report multi-trial reliability (`pass@k` and `pass^k`) with confidence intervals rather than single-run cherry-picked scores.
- Abstain (`INCONCLUSIVE`) whenever sample size lacks statistical power to distinguish candidate variants.
