---
name: science
type: Skill
title: "tqr-domain-science Agent Skill"
description: "Enforce Popperian SCI-R001 falsifiability, VanderWeele E-values, active scientific editions (ICD-11, DSM-5-TR, PRISMA 2020, CONSORT 2025), and TOST abstention classification."
tags: [tqr, harness-pack, science, epistemology, causality, prisma, consort, tost]
status: draft
generated: { by: "agent:w4-packs-ops", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
---

# `tqr-domain-science` Agent Skill (`v2.0.0`)

Use this skill whenever evaluating empirical hypotheses, causal identification claims, systematic review standards, diagnostic taxonomies, or equivalence tests.

## When to Use

- Auditing empirical claims against Popperian `SCI-R001` refutation criteria before running experiments.
- Computing VanderWeele `E-value` confounding sensitivity bounds for observational risk ratios.
- Screening manuscripts against `ScientificEditionAndFreshnessGuard` (`ICD-11`, `DSM-5-TR`, `PRISMA 2020`, `CONSORT 2025`).
- Running Two One-Sided Tests (`TOST`) and assigning deterministic abstention verdicts (`VERIFIED`, `UNVERIFIED`, `QUARANTINED`, `INCONCLUSIVE`).

## Ordered Workflow

1. Run `tqr science falsifiability --hypothesis "..." --falsifier "..." --json` to verify `SCI-R001` compliance.
2. Screen all standard citations through `tqr science edition-check --text "..." --json` and quarantine any superseded edition (`ICD-10`, `DSM-IV`, `PRISMA 2009`).
3. Compute `E-value` sensitivity via `tqr science causal --rr <value> --json` or MCP tool `science_evalue` before elevating observational findings.
4. Classify final evidence states using `tqr science tost --json` and read [docs/SPECIFICATION.md](docs/SPECIFICATION.md) for exact mathematical definitions.

## Agent Rules

- Separate associational `P(Y|X)` observations from interventional `P(Y|do(X))` causal statements explicitly.
- Emit `UNVERIFIED` when primary sources equal zero and `INCONCLUSIVE` when equivalence and difference tests remain unresolved.
- Preserve `author != verifier` across OKF documents and leave `verified: []` for independent verification.
