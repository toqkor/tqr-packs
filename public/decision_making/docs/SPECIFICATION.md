# Normative Specification

This specification defines the deterministic algorithms, MCP tool schemas, REST endpoints, and Workbench metadata exposed by `decision_making` (`v2.0.0`).

Clear mathematical contracts prevent silent ranking drift across versions. Therefore, every solver emits sorted outputs and a canonical SHA-256 `receipt_sha256`.

## 1. Dung Grounded Argumentation (`solve_dung_grounded`)

Given a non-empty argument set `A` and directed attack edges `R` (`[attacker, target]`):

1. Initialize `S_0 = empty set`.
2. Repeat `S_{k+1} = {a in A | every attacker b of a has some c in S_k attacking b}` until `S_{k+1} == S_k`.
3. Compute `accepted = sorted(S_k)`, `rejected = sorted(targets attacked by S_k)`, and `undecided = sorted(A - accepted - rejected)`.
4. Verify `conflict_free`: no attack `(x, y)` exists with both `x` and `y` in `accepted`.

Cycles such as `("x", "y")` and `("y", "x")` resolve deterministically into `undecided` rather than throwing errors or oscillating.

## 2. TOPSIS and VIKOR MCDA (`score_mcda_topsis_vikor`)

Inputs require unique `alternatives`, positive-weight `criteria` (`direction` in `{"benefit", "cost"}`), a finite numeric `matrix`, and VIKOR strategy weight `v` in `[0.0, 1.0]` (default `0.5`).

* **TOPSIS:** Normalizes each column by its Euclidean norm, multiplies by normalized weights, computes distances `D+` and `D-` to ideal best and worst vectors, and outputs `topsis_closeness = D- / (D+ + D-)` (higher ranks first).
* **VIKOR:** Computes raw criterion regrets weighted by `w_j`, aggregates group utility `S_i = sum(regrets)` and individual regret `R_i = max(regrets)`, and emits `vikor_q = v * S_norm + (1 - v) * R_norm` (lower ranks first).

## 3. Reversibility Door Classifier (`classify_door_reversibility`)

Supported `blast_radius` values include `"local"`, `"service"`, `"organization"`, and `"public"`.

The classifier assigns `ONE_WAY_DOOR` (`requires_human_approval = true`) when any of the following hold: `reversible` equals `false`, `blast_radius == "public"`, `affects_external_state` equals `true`, `compliance_impact` equals `true`, `rollback_hours > 24.0`, or `risk_score >= 50.0`. Otherwise, it returns `TWO_WAY_DOOR`.

## 4. MCP Tools and HTTP Routes

| Surface | Identifier / Route | Required Input Keys |
| :--- | :--- | :--- |
| MCP Tool | `decision_adjudicate` | `arguments`, `attacks` (optional `action` and door flags) |
| MCP Tool | `decision_mcda_rank` | `alternatives`, `criteria`, `matrix` (optional `v`) |
| HTTP GET | `/api/v1/packs/decision-making/status` | None |
| HTTP POST | `/api/v1/packs/decision-making/adjudicate` | Same as `decision_adjudicate` |
| HTTP POST | `/api/v1/packs/decision-making/mcda` | Same as `decision_mcda_rank` |

## 5. Workbench and Knowledge Palace Metadata

* **Workbench View:** `id = "pack-decision-making"`, `route = "#view=pack-decision-making"`, `endpoint = "/api/v1/packs/decision-making/status"`.
* **Palace Wing:** `id = "decision_making"`, `tunnels = ["eloquence", "evals_governance"]`.

Read [USAGE_AND_EXAMPLES.md](USAGE_AND_EXAMPLES.md) for concrete request payloads and Python snippets.
