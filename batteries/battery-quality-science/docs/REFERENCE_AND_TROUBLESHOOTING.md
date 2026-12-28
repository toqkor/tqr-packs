# Reference and Troubleshooting (`battery-quality-science`)

This document defines the SPC capability formulas, FMEA Action Priority thresholds, `SCI-R001` falsifiability rules, MCP schema, and troubleshooting table for `battery-quality-science` (`v2.0.0`).

## Specification Contracts

### SPC Capability Equations (`compute_spc_capability`)

Given observations `x_1..x_N` (`N >= 2`) and specification bounds `LSL < USL`:

- `mean = sum(x) / N`
- `std_dev = sqrt(sum((x_i - mean)^2) / (N - 1))`
- `Cp = (USL - LSL) / (6 * std_dev)`
- `Cpu = (USL - mean) / (3 * std_dev)`
- `Cpl = (mean - LSL) / (3 * std_dev)`
- `Cpk = min(Cpu, Cpl)`

| `Cpk` Threshold | Capability Tier |
| :--- | :--- |
| `Cpk >= 1.67` | `world_class` |
| `1.33 <= Cpk < 1.67` | `capable` |
| `1.00 <= Cpk < 1.33` | `marginal` |
| `Cpk < 1.00` | `incapable` |

### FMEA Action Priority Rules (`evaluate_fmea_action_priority`)

Inputs `severity (S)`, `occurrence (O)`, and `detection (D)` must each lie within integer range `1..10`, with `RPN = S * O * D`. Classification follows AIAG-VDA 2019 Action Priority strictly without legacy RPN cutoffs (aligned identically with `public/quality`):

| Priority | Code | Triggering Condition (AIAG-VDA 2019) |
| :--- | :---: | :--- |
| `HIGH` | `H` | `(S >= 9 and (O >= 4 or (O >= 2 and D >= 5)))` or `(S in (7, 8) and (O >= 6 or (O >= 4 and D >= 5)))` or `(S in (5, 6) and (O >= 8 or (O in (6, 7) and D >= 7)))` |
| `MEDIUM` | `M` | Not `HIGH`, and `(S >= 9 and O in (2, 3) and D <= 4)` or `(S in (7, 8) and ((O in (4, 5) and D <= 4) or (O in (2, 3) and D >= 5)))` or `(S in (5, 6) and ((O in (6, 7) and D <= 6) or (O in (4, 5) and D >= 5)))` or `(S in (2, 3, 4) and O >= 8 and D >= 5)` |
| `LOW` | `L` | All remaining valid `(S, O, D)` tuples |

### Popperian Falsifiability (`SCI-R001`)

Every scientific or engineering claim must supply four elements (`hypothesis`, `metric` or `prediction`, `falsification_criterion`, and `test_procedure` or `null_condition`) and contain zero unfalsifiable absolutes (`always works`, `cannot fail`, `proves beyond doubt`, `never fails`).

## MCP Tool Schema (`battery_quality_science_check`)

```json
{
  "type": "object",
  "properties": {
    "spc": {
      "type": "object",
      "required": ["samples", "lsl", "usl"],
      "properties": {
        "samples": { "type": "array", "items": { "type": "number" } },
        "lsl": { "type": "number" },
        "usl": { "type": "number" }
      }
    },
    "fmea": {
      "type": "object",
      "required": ["severity", "occurrence", "detection"],
      "properties": {
        "severity": { "type": "integer", "minimum": 1, "maximum": 10 },
        "occurrence": { "type": "integer", "minimum": 1, "maximum": 10 },
        "detection": { "type": "integer", "minimum": 1, "maximum": 10 }
      }
    },
    "claim": { "type": "object" }
  },
  "additionalProperties": false
}
```

### Configuration Keys

`battery-quality-science` reads zero host environment variables and installs zero third-party packages. Declarative metadata lives in [pack.toml](../pack.toml) and [factory.yaml](../factory.yaml).

## Troubleshooting Matrix

| Symptom | Root Cause | Fix |
| :--- | :--- | :--- |
| `compute_spc_capability` raises `ValueError` on `samples` | Fewer than `2` numbers or `lsl >= usl` passed | Supply at least `2` finite numeric samples with `lsl < usl` |
| `compute_spc_capability` returns `zero_variance: true` | Every observation holds the exact same value (`std_dev == 0`) | Check measurement precision or report whether the constant mean sits inside `[lsl, usl]` |
| `evaluate_fmea_action_priority` raises `ValueError` | Rating sits outside integer range `1..10` | Pass integers from `1` through `10` for `severity`, `occurrence`, and `detection` |
| `check_popperian_falsifiability` fails with `SCI-R001_UNFALSIFIABLE_PHRASE` | Claim uses absolute certainty language such as `"cannot fail"` | State a bounded, measurable prediction alongside a refutation threshold |
| `check_popperian_falsifiability` fails with `SCI-R001_MISSING_FALSIFICATION_CRITERION` | Claim omits the observable condition that would disprove it | Add a concrete numeric or boolean `falsification_criterion` field |
