---
type: Skill
name: battery-quality-science
title: Quality SPC, FMEA, and Falsifiability Host Skill
description: Run deterministic SPC Cp/Cpk capability checks, AIAG-VDA FMEA Action Priority scoring, and Popperian SCI-R001 falsifiability verification.
tags: [tqr, battery, quality, spc, fmea, science]
status: draft
generated: { by: "agent:w4-batteries-a", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
pack_protocol: harness-pack/v1.1
---

# Battery Quality and Science Host Skill

Ground engineering evaluations in quantitative capability metrics and falsifiable hypotheses.

## Steps

1. Supply numeric measurements and `[lsl, usl]` bounds to `battery_quality_science_check` under `spc` to evaluate `Cp`, `Cpk`, and capability tier.
2. Score release hazards under `fmea` (`severity`, `occurrence`, `detection` in `1..10`) and mitigate every `HIGH` action priority.
3. Pass experimental claims under `claim` to enforce `SCI-R001` falsifiability before publishing benchmark conclusions.

## Guardrails

- Reject unfalsifiable claims lacking an explicit refutation threshold or test procedure.
- Treat any `Cpk < 1.33` as requiring process tuning before declaring stability.
- Keep all quality reports and host assets strictly at or below `8000` characters.
