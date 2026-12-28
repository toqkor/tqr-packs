# Federated Pack Reconstruction Spec: software_factory

Generated deterministically by `tqr-genesis-compile --compile-pack`.
This bundle lives exclusively inside the pack repository so the public
zero-domain `tqr-genesis` core genome remains permanently domain-free.

## Pack Manifest Contract

- **Name:** `software_factory`
- **Version:** `2.5.0`
- **Tier:** `public`
- **Wire Protocol:** `harness-pack/v1.1`
- **Core API Range:** `>=2.0.0,<3.0.0`
- **Entry Module:** `tqr_domain_software_factory.plugin:SoftwareFactoryPackPlugin`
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
- `register_skill_chains`
- `register_workbench_views`
- `register_workflows`

## Python Module AST Inventory

- `src/tqr_domain_software_factory/__init__.py` (`tqr_domain_software_factory`): classes=[none], functions=[none]
- `src/tqr_domain_software_factory/ast_and_formal.py` (`tqr_domain_software_factory.ast_and_formal`): classes=[LineBlueprint, DesignBureau, ModelBoundTooTightError, RaceRiskAssessment, ConcurrencyRaceRiskDetector, FormalRuleSpec, ActorStep, ModelCheckResult, ExhaustiveInterleavingChecker], functions=[classify_file_intent, extract_diff_ast_deltas, snapshot_covered_files, run_demo_race_check]
- `src/tqr_domain_software_factory/event_storming.py` (`tqr_domain_software_factory.event_storming`): classes=[none], functions=[validate_event_storming_board, evaluate_facilitator_autonomy_trigger]
- `src/tqr_domain_software_factory/forge_crm.py` (`tqr_domain_software_factory.forge_crm`): classes=[RepoRecord, AstSymbolDelta, RiskSignal, RationaleCard, ReviewReport, IssueRecord, PullRequestRecord, KanbanCardRecord, MilestoneRecord, ReleaseRecord, ForgeDatabase, WorkspaceTargetSpec], functions=[build_utre_envelope, build_sros_envelope, build_openlineage_event, build_mr_adr_envelope, validate_workspace_target, verify_conveyor_fsm_statefuzz]
- `src/tqr_domain_software_factory/plugin.py` (`tqr_domain_software_factory.plugin`): classes=[AndonQuarantine, EvidenceBundle, SoftwareFactoryPackPlugin], functions=[hookimpl, search_factory_vault, evaluate_conveyor_from_manifest, evaluate_egress_from_repo, evaluate_conveyor, evaluate_egress_gate, validate_forge_stage, analyze_orbit_drift, score_portfolio_health, route_prototype_catalog, coordinate_elastic_pod, create_plugin]
- `src/tqr_domain_software_factory/runtime_helpers.py` (`tqr_domain_software_factory.runtime_helpers`): classes=[RunStatus, SubtaskState, BudgetExceededError, DurableLogbook, AndonQuarantineStore, OrbitLedger], functions=[none]

## Declared Pack Assets

- **Skills:** 4
- **Rules:** 1
- **Workflows:** 5
- **Docs:** 5

## Clean-Room Verification Checklist

1. Validate `pack.toml` against `tqr-genesis/schemas/pack_manifest.schema.json`.
2. Confirm every emitted hook stays at or below `8000` characters.
3. Mount this pack dynamically into `tqr-core`'s `PackRegistry` with zero core edits.
4. Verify `allow_public_release` matches the pack tier policy before release.
