# Federated Pack Reconstruction Spec: battery-enterprise-hub

Generated deterministically by `tqr-genesis-compile --compile-pack`.
This bundle lives exclusively inside the pack repository so the public
zero-domain `tqr-genesis` core genome remains permanently domain-free.

## Pack Manifest Contract

- **Name:** `battery-enterprise-hub`
- **Version:** `2.6.0`
- **Tier:** `battery`
- **Wire Protocol:** `harness-pack/v1.1`
- **Core API Range:** `>=2.0.0,<3.0.0`
- **Entry Module:** `tqr_battery_enterprise_hub.plugin:EnterpriseHubBatteryPlugin`
- **Private Quarantined:** `false`
- **Allow Public Release:** `true`
- **Max Hook Output Chars:** `8000`

## Implemented `HarnessPackSpec` Hooks

- `register_agents`
- `register_factory_lines`
- `register_fastapi_routers`
- `register_host_assets`
- `register_mcp_tools`
- `register_org_topology`
- `register_skill_chains`
- `register_workbench_views`

## Python Module AST Inventory

- `src/tqr_battery_enterprise_hub/__init__.py` (`tqr_battery_enterprise_hub`): classes=[none], functions=[none]
- `src/tqr_battery_enterprise_hub/agents_catalog.py` (`tqr_battery_enterprise_hub.agents_catalog`): classes=[none], functions=[render_enterprise_agent_markdown]
- `src/tqr_battery_enterprise_hub/governance_store.py` (`tqr_battery_enterprise_hub.governance_store`): classes=[GovernanceStore], functions=[none]
- `src/tqr_battery_enterprise_hub/job_catalog.py` (`tqr_battery_enterprise_hub.job_catalog`): classes=[JobAutomationTier, JobWorkHorizon, BoundaryJustification, SipocContract, PlaybookSpec, JobSpec], functions=[validate_playbook_spec, resolve_job_execution_mode, audit_job_catalog, default_job_catalog_snapshot, compile_job_automation_plan, audit_job_catalog_inefficiencies]
- `src/tqr_battery_enterprise_hub/org_and_fsm.py` (`tqr_battery_enterprise_hub.org_and_fsm`): classes=[OrgEchelon, OperatingModel, RiskRegime, ScaleMode, CommunicationRule, CorporateRoleSpec, SquadPodSpec, OrgFSMState, EnterpriseApprovalReceipt], functions=[get_role, list_roles, get_org_chart, compose_enterprise_topology, to_org_mermaid, verify_7_org_fsm_laws, verify_org_fsm_resilience, is_prefix_matchable_command, evaluate_approval_request]
- `src/tqr_battery_enterprise_hub/plugin.py` (`tqr_battery_enterprise_hub.plugin`): classes=[EnterpriseHubBatteryPlugin], functions=[default_workforce_pods_snapshot, default_governance_snapshot, validate_council_signoff, build_enterprise_hub_status]

## Declared Pack Assets

- **Skills:** 8
- **Rules:** 3
- **Workflows:** 0
- **Docs:** 1

## Clean-Room Verification Checklist

1. Validate `pack.toml` against `tqr-genesis/schemas/pack_manifest.schema.json`.
2. Confirm every emitted hook stays at or below `8000` characters.
3. Mount this pack dynamically into `tqr-core`'s `PackRegistry` with zero core edits.
4. Verify `allow_public_release` matches the pack tier policy before release.
