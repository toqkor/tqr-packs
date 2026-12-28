---
type: Rule
title: Quantitative Quality and Popperian Falsifiability Rule
description: Enforce deterministic SPC Cp/Cpk capability checks, strict AIAG-VDA 2019 FMEA Action Priority, and Popperian SCI-R001 falsifiability.
trigger: model_decision
globs: "tests/**/*.py, docs/**/*.md, **/benchmarks/**/*"
status: draft
tags: [rule, battery, quality, spc, fmea, science]
generated: { by: "agent:w10-batteries-12-unify", at: "2026-12-25T10:50:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: Quantitative Quality and Popperian Falsifiability (`battery-quality-science`)

1. **Measure Process Capability Deterministically:** Compute `Cp` and `Cpk` from at least `2` finite observations against explicit `[lsl, usl]` bounds before claiming process stability.
2. **Escalate HIGH FMEA Priorities:** Score major failure modes across `severity`, `occurrence`, and `detection` (`1..10`); block release sign-off until `HIGH` risks have verified mitigations.
3. **Enforce `SCI-R001` Falsifiability:** State a concrete `hypothesis`, observable `metric`, explicit `falsification_criterion`, and repeatable `test_procedure` for every empirical claim.
4. **Eliminate Absolute Certainty Phrasing:** Strip tautological claims (`always works`, `cannot fail`, `proves beyond doubt`) from benchmark reports and engineering reviews.
5. **Preserve Pure-Stdlib Reproducibility:** Keep starter quality calculations deterministic across platforms with zero floating-point randomness.
