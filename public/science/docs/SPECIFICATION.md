# Normative Technical Specification (`tqr-domain-science` `v2.0.0`)

This specification defines the Popperian refutation rules, VanderWeele `E-value` equations, active edition registries, TOST equivalence formulas, abstention states, and `HarnessPackSpec` contracts for `tqr-domain-science v2.0.0`.

## 1. Popperian Falsifiability Guard (`SCI-R001`)

`check_falsifiability(hypothesis, falsifier, observable, threshold)` enforces explicit refutation criteria (`modus tollens`):

- `has_hypothesis`: requires at least 8 non-whitespace characters.
- `has_falsifier`: requires at least 8 characters containing an explicit refutation cue (`if`, `when`, `refute`, `falsify`, `reject`, `fails`, `exceeds`, `below`, `p <`, `alpha`).
- `tautology_flags`: scans combined text for unfalsifiable phrasing (`always true`, `cannot be disproved`, `true by definition`, `unfalsifiable`, `no possible test`).
- Verdicts: `QUARANTINED` on tautologies, `UNVERIFIED` when hypothesis or falsifier lacks content, `VERIFIED` when hypothesis, falsifier, observable, and threshold all pass, and `INCONCLUSIVE` otherwise.

## 2. VanderWeele `E-value` Calculator (`SCI-R013`)

Given strictly positive risk ratio `RR > 0`:

- For harmful exposures (`RR >= 1`), `RR_eff = RR`.
- For protective exposures (`0 < RR < 1`), `RR_eff = 1 / RR`.
- Exact point `E-value`: `E = RR_eff + sqrt(RR_eff * (RR_eff - 1))` (with `E = 1.0` when `RR_eff <= 1.0`).
- Optional confidence bound `ci_low`: yields `1.0` whenever the interval crosses the null (`1.0`), otherwise applies the same formula to the bound nearest unity.

Every response includes causal identification checklist rules `SCI-R003` (`P(Y|do(X))` vs `P(Y|X)`), `SCI-R004` (explicit DAG), `SCI-R005` (backdoor closure), and `SCI-R006` (no collider conditioning).

## 3. `ScientificEditionAndFreshnessGuard`

| Status | Recognized Standards |
| :--- | :--- |
| **Active Baselines** | `ICD-11`, `DSM-5-TR`, `PRISMA 2020`, `CONSORT 2025`, `RO-Crate 1.2`, `FAIR4RS`, `ARRIVE 2.0` |
| **Superseded (Fail-Closed)** | `ICD-10`, `ICD-9`, `DSM-IV`, `DSM-5`, `PRISMA 2009`, `CONSORT 2010`, `CONSORT 2001`, `ARRIVE 2010` |

Any superseded citation sets `passed = false`, `status = "SUPERSEDED"`, and `epistemic_status = "QUARANTINED"`.

## 4. TOST Equivalence and 4-State Abstention (`evaluate_tost_and_abstention`)

Given difference `diff`, positive standard error `se > 0`, equivalence margins `lower_bound < upper_bound`, and `0 < alpha < 0.5`:

- `z_lower = (diff - lower_bound) / se`, `p_lower = 0.5 * erfc(z_lower / sqrt(2))`
- `z_upper = (upper_bound - diff) / se`, `p_upper = 0.5 * erfc(z_upper / sqrt(2))`
- `p_tost = max(p_lower, p_upper)`, `equivalent = (p_lower < alpha) and (p_upper < alpha)`

| Condition | Verdict |
| :--- | :--- |
| Invalid edition, unfalsifiable claim, or `contradictory_sources > primary_sources` | `QUARANTINED` |
| `primary_sources == 0` | `UNVERIFIED` |
| Unresolved contradiction or neither equivalent nor statistically different | `INCONCLUSIVE` |
| Statistically equivalent or different with primary corroboration and zero contradictions | `VERIFIED` |

## 5. HarnessPack v1 Hook Surface

| Hook | Contract |
| :--- | :--- |
| `register_cli_commands` | Mounts `science` (`falsifiability`, `causal`, `edition-check`, `tost`) and returns `["science"]` |
| `register_mcp_tools` | Exposes `science_verify` and `science_evalue` |
| `register_fastapi_routers` | Returns `[("science", router)]` serving `/status`, `/verify`, `/evalue` |
| `register_workbench_views` | Returns `id: "pack-science"`, `route: "#view=pack-science"`, `endpoint: "/api/v1/packs/science/status"` |
| `register_palace_wings` | Returns `id: "science"` with `tunnels: ["quality", "evals_governance"]` |
| `register_host_assets` | Declares `skills/science/SKILL.md` and `rules/science-governance.md` (`<= 8000` chars) |
| `register_factory_lines` | Returns `science-pack-line` (`ofs/v1`, public) |
| `register_workflows` | Returns `science_flow` (`workflows/science_flow.yaml`) |

See [Usage and Examples](USAGE_AND_EXAMPLES.md) for runnable client recipes.
