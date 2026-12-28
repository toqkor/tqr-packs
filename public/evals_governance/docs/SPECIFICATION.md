# Normative Specification

This specification defines the cryptographic integrity rules, canary statistics, Goodhart checks, AI risk-tier rubric, MCP tools, and HTTP routes for `evals_governance` (`v2.0.0`).

Strict numeric contracts prevent silent policy drift across teams. Therefore, every verification call returns exact numeric deltas alongside a canonical SHA-256 `receipt_sha256`.

## 1. Sealed Holdout Verifier (`verify_sealed_holdout`)

Given non-empty `suite_id` and `cases`:

1. Serialize each case using canonical ASCII JSON (`sort_keys=True`, compact separators) and compute leaf SHA-256 digests.
2. Reduce leaf digests pairwise (`sha256(left + ":" + right)`) into a deterministic `merkle_root`, duplicating odd trailing leaves.
3. Compute `computed_sha256` over canonical `{"cases": ..., "suite_id": ...}`.
4. If `expected_sha256` exists, compare via `hmac.compare_digest` and set `tampered = not integrity_verified`.

## 2. Canary Drift Monitor (`check_canary_drift`)

Requires finite `baseline_mean`, strictly positive `baseline_std`, finite `observed`, and positive `z_threshold` (default `2.5`).

* `delta = observed - baseline_mean`
* `z_score = delta / baseline_std`
* `severity`: `"critical"` when `|z_score| >= 1.5 * z_threshold` or optional `abs_threshold` trips; `"warning"` when `|z_score| >= z_threshold`; otherwise `"nominal"`.

## 3. Goodhart and AI Risk-Tier Rubric (`evaluate_goodhart_and_risk_tier`)

* **Actor Separation:** Enforces `author_id.casefold() != verifier_id.casefold()`.
* **Goodhart Divergence:** Computes `proxy_holdout_gap = proxy_score - holdout_score` and flags gaming when `proxy_holdout_gap > max_divergence` (default `0.15`).
* **Risk Tiers:** Classifies `"unacceptable"` when `prohibited_practice` holds; `"high"` when `affects_rights_or_safety` holds or autonomous irreversible action occurs; `"limited"` for semi-autonomous, autonomous, or irreversible actions; otherwise `"minimal"`.

## 4. MCP Tools and HTTP Routes

| Surface | Identifier / Route | Required Keys |
| :--- | :--- | :--- |
| MCP Tool | `evals_audit` | `cases` and/or `author_id` + `verifier_id` |
| MCP Tool | `evals_canary_check` | `metric_name`, `baseline_mean`, `baseline_std`, `observed` |
| HTTP GET | `/api/v1/packs/evals-governance/status` | None |
| HTTP POST | `/api/v1/packs/evals-governance/verify` | Same as `evals_audit` |
| HTTP POST | `/api/v1/packs/evals-governance/canary` | Same as `evals_canary_check` |

## 5. Workbench and Knowledge Palace Metadata

* **Workbench View:** `id = "pack-evals-governance"`, `route = "#view=pack-evals-governance"`, `endpoint = "/api/v1/packs/evals-governance/status"`.
* **Palace Wing:** `id = "evals_governance"`, `tunnels = ["quality", "science"]`.

Read [USAGE_AND_EXAMPLES.md](USAGE_AND_EXAMPLES.md) for runnable Python and HTTP recipes.
