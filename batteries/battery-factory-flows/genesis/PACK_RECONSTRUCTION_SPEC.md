# Federated Pack Reconstruction Spec: battery-factory-flows

Generated deterministically by `tqr-genesis-compile --compile-pack`.
This bundle lives exclusively inside the pack repository so the public
zero-domain `tqr-genesis` core genome remains permanently domain-free.

## Pack Manifest Contract

- **Name:** `battery-factory-flows`
- **Version:** `2.6.0`
- **Tier:** `battery`
- **Wire Protocol:** `harness-pack/v1.1`
- **Core API Range:** `>=2.0.0,<3.0.0`
- **Entry Module:** `tqr_battery_factory_flows.plugin:FactoryFlowsBatteryPlugin`
- **Private Quarantined:** `false`
- **Allow Public Release:** `true`
- **Max Hook Output Chars:** `8000`

## Implemented `HarnessPackSpec` Hooks

- `register_cli_commands`
- `register_factory_lines`
- `register_fastapi_routers`
- `register_host_assets`
- `register_mcp_tools`
- `register_skill_chains`
- `register_workbench_views`
- `register_workflows`

## Python Module AST Inventory

- `src/tqr_battery_factory_flows/__init__.py` (`tqr_battery_factory_flows`): classes=[none], functions=[none]
- `src/tqr_battery_factory_flows/board_workflow.py` (`tqr_battery_factory_flows.board_workflow`): classes=[none], functions=[parse_and_validate_workflow_md, validate_board_authority_envelope]
- `src/tqr_battery_factory_flows/formula_orders.py` (`tqr_battery_factory_flows.formula_orders`): classes=[FormulaStepSpec, OrderTriggerKind, OrderSpec, ConvergencePolicy], functions=[verify_formula_fsm_statefuzz, compile_formula_v2_graph, evaluate_order_dispatch, evaluate_convergence_step]
- `src/tqr_battery_factory_flows/loop_and_autonomy.py` (`tqr_battery_factory_flows.loop_and_autonomy`): classes=[LivingMemoryEntry, LivingMemoryLedger, RubricTier, BinaryRubricCheck, TieredRubricFunnel, MistakeRatchetRung, LoopDoctorReport, LoopDoctor, LoopDebriefResult, LoopDebrief, IlluminationLevel, ChangeRiskClass, EarnedAutonomyPolicy, AutonomyDecision, BackpressureGate, FinOpsMetrics, EvidenceBundle, TestGamingViolation, TestLockManifest, HoldoutOracleGuard, SlopEntropyVerdict, SlopEntropyGuard], functions=[compare_ratchet_rungs, evaluate_earned_autonomy, sanitize_holdout_verdict]
- `src/tqr_battery_factory_flows/meow_engine.py` (`tqr_battery_factory_flows.meow_engine`): classes=[MatterState, WorkflowBranchRule, WorkflowLoopSpec, WorkflowInvariant, WorkflowStageSpec, WorkflowSpec, ProtomoleculeRecord, MoleculeStepCheckpoint, MoleculeInstance, MEOWStore], functions=[evaluate_condition, validate_workflow, register_workflow, get_workflow, freeze_protomolecule, pour_molecule, advance_molecule, burn_wisp, gc_wisps, list_molecules, get_molecule]
- `src/tqr_battery_factory_flows/plugin.py` (`tqr_battery_factory_flows.plugin`): classes=[FactoryFlowsBatteryPlugin], functions=[check_worker_write_sets, validate_ofs_manifest, build_factory_line_descriptor, build_conveyor_v23_blueprint, build_kanban_work_orders_snapshot]

## Declared Pack Assets

- **Skills:** 13
- **Rules:** 2
- **Workflows:** 1
- **Docs:** 2

## Clean-Room Verification Checklist

1. Validate `pack.toml` against `tqr-genesis/schemas/pack_manifest.schema.json`.
2. Confirm every emitted hook stays at or below `8000` characters.
3. Mount this pack dynamically into `tqr-core`'s `PackRegistry` with zero core edits.
4. Verify `allow_public_release` matches the pack tier policy before release.
