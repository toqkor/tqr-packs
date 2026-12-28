---
type: Skill
name: quality
title: "Quality Engineering Host Skill"
description: "Compact host IDE skill for deterministic SPC, FMEA, MSA, CoQ, flow, and ISO edition checks."
tags: [tqr, quality, host-skill]
status: draft
generated: { by: "agent:w4-packs-ops", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
---

# Quality Engineering Skill (`quality`)

Execute deterministic quality gates through `tqr quality` CLI subcommands or the `quality_compute` and `quality_edition_check` MCP tools.

## Primary Commands

- `tqr quality spc --usl 10.5 --lsl 9.5 --mean 10.0 --std 0.1 --json`
- `tqr quality fmea --severity 8 --occurrence 6 --detection 5 --json`
- `tqr quality msa --repeatability 0.04 --reproducibility 0.03 --part-variation 0.85 --json`
- `tqr quality coq --prevention 25 --appraisal 30 --internal-failure 20 --external-failure 10 --revenue 1000 --json`
- `tqr quality flow --arrival-rate 4.0 --service-rate 5.0 --wip 12.0 --json`
- `tqr quality iso --text "ISO 9001:2015+Amd 1:2024" --json`

## Release Gates

1. Require `Cpk >= 1.33` for capable production processes.
2. Require AIAG MSA `%GRR < 10%` and `ndc >= 5` before trusting gage measurements.
3. Halt release promotion whenever AIAG-VDA FMEA Action Priority equals `H`.
4. Keep queue utilization `rho <= 0.85` to prevent exponential Kingman wait inflation.
5. Reject any document citing repealed editions (`ISO 9001:2008`, `ISO 19011:2003`, `OHSAS 18001`).

Read [../../docs/SPECIFICATION.md](../../docs/SPECIFICATION.md) for full formula contracts.
