# Federated Pack Reconstruction Spec: linguistics

Generated deterministically by `tqr-genesis-compile --compile-pack`.
This bundle lives exclusively inside the pack repository so the public
zero-domain `tqr-genesis` core genome remains permanently domain-free.

## Pack Manifest Contract

- **Name:** `linguistics`
- **Version:** `2.6.0`
- **Tier:** `public`
- **Wire Protocol:** `harness-pack/v1.1`
- **Core API Range:** `>=2.0.0,<3.0.0`
- **Entry Module:** `tqr_domain_linguistics.plugin:LinguisticsPackPlugin`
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

- `src/tqr_domain_linguistics/__init__.py` (`tqr_domain_linguistics`): classes=[none], functions=[none]
- `src/tqr_domain_linguistics/lexicon_3way.py` (`tqr_domain_linguistics.lexicon_3way`): classes=[LexiconEntry, TermDossier, AILexiconEngine, ITSecLexiconEngine, CSSELexiconEngine, FederatedLexiconEngine], functions=[load_three_way_lexicon]
- `src/tqr_domain_linguistics/plugin.py` (`tqr_domain_linguistics.plugin`): classes=[LinguisticsPackPlugin], functions=[hookimpl, check_cnl_ste100, check_orthography_and_typography, detect_markov_terminology_drift, query_linguistics_vault, discover_context_codecs, probe_orthography_bridge, check_orthography_with_bridge, normalize_convergence_text, verify_convergence]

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
