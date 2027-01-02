# Federated Pack Reconstruction Spec: battery-multi-agent

Generated deterministically by `tqr-genesis-compile --compile-pack`.
This bundle lives exclusively inside the pack repository so the public
zero-domain `tqr-genesis` core genome remains permanently domain-free.

## Pack Manifest Contract

- **Name:** `battery-multi-agent`
- **Version:** `2.6.0`
- **Tier:** `battery`
- **Wire Protocol:** `harness-pack/v1.1`
- **Core API Range:** `>=2.0.0,<3.0.0`
- **Entry Module:** `tqr_battery_multi_agent.plugin:BatteryMultiAgentPlugin`
- **Private Quarantined:** `false`
- **Allow Public Release:** `true`
- **Max Hook Output Chars:** `8000`

## Implemented `HarnessPackSpec` Hooks

- `register_agents`
- `register_cli_commands`
- `register_factory_lines`
- `register_fastapi_routers`
- `register_host_assets`
- `register_mcp_tools`
- `register_skill_chains`

## Python Module AST Inventory

- `src/tqr_battery_multi_agent/__init__.py` (`tqr_battery_multi_agent`): classes=[none], functions=[none]
- `src/tqr_battery_multi_agent/agents_catalog.py` (`tqr_battery_multi_agent.agents_catalog`): classes=[none], functions=[render_specialist_agent_markdown]
- `src/tqr_battery_multi_agent/coord_db.py` (`tqr_battery_multi_agent.coord_db`): classes=[CustomAgentSpec, TeamRecord, TeammateRecord, TeamTaskRecord, TeamMessageRecord, AgentTeamCoordinator], functions=[evaluate_task_completed, evaluate_teammate_idle, parse_agent_markdown, audit_agents_directory]
- `src/tqr_battery_multi_agent/fleet_orchestrator.py` (`tqr_battery_multi_agent.fleet_orchestrator`): classes=[FleetRoleArchetype, WorkUnitScope, ControlUnitKind, ConvoyRecord, LeaseSlot, IdempotencyCheckpoint, HandoffCapsule, RecoveryReport, PatrolReport, MergeQueueRequest, MergeBatchResult, LedgerEvent, ControlUnitRecord, WorkerPoolConfig, PoolScaleDecision, FleetOrchestrator], functions=[resolve_fleet_archetype, format_work_unit_id, reconcile_worker_pool, verify_fleet_fsm_statefuzz]
- `src/tqr_battery_multi_agent/handoff_topology.py` (`tqr_battery_multi_agent.handoff_topology`): classes=[HandoffJustification], functions=[audit_handoff_topology]
- `src/tqr_battery_multi_agent/plugin.py` (`tqr_battery_multi_agent.plugin`): classes=[BatteryMultiAgentPlugin], functions=[detect_write_set_conflicts, verify_author_verifier_separation, validate_yaml_summary_contract]
- `src/tqr_battery_multi_agent/supervisor_and_guardrails.py` (`tqr_battery_multi_agent.supervisor_and_guardrails`): classes=[none], functions=[evaluate_parallel_tripwire_guardrails, plan_edge_supervisor_handoff, build_adversarial_review_and_rescue, classify_workspace_isolation_tier]

## Declared Pack Assets

- **Skills:** 22
- **Rules:** 4
- **Workflows:** 0
- **Docs:** 1

## Clean-Room Verification Checklist

1. Validate `pack.toml` against `tqr-genesis/schemas/pack_manifest.schema.json`.
2. Confirm every emitted hook stays at or below `8000` characters.
3. Mount this pack dynamically into `tqr-core`'s `PackRegistry` with zero core edits.
4. Verify `allow_public_release` matches the pack tier policy before release.
