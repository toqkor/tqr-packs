# Federated Pack Reconstruction Spec: quality

Generated deterministically by `tqr-genesis-compile --compile-pack`.
This bundle lives exclusively inside the pack repository so the public
zero-domain `tqr-genesis` core genome remains permanently domain-free.

## Pack Manifest Contract

- **Name:** `quality`
- **Version:** `2.6.0`
- **Tier:** `public`
- **Wire Protocol:** `harness-pack/v1.1`
- **Core API Range:** `>=2.0.0,<3.0.0`
- **Entry Module:** `tqr_domain_quality.plugin:QualityPackPlugin`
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

- `src/tqr_domain_quality/__init__.py` (`tqr_domain_quality`): classes=[none], functions=[none]
- `src/tqr_domain_quality/plugin.py` (`tqr_domain_quality.plugin`): classes=[EditionRule, StandardEditionGuard, QualityPackPlugin], functions=[hookimpl, compute_spc, compute_fmea_ap, compute_msa, compute_coq_paf, compute_flow_metrics, check_standard_edition, query_quality_vault, probe_quality_bridge, compute_spc_with_bridge, create_plugin]

## Declared Pack Assets

- **Skills:** 10
- **Rules:** 1
- **Workflows:** 6
- **Docs:** 5

## Clean-Room Verification Checklist

1. Validate `pack.toml` against `tqr-genesis/schemas/pack_manifest.schema.json`.
2. Confirm every emitted hook stays at or below `8000` characters.
3. Mount this pack dynamically into `tqr-core`'s `PackRegistry` with zero core edits.
4. Verify `allow_public_release` matches the pack tier policy before release.
