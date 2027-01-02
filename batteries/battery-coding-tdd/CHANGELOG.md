# Changelog

This changelog records human-facing releases for `battery-coding-tdd` starting from the clean-genesis `2.0.0` baseline.

## [2.6.0] - 2027-01-02

### Changed

- Synchronized pack version, package `__version__`, compiled `genome/`, and publish allowlist/receipt with `tqr-core v2.6.0`.

## [2.5.0] - 2026-12-28

### Added

* **Minimal-Diff & UI Anti-Slop Auditor (`plugin.py`):** Added `audit_minimal_diff_and_ui_slop()` checking unified diffs for excessive helper creep, speculative abstractions, drive-by formatting churn, and optional UI overused-pattern checks, wired into `battery_tdd_check`.

### Changed

* **Code Review Graph Skill (`skills/code-review-graph/SKILL.md`):** Stabilized documentation to point directly to `tqr_domain_coding.code_context_graph.CodeContextGraph`, `coding_code_graph`, and `tqr coding code-graph`.

## [2.0.0] - 2026-12-24

Initial clean-genesis release of the `battery-coding-tdd` (`tqr-battery-coding-tdd`) starter battery.

### Added

* **Classic TDD Ledger Validator (`validate_tdd_ledger`):** Added deterministic state-machine verification for `plan`, `red`, `green`, and `refactor` phases with exit-code and pass-status checks.
* **Python AST Complexity and Length Checker (`analyze_python_ast_metrics`):** Added pure-stdlib McCabe cyclomatic complexity calculation, line-span checks, mutable-default detection, and bare-except checks.
* **Defensive Rust Source Checker (`check_rust_defensive_rules`):** Added `#![forbid(unsafe_code)]` presence checks, `unsafe` block detection, and non-test panic call detection.
* **HarnessPack v1 Integration (`BatteryCodingTddPlugin`):** Registered `battery_tdd_check` via `register_mcp_tools()`, bounded host assets (`<= 8000` chars) via `register_host_assets()`, and factory metadata via `register_factory_lines()`.
* **Verification and Federated Genesis:** Added `examples/01_minimal_fixture.py`, `tests/test_battery.py`, `factory.yaml`, `PUBLISH_ALLOWLIST.toml`, and `genesis/` reconstruction specs.

## [2.3.0] - 2026-12-26

### Changed

- Synchronized pack version, `genesis/` blueprints, and publish receipt with `tqr-core v2.3.0`.

