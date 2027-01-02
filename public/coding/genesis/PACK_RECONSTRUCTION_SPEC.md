# Federated Pack Reconstruction Spec: coding

Generated deterministically by `tqr-genesis-compile --compile-pack`.
This bundle lives exclusively inside the pack repository so the public
zero-domain `tqr-genesis` core genome remains permanently domain-free.

## Pack Manifest Contract

- **Name:** `coding`
- **Version:** `2.6.0`
- **Tier:** `public`
- **Wire Protocol:** `harness-pack/v1.1`
- **Core API Range:** `>=2.0.0,<3.0.0`
- **Entry Module:** `tqr_domain_coding.plugin:CodingPackPlugin`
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

- `src/tqr_domain_coding/__init__.py` (`tqr_domain_coding`): classes=[none], functions=[none]
- `src/tqr_domain_coding/code_context_graph.py` (`tqr_domain_coding.code_context_graph`): classes=[CodeContextGraph], functions=[validate_codegraph_census]
- `src/tqr_domain_coding/plugin.py` (`tqr_domain_coding.plugin`): classes=[LexiconEntry, FunctionMetric, CodingPackPlugin], functions=[hookimpl, search_codegraph_vault, compute_crap_score, classify_crap_band, lookup_lexicon_term, list_lexicon_terms, analyze_python_source, analyze_rust_source, check_refactoring_safety]
- `src/tqr_domain_coding/review_gates.py` (`tqr_domain_coding.review_gates`): classes=[UndoFixResult, UndoTheFixVerifier], functions=[audit_slice_loc, check_ast_complexity_delta, audit_python_review_gates]
- `src/tqr_domain_coding/symlease.py` (`tqr_domain_coding.symlease`): classes=[SymbolSignature, SymLeaseCoordinator], functions=[extract_rust_symbol_signatures, extract_symbol_signatures, classify_source_delta, detect_rw_antidependency_cycles]

## Declared Pack Assets

- **Skills:** 10
- **Rules:** 2
- **Workflows:** 1
- **Docs:** 5

## Clean-Room Verification Checklist

1. Validate `pack.toml` against `tqr-genesis/schemas/pack_manifest.schema.json`.
2. Confirm every emitted hook stays at or below `8000` characters.
3. Mount this pack dynamically into `tqr-core`'s `PackRegistry` with zero core edits.
4. Verify `allow_public_release` matches the pack tier policy before release.
