---
type: Reference
title: "Runbook - SPC, MSA, and FMEA Capability Check"
description: "Step-by-step operational runbook for gating process releases with MSA, SPC Cpk, and AIAG-VDA 2019 FMEA Action Priority."
tags: [tqr, quality, runbook, spc, msa, fmea]
status: draft
generated: { by: "agent:w11-pub-corpora-b", at: "2026-12-25T12:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Runbook: SPC, MSA, and FMEA Capability Check

## Preconditions

- Confirm active standard editions (`tqr quality iso --text "ISO 9001:2015+Amd 1:2024" --json`).
- Verify measurement inputs (repeatability, reproducibility, part variation, specification limits).

## Procedure

1. **Validate the measurement system first:**
   ```bash
   tqr quality msa --repeatability 0.04 --reproducibility 0.03 --part-variation 0.8 --json
   ```
   Confirm `status == "ACCEPTABLE"` (`pct_grr < 10.0` and `ndc >= 5`). Stop if `status == "UNACCEPTABLE"`.
2. **Compute process capability:**
   ```bash
   tqr quality spc --usl 10.5 --lsl 9.5 --mean 10.0 --std 0.1 --json
   ```
   Confirm `capable == true` (`cpk >= 1.33`).
3. **Evaluate failure mode Action Priority:**
   ```bash
   tqr quality fmea --severity 7 --occurrence 4 --detection 4 --json
   ```
   Block release if `blocks_release == true` (`action_priority == "H"`).
4. **Record JSON receipts** in the verification log and route any `ONE_WAY_DOOR` waivers to human leadership.
