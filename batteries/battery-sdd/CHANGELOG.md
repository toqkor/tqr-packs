# Changelog

This changelog records human-facing releases for `battery-sdd` starting from the clean-genesis `2.0.0` baseline.

## [2.6.0] - 2027-01-02

### Added

* **Umbrella SSoT, Dual-Parser StateFuzz & Stop-Hook Latch Rules (`rules/plan-fuzz-state-machine.md`):** Added Rules 5-7 covering umbrella SSoT verification before sizing, dual-parser bracketed-list YAML FSM gating (`fsm-engine` + `skill-chain fuzz`), and fast sandbox Stop-hook write-latch clearance.

### Changed

* **v2.6.0 Release Alignment:** Bumped pack metadata, plugin `PACK_VERSION`, and README badge to `2.6.0`.

## [2.5.0] - 2026-12-28

### Added

* **Quantitative Performance Specs & Staged Feature Ledger (`performance_spec.py`):** Added `validate_performance_spec()` (dual typical/max dataset sizing, concurrency, open/closed traffic model, cache state, environment pinning, absolute baseline + commit SHA, p95/p99 SLO, peak memory limit, control-set equivalence, error ceiling, and `>= 10` interleaved repetitions with uncertainty intervals) and `audit_staged_feature_ledger()` (plan-before-code enforcement, immutable feature contracts, verification evidence, and `ONE_WAY_DOOR` auto-push blocking), wired into `battery_sdd_validate_ears`.

## [2.3.0] - 2026-12-26

### Added

* **Spec-Kit Engine (`speckit.py`):** Ported `PROPOSAL_RATIONALE_LAYERS`, `IntentDocument`, `Specification`, `ProposalRationaleReport`, `verify_proposal_rationale`, `render_proposal_rationale_template`, and `detect_redundant_handoffs`.
* **Spec-DAG & Delta Engine (`spec_dag.py`):** Ported `SpecTicket`, `SpecDAGWavePlanner`, `split_spec_to_tickets`, `SpecDeltaEngine`, `BugfixSpecContract`, `classify_pr_merge_danger`, and `RetroSessionAnalyzer`.
* **Transportive AI (`transportive.py`):** Ported `ContextCategory`, `ContextFibre`, `ContextMorphism`, `GrothendieckContextMap`, `TransportFunctor`, and `build_context_map_from_goal`.
* **Evidence Review (`evidence_review.py`):** Ported `RiskTier`, `DoneContract`, `ProofBeforeDiffGate`, `SevenLayerReviewGate`, `TwoAxisReviewReport`, `classify_change_risk`, and `evaluate_two_axis_review`.
* **Unified Surfaces (`plugin.py`):** Wired `sdd_spec_toolkit` MCP tool, `sdd-toolkit` CLI command, and optional FastAPI router.

## [2.0.0] - 2026-12-24

Initial clean-genesis release of the `battery-sdd` (`tqr-battery-sdd`) starter battery.

### Added

* **ISO-29148 EARS Validator (`tqr_battery_sdd.plugin`):** Added `validate_ears_criterion()` and `validate_ears_spec()` supporting Ubiquitous, Event-Driven (`WHEN`), State-Driven (`WHILE`), Optional (`WHERE`), Unwanted (`IF`), and Complex clauses with strict modal checking.
* **5-ON / 4-OFF SDD Gate (`evaluate_sdd_gate`):** Added deterministic risk classification separating mandatory specification changes from low-risk maintenance edits.
* **SDD Template Generator (`render_sdd_template`):** Added zero-dependency generators for `spec.md`, `plan.md`, and `tasks.md` blueprints carrying 5-layer rationale headings.
* **HarnessPack v1 Integration (`BatterySddPlugin`):** Registered `battery_sdd_validate_ears` via `register_mcp_tools()`, bounded host assets (`<= 8000` chars) via `register_host_assets()`, and Open Factory Spec metadata via `register_factory_lines()`.
* **Verification and Federated Genesis:** Added `examples/01_minimal_fixture.py`, `tests/test_battery.py`, `factory.yaml`, `PUBLISH_ALLOWLIST.toml`, and `genesis/` reconstruction specs.
