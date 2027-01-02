# Federated Pack Reconstruction Spec: commands

Generated deterministically by `tqr-genesis-compile --compile-pack`.
This bundle lives exclusively inside the pack repository so the public
zero-domain `tqr-genesis` core genome remains permanently domain-free.

## Pack Manifest Contract

- **Name:** `commands`
- **Version:** `2.6.0`
- **Tier:** `public`
- **Wire Protocol:** `harness-pack/v1.1`
- **Core API Range:** `>=2.0.0,<3.0.0`
- **Entry Module:** `tqr_domain_commands.plugin:CommandsPackPlugin`
- **Private Quarantined:** `false`
- **Allow Public Release:** `true`
- **Max Hook Output Chars:** `8000`

## Implemented `HarnessPackSpec` Hooks

- `register_cli_commands`
- `register_command_advisor`
- `register_data_vaults`
- `register_factory_lines`
- `register_fastapi_routers`
- `register_gate0_rules`
- `register_host_assets`
- `register_mcp_tools`
- `register_palace_wings`
- `register_workbench_views`
- `register_workflows`

## Python Module AST Inventory

- `src/tqr_domain_commands/__init__.py` (`tqr_domain_commands`): classes=[none], functions=[none]
- `src/tqr_domain_commands/advisor.py` (`tqr_domain_commands.advisor`): classes=[ResponseArchetype, DiataxisQuadrant, EditorialHouseProfile, EngineeringResponseAdvisor], functions=[advise_engineering_response, audit_checklist_bloat]
- `src/tqr_domain_commands/plugin.py` (`tqr_domain_commands.plugin`): classes=[CommandRecipe, CommandsPackPlugin], functions=[hookimpl, search_commands_vault, get_gate0_quarantine_rules, advise_commands, check_prefix_matchable, check_quarantine_patterns]

## Declared Pack Assets

- **Skills:** 5
- **Rules:** 1
- **Workflows:** 1
- **Docs:** 5

## Clean-Room Verification Checklist

1. Validate `pack.toml` against `tqr-genesis/schemas/pack_manifest.schema.json`.
2. Confirm every emitted hook stays at or below `8000` characters.
3. Mount this pack dynamically into `tqr-core`'s `PackRegistry` with zero core edits.
4. Verify `allow_public_release` matches the pack tier policy before release.
