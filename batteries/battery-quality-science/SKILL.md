---
type: Skill
name: battery-quality-science
title: Battery Quality and Science Operational Skill
description: Compute deterministic SPC Cp and Cpk capability indices, classify AIAG-VDA FMEA Action Priority, and verify Popperian falsifiability (SCI-R001) via battery_quality_science_check.
tags: [tqr, battery, quality, spc, fmea, science, falsifiability]
status: draft
generated: { by: "agent:w4-batteries-a", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
pack_protocol: harness-pack/v1.1
license: MIT
---

# `battery-quality-science` Operational Guide (`v2.0.0`)

Use `battery-quality-science` to quantify process capability, prioritize failure modes objectively, and verify scientific claims before publishing benchmarks or recommendations.

## Core Capabilities

1. **Deterministic SPC Capability (`compute_spc_capability`):** Calculates sample mean, sample standard deviation (`N - 1` denominator), `Cp`, `Cpu`, `Cpl`, `Cpk`, and capability tier (`world_class`, `capable`, `marginal`, `incapable`).
2. **FMEA Action Priority (`evaluate_fmea_action_priority`):** Scores `severity`, `occurrence`, and `detection` (`1..10`) into AIAG-VDA `HIGH`, `MEDIUM`, or `LOW` action priorities alongside `RPN = S * O * D`.
3. **Popperian Falsifiability (`check_popperian_falsifiability`, `SCI-R001`):** Verifies that every hypothesis specifies a testable claim, an observable metric or prediction, an explicit refutation threshold (`falsification_criterion`), and a repeatable `test_procedure`, while flagging unfalsifiable absolutes.

## Ordered Workflow

1. Pass numeric benchmark observations plus `[lsl, usl]` to `battery_quality_science_check` to measure `Cpk`.
2. Score high-impact release risks with `fmea` (`severity`, `occurrence`, `detection`) and mitigate every `HIGH` item before shipping.
3. Validate every empirical claim through `claim` (`SCI-R001`) before writing conclusion sections.

## Operational Invariants

- Never report capability claims from fewer than `2` observations or invalid specification limits (`lsl >= usl`).
- Never ignore `HIGH` FMEA action priorities during release readiness reviews.
- State a concrete refutation outcome for every hypothesis (`SCI-R001`).

Read [docs/REFERENCE_AND_TROUBLESHOOTING.md](docs/REFERENCE_AND_TROUBLESHOOTING.md) for exact equations, tables, and diagnostics.
