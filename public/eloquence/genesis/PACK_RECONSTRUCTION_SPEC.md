# Federated Pack Reconstruction Spec: eloquence

Generated deterministically by `tqr-genesis-compile --compile-pack`.
This bundle lives exclusively inside the pack repository so the public
zero-domain `tqr-genesis` core genome remains permanently domain-free.

## Pack Manifest Contract

- **Name:** `eloquence`
- **Version:** `2.6.0`
- **Tier:** `public`
- **Wire Protocol:** `harness-pack/v1.1`
- **Core API Range:** `>=2.0.0,<3.0.0`
- **Entry Module:** `tqr_domain_eloquence.plugin:EloquencePackPlugin`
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

- `src/tqr_domain_eloquence/__init__.py` (`tqr_domain_eloquence`): classes=[none], functions=[none]
- `src/tqr_domain_eloquence/mnemonic_palace_engine.py` (`tqr_domain_eloquence.mnemonic_palace_engine`): classes=[ImagoAgens, Locus, MemoryPalace, EditionAndFreshnessGuard, MnemonicPalaceEngine], functions=[encode_imago_agens, walk_speech_cadence, calibrate_rhetoric_7axis]
- `src/tqr_domain_eloquence/plugin.py` (`tqr_domain_eloquence.plugin`): classes=[EloquencePackPlugin], functions=[hookimpl, emit_quipu_receipt, classify_diataxis_register, analyze_williams_cohesion_and_passive, lint_anti_slop_21, score_ste100_clarity, audit_eloquence, query_eloquence_vault, probe_eloquence_bridges, audit_eloquence_with_bridge]

## Declared Pack Assets

- **Skills:** 22
- **Rules:** 16
- **Workflows:** 6
- **Docs:** 5

## Clean-Room Verification Checklist

1. Validate `pack.toml` against `tqr-genesis/schemas/pack_manifest.schema.json`.
2. Confirm every emitted hook stays at or below `8000` characters.
3. Mount this pack dynamically into `tqr-core`'s `PackRegistry` with zero core edits.
4. Verify `allow_public_release` matches the pack tier policy before release.
