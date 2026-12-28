# Federated Pack Reconstruction Spec: battery-doc-publishing

Generated deterministically by `tqr-genesis-compile --compile-pack`.
This bundle lives exclusively inside the pack repository so the public
zero-domain `tqr-genesis` core genome remains permanently domain-free.

## Pack Manifest Contract

- **Name:** `battery-doc-publishing`
- **Version:** `2.3.0`
- **Tier:** `battery`
- **Wire Protocol:** `harness-pack/v1.1`
- **Core API Range:** `>=2.0.0,<3.0.0`
- **Entry Module:** `tqr_battery_doc_publishing.plugin:DocPublishingBatteryPlugin`
- **Private Quarantined:** `false`
- **Allow Public Release:** `true`
- **Max Hook Output Chars:** `8000`

## Implemented `HarnessPackSpec` Hooks

- `register_factory_lines`
- `register_host_assets`
- `register_mcp_tools`
- `register_skill_chains`
- `register_workflows`

## Python Module AST Inventory

- `src/tqr_battery_doc_publishing/__init__.py` (`tqr_battery_doc_publishing`): classes=[none], functions=[none]
- `src/tqr_battery_doc_publishing/plugin.py` (`tqr_battery_doc_publishing.plugin`): classes=[DocPublishingBatteryPlugin], functions=[classify_diataxis_register, check_adr_rubric, lint_technical_prose, evaluate_doc_publication]

## Declared Pack Assets

- **Skills:** 24
- **Rules:** 3
- **Workflows:** 1
- **Docs:** 1

## Clean-Room Verification Checklist

1. Validate `pack.toml` against `tqr-genesis/schemas/pack_manifest.schema.json`.
2. Confirm every emitted hook stays at or below `8000` characters.
3. Mount this pack dynamically into `tqr-core`'s `PackRegistry` with zero core edits.
4. Verify `allow_public_release` matches the pack tier policy before release.
