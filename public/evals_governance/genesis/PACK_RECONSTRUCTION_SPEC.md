# Federated Pack Reconstruction Spec: evals_governance

Generated deterministically by `tqr-genesis-compile --compile-pack`.
This bundle lives exclusively inside the pack repository so the public
zero-domain `tqr-genesis` core genome remains permanently domain-free.

## Pack Manifest Contract

- **Name:** `evals_governance`
- **Version:** `2.5.0`
- **Tier:** `public`
- **Wire Protocol:** `harness-pack/v1.1`
- **Core API Range:** `>=2.0.0,<3.0.0`
- **Entry Module:** `tqr_domain_evals_governance.plugin:EvalsGovernancePackPlugin`
- **Private Quarantined:** `false`
- **Allow Public Release:** `true`
- **Max Hook Output Chars:** `8000`

## Implemented `HarnessPackSpec` Hooks

- `register_cli_commands`
- `register_data_vaults`
- `register_factory_lines`
- `register_fastapi_routers`
- `register_host_assets`
- `register_mcp_tools`
- `register_palace_wings`
- `register_workbench_views`
- `register_workflows`

## Python Module AST Inventory

- `src/tqr_domain_evals_governance/__init__.py` (`tqr_domain_evals_governance`): classes=[none], functions=[none]
- `src/tqr_domain_evals_governance/eval_pipeline.py` (`tqr_domain_evals_governance.eval_pipeline`): classes=[EvalSampleResult], functions=[compute_pass_at_k, compute_pass_power_k, run_eval_suite, compare_case_level_regressions, compute_cohens_kappa, evaluate_rolling_trace_alert, convert_failed_trace_to_eval_case]
- `src/tqr_domain_evals_governance/plugin.py` (`tqr_domain_evals_governance.plugin`): classes=[EvalsGovernancePackPlugin], functions=[hookimpl, search_evals_vault, verify_sealed_holdout, check_canary_drift, evaluate_goodhart_and_risk_tier]

## Declared Pack Assets

- **Skills:** 27
- **Rules:** 1
- **Workflows:** 1
- **Docs:** 5

## Clean-Room Verification Checklist

1. Validate `pack.toml` against `tqr-genesis/schemas/pack_manifest.schema.json`.
2. Confirm every emitted hook stays at or below `8000` characters.
3. Mount this pack dynamically into `tqr-core`'s `PackRegistry` with zero core edits.
4. Verify `allow_public_release` matches the pack tier policy before release.
