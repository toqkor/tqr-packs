# Normative Technical Specification (`tqr-domain-software-factory` `v2.0.0`)

This specification defines the domain-agnostic 7-stage `ofs/v1` conveyor, fail-closed 4-surface egress gate, Forge staging rules, Orbit drift algorithm, Portfolio scoring model, Prototype catalog router, Elastic Pod DAG scheduler, and `HarnessPackSpec` contracts for `tqr-domain-software-factory v2.0.0`.

## 1. Seven-Stage `ofs/v1` Conveyor (`evaluate_conveyor`)

Stages execute in strict sequential order: `intake`, `spec`, `qloom-wave`, `implement`, `holdout-qa`, `doc-publish`, `release`. The first failing stage halts progression immediately, triggers `AndonQuarantine(quarantined=True, stage=<failed>, action="HALT_AND_QUARANTINE")`, and seals a deterministic SHA-256 `EvidenceBundle`.

## 2. Fail-Closed 4-Surface Egress Gate (`evaluate_egress_gate`)

Public egress requires all four surfaces to pass simultaneously plus an open public release policy:

| Surface / Gate | Requirement |
| :--- | :--- |
| `allowlist` | Every tracked file matches `PUBLISH_ALLOWLIST.toml` |
| `secrets` | Zero credentials, bot handles, or high-entropy keys appear |
| `clean_room` | Zero static private imports, Cyrillic chars, or private identifiers appear |
| `docs_receipt` | Documentation audit passes Eloquence (`>= 80.0`) and Gate-0 checks |
| `quarantine_policy` | `private_quarantined == false` and `allow_public_release == true` |

Any failure returns `decision = "DENY_EGRESS"` and triggers `AndonQuarantine`.

## 3. Forge, Orbit, Portfolio, and Prototype Contracts

- **Local Forge Staging (`validate_forge_stage`):** Validates `org_slug` and `repo_name` against `^[a-z0-9][a-z0-9_-]{1,63}$`, checks `visibility in {"public", "private"}`, requires `factory.yaml` and `pack.toml`, and blocks public visibility when `allow_public_release == false`.
- **Orbit Drift Analyzer (`analyze_orbit_drift`):** Partitions expected vs actual digest maps into `matched`, `drifted`, `missing`, and `extra`. `in_sync` equals `true` strictly when `drift_count == 0`.
- **Portfolio Health Scorer (`score_portfolio_health`):** Awards `30` points for passing tests, `20` for clean lint, `20` for strict types, `20` for publish audit, and `10` for documentation score `>= 80.0`. Repositories below `80.0` enter `at_risk_repos`.
- **Prototype Catalog Router (`route_prototype_catalog`):** Filters caller-supplied catalog records by optional category and ranks keyword hits deterministically with zero hardcoded private entries.

## 4. Elastic Pod Bernstein-Disjoint DAG Coordinator (`coordinate_elastic_pod`)

`coordinate_elastic_pod(tasks)` computes topological waves using Kahn's algorithm and checks every task pair `(A, B)` within each concurrent wave for three Bernstein hazards:

- Write-Write conflict: `W(A) & W(B) != empty`
- Read-Write conflict: `R(A) & W(B) != empty`
- Write-Read conflict: `W(A) & R(B) != empty`

`valid` equals `true` strictly when the graph stays acyclic (`dag_acyclic == true`), every parallel wave stays Bernstein-disjoint (`bernstein_disjoint == true`), and zero task reference errors exist.

## 5. HarnessPack v1 Hook Surface

| Hook | Contract |
| :--- | :--- |
| `register_cli_commands` | Mounts `factory`, `forge`, `orbit`, `portfolio`, `prototypes` (`status`, `check`, `--json`) |
| `register_mcp_tools` | Exposes `factory_conveyor_status`, `forge_stage_check`, `factory_egress_gate` |
| `register_fastapi_routers` | Returns `[("software-factory", router)]` serving `/status`, `/conveyor`, `/egress` |
| `register_workbench_views` | Returns `id: "pack-software-factory"`, `route: "#view=pack-software-factory"`, `endpoint: "/api/v1/packs/software-factory/status"` |
| `register_palace_wings` | Returns `id: "software_factory"` with `tunnels: ["artifacts", "coding", "quality"]` |
| `register_host_assets` | Declares `skills/software-factory/SKILL.md` and `rules/software-factory-governance.md` (`<= 8000` chars) |
| `register_factory_lines` | Returns `packs-public-fleet` (`ofs/v1`, public) |
| `register_workflows` | Returns `harness_pack_conveyor` (`workflows/software_factory_flow.yaml`) |
| `register_data_vaults` | Returns `software-factory-evidence-vault` (`vaults/software_factory`) |

See [Usage and Examples](USAGE_AND_EXAMPLES.md) for runnable client recipes.
