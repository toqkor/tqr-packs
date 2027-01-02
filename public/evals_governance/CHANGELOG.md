# Changelog

This log records human-facing milestones for `tqr-domain-evals-governance` (`evals_governance`).

Structured release sections let auditors trace every integrity and risk-tier contract cleanly across versions.

## [2.6.0] - 2027-01-02

### Changed

* Synchronized pack version, `genesis/` blueprints, `PUBLISH_ALLOWLIST.toml`, and `PUBLISH_RECEIPT.json` with `tqr-core v2.6.0`.
* Aligned `harness-pack/v1.1` compatibility with the v2.6.0 mode-scoped task brief and session-scope release.

## [2.5.0] - 2026-12-28

### Added

* **Vendor-Neutral Eval Runner & Trace-to-Eval Pipeline (`eval_pipeline.py`, `plugin.py`):** Added `EvalSampleResult`, `EvalRunnerFn`, `run_eval_suite()`, `compute_pass_at_k()`, `compute_pass_power_k()` (reliability vs capability gap and consistent-wrong detection), `compare_case_level_regressions()` (catching regressions masked by aggregate averages), `RUBRIC_JUDGE_TEMPLATES` (`closed_qa`, `factual_grounding`, `criteria_rubric`), `compute_cohens_kappa()`, `evaluate_rolling_trace_alert()`, and `convert_failed_trace_to_eval_case()` (with inline secret/email redaction), wired into `evals_audit`.

## [2.0.0] - 2026-12-24

Initial clean-genesis public release under `harness-pack/v1`.

### Added

* **Sealed Holdout Verifier (`verify_sealed_holdout`):** Added canonical JSON SHA-256 hashing, binary Merkle root calculation, and constant-time tamper detection.
* **Canary Drift Monitor (`check_canary_drift`):** Added z-score and absolute-threshold drift detection with `nominal`, `warning`, and `critical` severity labels.
* **Goodhart and AI Risk-Tier Evaluator (`evaluate_goodhart_and_risk_tier`):** Added strict `author != verifier` enforcement, proxy-holdout gap detection, and four-level risk classification.
* **HarnessPack v1 Hooks (`EvalsGovernancePackPlugin`):** Added `register_mcp_tools` (`evals_audit`, `evals_canary_check`), `register_fastapi_routers` (`/api/v1/packs/evals-governance/{status,verify,canary}`), `register_workbench_views`, `register_palace_wings` (`quality`, `science`), `register_host_assets`, `register_factory_lines`, and `register_workflows`.
* **Documentation and Test Suite:** Added `pack.toml`, `factory.yaml`, 5-file `docs/`, `ccm/README.md`, host assets, `examples/01_quickstart_demo.py`, and `tests/test_pack.py`.

## [2.3.0] - 2026-12-26

### Changed

- Synchronized pack version, `genesis/` blueprints, and publish receipt with `tqr-core v2.3.0`.

