# Federated Pack Reconstruction Spec: battery-os-dashboard

Generated deterministically by `tqr-genesis-compile --compile-pack`.
This bundle lives exclusively inside the pack repository so the public
zero-domain `tqr-genesis` core genome remains permanently domain-free.

## Pack Manifest Contract

- **Name:** `battery-os-dashboard`
- **Version:** `2.6.0`
- **Tier:** `battery`
- **Wire Protocol:** `harness-pack/v1.1`
- **Core API Range:** `>=2.0.0,<3.0.0`
- **Entry Module:** `tqr_battery_os_dashboard.plugin:OsDashboardBatteryPlugin`
- **Private Quarantined:** `false`
- **Allow Public Release:** `true`
- **Max Hook Output Chars:** `8000`

## Implemented `HarnessPackSpec` Hooks

- `register_factory_lines`
- `register_fastapi_routers`
- `register_host_assets`
- `register_mcp_tools`
- `register_skill_chains`
- `register_workbench_assets`
- `register_workbench_views`

## Python Module AST Inventory

- `src/tqr_battery_os_dashboard/__init__.py` (`tqr_battery_os_dashboard`): classes=[none], functions=[none]
- `src/tqr_battery_os_dashboard/ecosystem_studio.py` (`tqr_battery_os_dashboard.ecosystem_studio`): classes=[none], functions=[build_ecosystem_snapshot, build_catalog_snapshot, read_catalog_asset, list_mcp_tools_snapshot, execute_mcp_tool_call]
- `src/tqr_battery_os_dashboard/operations_panel.py` (`tqr_battery_os_dashboard.operations_panel`): classes=[ProcessEntry, ProcessRegistry], functions=[sanitize_control_text, build_interactive_controls, build_kanban_summary, build_flows_summary]
- `src/tqr_battery_os_dashboard/plugin.py` (`tqr_battery_os_dashboard.plugin`): classes=[OsDashboardBatteryPlugin], functions=[load_static_asset, sanitize_display_name, collect_live_os_telemetry, build_telemetry_widgets, build_dashboard_status]
- `src/tqr_battery_os_dashboard/studio_js.py` (`tqr_battery_os_dashboard.studio_js`): classes=[none], functions=[get_os_studio_js]

## Declared Pack Assets

- **Skills:** 4
- **Rules:** 2
- **Workflows:** 0
- **Docs:** 1

## Clean-Room Verification Checklist

1. Validate `pack.toml` against `tqr-genesis/schemas/pack_manifest.schema.json`.
2. Confirm every emitted hook stays at or below `8000` characters.
3. Mount this pack dynamically into `tqr-core`'s `PackRegistry` with zero core edits.
4. Verify `allow_public_release` matches the pack tier policy before release.
