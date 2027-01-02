# Changelog

This changelog records human-facing releases for `battery-quality-science` starting from the clean-genesis `2.0.0` baseline.

## [2.6.0] - 2027-01-02

### Changed

* **v2.6.0 Release Alignment:** Bumped pack metadata, plugin `PACK_VERSION`, and README badge to `2.6.0`.

## [2.5.1] - 2026-12-30

### Added

* **Synchronous Turn-Exit File Validation (`rules/skeptic-protocol-and-evidence.md`):** Added Rule 5 requiring foreground zero-exit verification (`json.tool`, `py_compile`, or `tqr gate0 --json`) after writing files before turn exit.

## [2.5.0] - 2026-12-28

### Changed

* **Skill Path Hygiene & v2.5.0 Release Alignment (`skills/learn/SKILL.md`, `plugin.py`):** Repaired relative CCM/rule references in `learn/SKILL.md` and synchronized starter battery manifests with `VERSIONS.toml` (`2.5.0`).

## [2.3.0] - 2026-12-26

### Added

* **STAIR & CRAG Engine (`stair_crag.py`):** Ported `SectionPrefixTrie`, `STAIRToCIndex`, `HybridBM25VectorRetriever`, `GuardedRAGPipeline`, and `RAGTrapBenchmark`.
* **Runtime Control (`runtime_control.py`):** Ported `PIVStageController`, `FailureFingerprintTracker`, `ResumableTaskState`, `ExecutionTraceLog`, `ExecutionTraceEvaluator`, and `validate_piv_plan_markdown`.
* **Unified Surfaces (`plugin.py`):** Wired `qual_stair_runtime` MCP tool, `qual-stair-runtime` CLI command, and optional FastAPI router.

## [2.0.0] - 2026-12-24

Initial clean-genesis release of the `battery-quality-science` (`tqr-battery-quality-science`) starter battery.

### Added

* **SPC Capability Calculator (`compute_spc_capability`):** Added deterministic pure-stdlib `mean`, Bessel-corrected `std_dev`, `Cp`, `Cpu`, `Cpl`, `Cpk`, and capability tier classification with safe zero-variance handling.
* **FMEA Action Priority Primitive (`evaluate_fmea_action_priority`):** Added AIAG-VDA Action Priority (`HIGH`, `MEDIUM`, `LOW`) and classical `RPN` computation with strict `1..10` input validation.
* **Popperian Falsifiability Checker (`check_popperian_falsifiability`, `SCI-R001`):** Added structured verification requiring explicit hypotheses, observable metrics, refutation criteria, and test procedures while rejecting unfalsifiable absolutes.
* **HarnessPack v1 Integration (`BatteryQualitySciencePlugin`):** Registered `battery_quality_science_check` via `register_mcp_tools()`, bounded host assets (`<= 8000` chars) via `register_host_assets()`, and factory metadata via `register_factory_lines()`.
* **Verification and Federated Genesis:** Added `examples/01_minimal_fixture.py`, `tests/test_battery.py`, `factory.yaml`, `PUBLISH_ALLOWLIST.toml`, and `genesis/` reconstruction specs.
