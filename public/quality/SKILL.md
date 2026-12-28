---
name: quality
type: Skill
title: "tqr-domain-quality Agent Skill"
description: "Operate deterministic SPC, FMEA Action Priority, AIAG MSA, CoQ PAF, Kingman flow metrics, and ISO 9001:2015+Amd 1:2024 edition checks through harness-pack/v1."
tags: [tqr, harness-pack, quality, spc, fmea, msa, coq, iso]
status: draft
generated: { by: "agent:w4-packs-ops", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
---

# `tqr-domain-quality` Agent Skill (`v2.0.0`)

Use this skill whenever an engineering or audit task computes capability metrics, evaluates failure risk, validates gage variation, analyzes quality costs, models queue delay, or audits ISO standard citations.

## When to Use

- Calculating `Cp`, `Cpu`, `Cpl`, and `Cpk` capability ratios before approving process changes.
- Grading Failure Modes and Effects Analysis triples `(S, O, D)` into AIAG-VDA 2019 Action Priority (`H`, `M`, `L`).
- Verifying measurement system repeatability and reproducibility (`%GRR < 10%` and `ndc >= 5`).
- Quantifying Prevention-Appraisal-Failure (`CoQ%`, `COPQ%`) economics or Kingman queue saturation (`rho <= 0.85`).
- Screening specifications and SOPs with `StandardEditionGuard` to reject repealed editions (`ISO 9001:2008`, `ISO 19011:2003`, `OHSAS 18001`).

## Ordered Workflow

1. Run `tqr quality iso --text "<citation>" --json` first so repealed editions fail fast before downstream work starts.
2. Execute the relevant deterministic calculator through CLI (`tqr quality {spc,fmea,msa,coq,flow} --json`) or MCP (`quality_compute`).
3. Block release transitions whenever FMEA Action Priority equals `H`, `%GRR >= 10%`, `ndc < 5`, `Cpk < 1.33`, or `StandardEditionGuard` flags a repealed edition.
4. Consult [docs/SPECIFICATION.md](docs/SPECIFICATION.md) for formula invariants and [docs/TROUBLESHOOTING_AND_DEBUGGING.md](docs/TROUBLESHOOTING_AND_DEBUGGING.md) for diagnostic recovery.

## Agent Rules

- Cite `ISO 9001:2015+Amd 1:2024` rather than bare `ISO 9001:2015` when addressing organizational context or stakeholder requirements.
- Pass `--json` on every CLI invocation so automated verifiers parse exact numeric fields without regex scraping.
- Keep `author != verifier` strict across all OKF documents and leave `verified: []` for independent review.
