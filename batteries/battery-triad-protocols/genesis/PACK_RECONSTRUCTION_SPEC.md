# Federated Pack Reconstruction Spec: battery-triad-protocols

Generated deterministically by `tqr-genesis-compile --compile-pack`.
This bundle lives exclusively inside the pack repository so the public
zero-domain `tqr-genesis` core genome remains permanently domain-free.

## Pack Manifest Contract

- **Name:** `battery-triad-protocols`
- **Version:** `2.6.0`
- **Tier:** `battery`
- **Wire Protocol:** `harness-pack/v1.1`
- **Core API Range:** `>=2.0.0,<3.0.0`
- **Entry Module:** `tqr_battery_triad_protocols.plugin:BatteryTriadProtocolsPlugin`
- **Private Quarantined:** `false`
- **Allow Public Release:** `true`
- **Max Hook Output Chars:** `8000`

## Implemented `HarnessPackSpec` Hooks

- `register_factory_lines`
- `register_host_assets`
- `register_mcp_tools`
- `register_skill_chains`

## Python Module AST Inventory

- `src/tqr_battery_triad_protocols/__init__.py` (`tqr_battery_triad_protocols`): classes=[none], functions=[none]
- `src/tqr_battery_triad_protocols/plugin.py` (`tqr_battery_triad_protocols.plugin`): classes=[BatteryTriadProtocolsPlugin], functions=[create_quipu_receipt, verify_quipu_chain, verify_quipu_schema_laws, discover_context_codecs, validate_context_codec_envelope, verify_qloom_weave]

## Declared Pack Assets

- **Skills:** 1
- **Rules:** 3
- **Workflows:** 0
- **Docs:** 5

## Clean-Room Verification Checklist

1. Validate `pack.toml` against `tqr-genesis/schemas/pack_manifest.schema.json`.
2. Confirm every emitted hook stays at or below `8000` characters.
3. Mount this pack dynamically into `tqr-core`'s `PackRegistry` with zero core edits.
4. Verify `allow_public_release` matches the pack tier policy before release.
