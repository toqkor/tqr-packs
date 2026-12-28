---
type: Skill
name: science
title: "Scientific Rigor Host Skill"
description: "Compact host IDE skill for SCI-R001 falsifiability, VanderWeele E-values, edition checks, and TOST abstention."
tags: [tqr, science, host-skill]
status: draft
generated: { by: "agent:w4-packs-ops", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
---

# Scientific Rigor Skill (`science`)

Run deterministic epistemic and causal checks through `tqr science` CLI subcommands or the `science_verify` and `science_evalue` MCP tools.

## Primary Commands

- `tqr science falsifiability --hypothesis "..." --falsifier "..." --json`
- `tqr science causal --rr 2.5 --ci-low 1.6 --json`
- `tqr science edition-check --text "ICD-11, DSM-5-TR, PRISMA 2020, CONSORT 2025" --json`
- `tqr science tost --diff 0.01 --se 0.04 --lower -0.15 --upper 0.15 --json`

## Epistemic Gates

1. Enforce `SCI-R001`: every empirical claim states an explicit refutation condition and observable metric.
2. Quarantine any study citing superseded editions (`ICD-10`, `DSM-IV`, `PRISMA 2009`, `CONSORT 2010`).
3. Compute VanderWeele `E-value` sensitivity before asserting causal resilience against unmeasured confounders.
4. Assign one of four explicit abstention states: `VERIFIED`, `UNVERIFIED`, `QUARANTINED`, or `INCONCLUSIVE`.

Read [../../docs/SPECIFICATION.md](../../docs/SPECIFICATION.md) for normative formulas.
