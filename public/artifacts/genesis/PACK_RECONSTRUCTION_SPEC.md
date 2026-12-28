# Federated Pack Reconstruction Spec: artifacts

Generated deterministically by `tqr-genesis-compile --compile-pack`.
This bundle lives exclusively inside the pack repository so the public
zero-domain `tqr-genesis` core genome remains permanently domain-free.

## Pack Manifest Contract

- **Name:** `artifacts`
- **Version:** `2.3.0`
- **Tier:** `public`
- **Wire Protocol:** `harness-pack/v1.1`
- **Core API Range:** `>=2.0.0,<3.0.0`
- **Entry Module:** `tqr_domain_artifacts.plugin:ArtifactsPackPlugin`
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

- `src/tqr_domain_artifacts/__init__.py` (`tqr_domain_artifacts`): classes=[none], functions=[none]
- `src/tqr_domain_artifacts/plugin.py` (`tqr_domain_artifacts.plugin`): classes=[ArtifactEntry, ArtifactValidationReport, ArtifactsPackPlugin], functions=[hookimpl, search_artifacts_vault, parse_artifact_frontmatter, infer_artifact_stage, compute_merkle_root, build_artifact_ledger, verify_ledger_integrity, validate_artifact_bundle]

## Declared Pack Assets

- **Skills:** 1
- **Rules:** 1
- **Workflows:** 1
- **Docs:** 5

## Clean-Room Verification Checklist

1. Validate `pack.toml` against `tqr-genesis/schemas/pack_manifest.schema.json`.
2. Confirm every emitted hook stays at or below `8000` characters.
3. Mount this pack dynamically into `tqr-core`'s `PackRegistry` with zero core edits.
4. Verify `allow_public_release` matches the pack tier policy before release.
