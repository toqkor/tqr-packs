# Federated Pack Reconstruction Spec: directives

Generated deterministically by `tqr-genesis-compile --compile-pack`.
This bundle lives exclusively inside the pack repository so the public
zero-domain `tqr-genesis` core genome remains permanently domain-free.

## Pack Manifest Contract

- **Name:** `directives`
- **Version:** `2.5.0`
- **Tier:** `public`
- **Wire Protocol:** `harness-pack/v1.1`
- **Core API Range:** `>=2.0.0,<3.0.0`
- **Entry Module:** `tqr_domain_directives.plugin:DirectivesPackPlugin`
- **Private Quarantined:** `false`
- **Allow Public Release:** `true`
- **Max Hook Output Chars:** `8000`

## Implemented `HarnessPackSpec` Hooks

- `register_cli_commands`
- `register_command_advisor`
- `register_context_codecs`
- `register_factory_lines`
- `register_fastapi_routers`
- `register_host_assets`
- `register_mcp_tools`
- `register_palace_wings`
- `register_workbench_views`
- `register_workflows`

## Python Module AST Inventory

- `src/tqr_domain_directives/__init__.py` (`tqr_domain_directives`): classes=[none], functions=[none]
- `src/tqr_domain_directives/lexicon.py` (`tqr_domain_directives.lexicon`): classes=[Direction, DirectiveKind, DirectiveCategory, ScalarType, ParamSpec, DirectiveSpec], functions=[audit_lexicon_integrity, list_directives, lookup_directive, lexicon_stats]
- `src/tqr_domain_directives/phrasebook.py` (`tqr_domain_directives.phrasebook`): classes=[PhrasebookEntry], functions=[estimate_bpe_tokens, validate_typed_value, encode_frame, decode_frame, extract_stream_frames, spill_output_to_frame, slice_spilled_output, normalize_directive_text, verify_dialogue, transduce_prose, render_prompt_reference, search_phrasebook]
- `src/tqr_domain_directives/plugin.py` (`tqr_domain_directives.plugin`): classes=[DirectivesPackPlugin], functions=[hookimpl]
- `src/tqr_domain_directives/verbwire.py` (`tqr_domain_directives.verbwire`): classes=[VerbWireExecutionResult, VerbWireCasStore], functions=[strip_ansi, screen_verbwire_argv, summarize_tool_output, run_verbwire_command]

## Declared Pack Assets

- **Skills:** 3
- **Rules:** 1
- **Workflows:** 1
- **Docs:** 5

## Clean-Room Verification Checklist

1. Validate `pack.toml` against `tqr-genesis/schemas/pack_manifest.schema.json`.
2. Confirm every emitted hook stays at or below `8000` characters.
3. Mount this pack dynamically into `tqr-core`'s `PackRegistry` with zero core edits.
4. Verify `allow_public_release` matches the pack tier policy before release.
