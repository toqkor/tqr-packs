# Federated Pack Reconstruction Spec: science

Generated deterministically by `tqr-genesis-compile --compile-pack`.
This bundle lives exclusively inside the pack repository so the public
zero-domain `tqr-genesis` core genome remains permanently domain-free.

## Pack Manifest Contract

- **Name:** `science`
- **Version:** `2.6.0`
- **Tier:** `public`
- **Wire Protocol:** `harness-pack/v1.1`
- **Core API Range:** `>=2.0.0,<3.0.0`
- **Entry Module:** `tqr_domain_science.plugin:SciencePackPlugin`
- **Private Quarantined:** `false`
- **Allow Public Release:** `true`
- **Max Hook Output Chars:** `8000`

## Implemented `HarnessPackSpec` Hooks

- `register_cli_commands`
- `register_data_vaults`
- `register_evolution_policies`
- `register_factory_lines`
- `register_fastapi_routers`
- `register_host_assets`
- `register_mcp_tools`
- `register_palace_wings`
- `register_workbench_views`
- `register_workflows`

## Python Module AST Inventory

- `src/tqr_domain_science/__init__.py` (`tqr_domain_science`): classes=[none], functions=[none]
- `src/tqr_domain_science/evolution_models.py` (`tqr_domain_science.evolution_models`): classes=[none], functions=[compute_fisher_geometric_model, compute_epistasis_landscape, compute_ess_signaling_game, compute_may_ecosystem_stability, compute_ashby_variety_balance, query_evolutionary_corpus, evaluate_ecosystem_evolution_policy, run_evolution_model]
- `src/tqr_domain_science/inquiry_fsm.py` (`tqr_domain_science.inquiry_fsm`): classes=[ScientificEditionAndFreshnessGuard, ScientificInquiryFSM], functions=[none]
- `src/tqr_domain_science/plugin.py` (`tqr_domain_science.plugin`): classes=[ScientificEditionRule, ScientificEditionAndFreshnessGuard, SciencePackPlugin], functions=[hookimpl, check_falsifiability, compute_evalue, check_scientific_edition, evaluate_tost_and_abstention, query_science_vault, create_plugin]

## Declared Pack Assets

- **Skills:** 4
- **Rules:** 11
- **Workflows:** 6
- **Docs:** 5

## Clean-Room Verification Checklist

1. Validate `pack.toml` against `tqr-genesis/schemas/pack_manifest.schema.json`.
2. Confirm every emitted hook stays at or below `8000` characters.
3. Mount this pack dynamically into `tqr-core`'s `PackRegistry` with zero core edits.
4. Verify `allow_public_release` matches the pack tier policy before release.
