# Federated Pack Reconstruction Spec: battery-quality-science

Generated deterministically by `tqr-genesis-compile --compile-pack`.
This bundle lives exclusively inside the pack repository so the public
zero-domain `tqr-genesis` core genome remains permanently domain-free.

## Pack Manifest Contract

- **Name:** `battery-quality-science`
- **Version:** `2.5.0`
- **Tier:** `battery`
- **Wire Protocol:** `harness-pack/v1.1`
- **Core API Range:** `>=2.0.0,<3.0.0`
- **Entry Module:** `tqr_battery_quality_science.plugin:BatteryQualitySciencePlugin`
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

- `src/tqr_battery_quality_science/__init__.py` (`tqr_battery_quality_science`): classes=[none], functions=[none]
- `src/tqr_battery_quality_science/plugin.py` (`tqr_battery_quality_science.plugin`): classes=[BatteryQualitySciencePlugin], functions=[compute_spc_capability, evaluate_fmea_action_priority, check_popperian_falsifiability]
- `src/tqr_battery_quality_science/runtime_control.py` (`tqr_battery_quality_science.runtime_control`): classes=[FailureFingerprintTracker, ResumableTaskState, PIVStageController, ExecutionTraceLog, ExecutionTraceEvaluator, ExecutionTraceRecorder, SandboxPolicy, SelfRecoveryCircuitBreaker], functions=[normalize_failure_fingerprint, run_named_check, build_runtime_git_context, verify_resume_against_repo, validate_piv_plan_markdown, scrub_credentials_env, select_sandbox_tier]
- `src/tqr_battery_quality_science/stair_crag.py` (`tqr_battery_quality_science.stair_crag`): classes=[ToCSection, SectionPrefixTrie, HybridBM25VectorRetriever, STAIRToCIndex, GuardedRAGPipeline, RAGTrapBenchmark], functions=[none]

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
