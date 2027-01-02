# Federated Pack Reconstruction Spec: battery-sdd

Generated deterministically by `tqr-genesis-compile --compile-pack`.
This bundle lives exclusively inside the pack repository so the public
zero-domain `tqr-genesis` core genome remains permanently domain-free.

## Pack Manifest Contract

- **Name:** `battery-sdd`
- **Version:** `2.6.0`
- **Tier:** `battery`
- **Wire Protocol:** `harness-pack/v1.1`
- **Core API Range:** `>=2.0.0,<3.0.0`
- **Entry Module:** `tqr_battery_sdd.plugin:BatterySddPlugin`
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

## Python Module AST Inventory

- `src/tqr_battery_sdd/__init__.py` (`tqr_battery_sdd`): classes=[none], functions=[none]
- `src/tqr_battery_sdd/evidence_review.py` (`tqr_battery_sdd.evidence_review`): classes=[RiskTier, DoneCheckItem, DoneContract, CheckEvidenceReceipt, ProofBeforeDiffGate, BugHuntCandidate, TwoAxisReviewReport, Step5ReviewRatchet, SevenLayerReviewGate], functions=[normalize_handle_list, classify_change_risk, vote_bug_hunt_findings, resolve_review_threads, evaluate_two_axis_review, detect_self_comparison_baseline_trap, audit_second_opinion_reviewer]
- `src/tqr_battery_sdd/performance_spec.py` (`tqr_battery_sdd.performance_spec`): classes=[none], functions=[validate_performance_spec, audit_staged_feature_ledger]
- `src/tqr_battery_sdd/plugin.py` (`tqr_battery_sdd.plugin`): classes=[BatterySddPlugin], functions=[validate_ears_criterion, validate_ears_spec, evaluate_sdd_gate, render_sdd_template]
- `src/tqr_battery_sdd/spec_dag.py` (`tqr_battery_sdd.spec_dag`): classes=[SpecTicket, SpecDAGWavePlanner, RetroMistakeItem, RetroSessionAnalyzer, PRMergeDangerReport, SDDPatternChoice, BugfixSpecContract, RequirementBlock, SpecDeltaAmendment, SpecDeltaEngine], functions=[classify_pr_merge_danger, audit_command_discipline_graph, check_smart_zone_budget, split_spec_to_tickets, route_pocock_workflow, select_sdd_pattern_family, detect_spec_decay_and_drift]
- `src/tqr_battery_sdd/speckit.py` (`tqr_battery_sdd.speckit`): classes=[ConstitutionRule, Constitution, Specification, IntentDocument, ClarificationReport, PlanTask, ImplementationPlan, ConvergenceReport, ProposalRationaleReport], functions=[clarify_spec, detect_redundant_handoffs, plan_spec, verify_convergence, verify_proposal_rationale, render_proposal_rationale_template, validate_ears_requirements, validate_adr_reconsider_gate, verify_diff_to_spec_traceability]
- `src/tqr_battery_sdd/transportive.py` (`tqr_battery_sdd.transportive`): classes=[MorphismKind, ContextMorphism, ContextCategory, ContextualTuple, ContextFibre, TokenContextProfunctor, DeclaredTransportLaw, TransportFunctor, GrothendieckContextMap, ContextRule, ContextValidationReport, ContextSpec], functions=[build_context_map_from_goal]

## Declared Pack Assets

- **Skills:** 15
- **Rules:** 3
- **Workflows:** 0
- **Docs:** 2

## Clean-Room Verification Checklist

1. Validate `pack.toml` against `tqr-genesis/schemas/pack_manifest.schema.json`.
2. Confirm every emitted hook stays at or below `8000` characters.
3. Mount this pack dynamically into `tqr-core`'s `PackRegistry` with zero core edits.
4. Verify `allow_public_release` matches the pack tier policy before release.
