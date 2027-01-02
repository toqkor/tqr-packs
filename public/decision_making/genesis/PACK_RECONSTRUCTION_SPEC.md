# Federated Pack Reconstruction Spec: decision_making

Generated deterministically by `tqr-genesis-compile --compile-pack`.
This bundle lives exclusively inside the pack repository so the public
zero-domain `tqr-genesis` core genome remains permanently domain-free.

## Pack Manifest Contract

- **Name:** `decision_making`
- **Version:** `2.6.0`
- **Tier:** `public`
- **Wire Protocol:** `harness-pack/v1.1`
- **Core API Range:** `>=2.0.0,<3.0.0`
- **Entry Module:** `tqr_domain_decision_making.plugin:DecisionMakingPackPlugin`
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

- `src/tqr_domain_decision_making/__init__.py` (`tqr_domain_decision_making`): classes=[none], functions=[none]
- `src/tqr_domain_decision_making/plugin.py` (`tqr_domain_decision_making.plugin`): classes=[DecisionMakingPackPlugin], functions=[hookimpl, solve_dung_grounded, score_mcda_topsis_vikor, classify_door_reversibility, query_decision_vault, probe_rostra_bridge, adjudicate_with_bridge, run_decision_crucible, validate_pdd_rationale]

## Declared Pack Assets

- **Skills:** 7
- **Rules:** 1
- **Workflows:** 1
- **Docs:** 6

## Clean-Room Verification Checklist

1. Validate `pack.toml` against `tqr-genesis/schemas/pack_manifest.schema.json`.
2. Confirm every emitted hook stays at or below `8000` characters.
3. Mount this pack dynamically into `tqr-core`'s `PackRegistry` with zero core edits.
4. Verify `allow_public_release` matches the pack tier policy before release.
