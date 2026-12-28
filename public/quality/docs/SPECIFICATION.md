# Normative Technical Specification (`tqr-domain-quality` `v2.0.0`)

This specification defines the mathematical formulas, decision boundaries, edition rules, and `HarnessPackSpec` extension contracts for `tqr-domain-quality v2.0.0`.

## 1. Statistical Process Control (`compute_spc`)

Given upper specification limit `USL`, lower specification limit `LSL` (`USL > LSL`), process mean `mu`, and positive standard deviation `sigma > 0`:

- `Cp = (USL - LSL) / (6 * sigma)`
- `Cpu = (USL - mu) / (3 * sigma)`
- `Cpl = (mu - LSL) / (3 * sigma)`
- `Cpk = min(Cpu, Cpl)`
- `sigma_level = 3 * Cpk`

| `Cpk` Range | Grade | `capable` Flag |
| :--- | :--- | :---: |
| `Cpk >= 1.67` | `WORLD_CLASS` | `true` |
| `1.33 <= Cpk < 1.67` | `CAPABLE` | `true` |
| `1.00 <= Cpk < 1.33` | `MARGINAL` | `false` |
| `Cpk < 1.00` | `INCAPABLE` | `false` |

## 2. AIAG-VDA 2019 FMEA Action Priority (`compute_fmea_ap`)

Inputs `severity`, `occurrence`, and `detection` accept strictly integers in `1..10`. The evaluator classifies triples into Action Priority `H`, `M`, or `L` and sets `blocks_release = true` whenever `action_priority == "H"`. Legacy `rpn = S * O * D` accompanies the verdict for audit traceability.

## 3. AIAG Measurement System Analysis (`compute_msa`)

Given non-negative `sigma_repeatability`, `sigma_reproducibility`, and `sigma_part` with strictly positive total variation:

- `sigma_grr = sqrt(sigma_repeatability^2 + sigma_reproducibility^2)`
- `sigma_total = sqrt(sigma_grr^2 + sigma_part^2)`
- `%GRR = (sigma_grr / sigma_total) * 100`
- `ndc = max(1, floor(1.41 * (sigma_part / sigma_grr)))` (or `999` when `sigma_grr == 0`)

Status equals `ACCEPTABLE` when `%GRR < 10.0` and `ndc >= 5`, `MARGINAL` when `%GRR <= 30.0` and `ndc >= 5`, and `UNACCEPTABLE` otherwise.

## 4. Campanella Cost of Quality PAF (`compute_coq_paf`)

Given non-negative `prevention`, `appraisal`, `internal_failure`, `external_failure`, and positive `revenue`:

- `conformance_cost = prevention + appraisal`
- `copq = internal_failure + external_failure`
- `CoQ% = ((conformance_cost + copq) / revenue) * 100`
- `COPQ% = (copq / revenue) * 100`

Health equals `OPTIMAL` for `COPQ% <= 5.0`, `ELEVATED` for `COPQ% <= 15.0`, and `CRITICAL` above `15.0`.

## 5. Kingman Queue and Little's Law (`compute_flow_metrics`)

Given positive `arrival_rate`, positive `service_rate`, and non-negative `wip`, `cv_arrival`, `cv_service`:

- Utilization `rho = arrival_rate / service_rate`
- Little's Law lead time `L = wip / arrival_rate`
- For stable systems (`rho < 1.0`), Kingman wait equals `((cv_a^2 + cv_s^2) / 2) * (rho / (1 - rho)) * (1 / service_rate)`
- Utilization guard passes strictly when `rho <= 0.85`

## 6. `StandardEditionGuard` Contract

`StandardEditionGuard.check(text)` scans text against 12 repealed pre-2015/pre-2018 standards (`ISO 9001:2008`, `ISO 9001:2000`, `ISO 9001:1994`, `ISO 19011:2003`, `ISO 19011:2011`, `OHSAS 18001`, `ISO 14001:2004`, `ISO 22000:2005`, `ISO/IEC 17025:2005`, `ISO/IEC 9126`, `ISO/IEC 25010:2011`, `ISO 31000:2009`) and 10 active editions centered on `ISO 9001:2015+Amd 1:2024`. Any repealed match sets `passed = false` and `status = "REPEALED"`.

## 7. HarnessPack v1 Hook Surface

| Hook | Contract |
| :--- | :--- |
| `register_cli_commands` | Mounts `quality` (`spc`, `fmea`, `msa`, `coq`, `flow`, `iso`) and returns `["quality"]` |
| `register_mcp_tools` | Exposes `quality_compute` and `quality_edition_check` |
| `register_fastapi_routers` | Returns `[("quality", router)]` serving `/status`, `/spc`, `/iso` |
| `register_workbench_views` | Returns `id: "pack-quality"`, `route: "#view=pack-quality"`, `endpoint: "/api/v1/packs/quality/status"` |
| `register_palace_wings` | Returns `id: "quality"` with `tunnels: ["science", "software_factory"]` |
| `register_host_assets` | Declares `skills/quality/SKILL.md` and `rules/quality-governance.md` (`<= 8000` chars) |
| `register_factory_lines` | Returns `quality-pack-line` (`ofs/v1`, public) |
| `register_workflows` | Returns `quality_flow` (`workflows/quality_flow.yaml`) |

See [Usage and Examples](USAGE_AND_EXAMPLES.md) for runnable client snippets.
