# Federated Pack Reconstruction Spec: battery-mcp-server

Generated deterministically by `tqr-genesis-compile --compile-pack`.
This bundle lives exclusively inside the pack repository so the public
zero-domain `tqr-genesis` core genome remains permanently domain-free.

## Pack Manifest Contract

- **Name:** `battery-mcp-server`
- **Version:** `2.5.0`
- **Tier:** `battery`
- **Wire Protocol:** `harness-pack/v1.1`
- **Core API Range:** `>=2.0.0,<3.0.0`
- **Entry Module:** `tqr_battery_mcp_server.plugin:McpServerBatteryPlugin`
- **Private Quarantined:** `false`
- **Allow Public Release:** `true`
- **Max Hook Output Chars:** `8000`

## Implemented `HarnessPackSpec` Hooks

- `register_factory_lines`
- `register_gate0_rules`
- `register_host_assets`
- `register_mcp_tools`
- `register_skill_chains`

## Python Module AST Inventory

- `src/tqr_battery_mcp_server/__init__.py` (`tqr_battery_mcp_server`): classes=[none], functions=[none]
- `src/tqr_battery_mcp_server/fs_and_extensions.py` (`tqr_battery_mcp_server.fs_and_extensions`): classes=[none], functions=[project_mcp_filesystem, validate_mcp_extensions]
- `src/tqr_battery_mcp_server/plugin.py` (`tqr_battery_mcp_server.plugin`): classes=[McpServerBatteryPlugin], functions=[validate_tool_schema, check_namespace_collisions, diagnose_jsonrpc_envelope, diagnose_mcp_toolpack]

## Declared Pack Assets

- **Skills:** 9
- **Rules:** 3
- **Workflows:** 0
- **Docs:** 1

## Clean-Room Verification Checklist

1. Validate `pack.toml` against `tqr-genesis/schemas/pack_manifest.schema.json`.
2. Confirm every emitted hook stays at or below `8000` characters.
3. Mount this pack dynamically into `tqr-core`'s `PackRegistry` with zero core edits.
4. Verify `allow_public_release` matches the pack tier policy before release.
