# Changelog

This changelog records human-facing releases for `battery-gate0-security` starting from the clean-genesis `2.0.0` baseline.

## [2.6.0] - 2027-01-02

### Changed

- Expanded `rules/supply-chain-and-lockfile-integrity.md` with out-of-tree native Rust binary quarantine and strict private-pack isolation for open-core safeguarding.
- Synchronized pack version, package `__version__`, compiled `genome/`, and publish allowlist/receipt with `tqr-core v2.6.0`.

## [2.5.0] - 2026-12-28

### Added

* **Component Threat Model & Two-Plane Execution Policy (`SECURITY.md`, `threat_and_execpolicy.py`):** Added canonical 5-section `SECURITY.md` plus `parse_component_security_md()`, `evaluate_two_plane_execpolicy()` (`sandbox_mode` + prefix execution policy enforcing strict `forbidden > prompt > allow` precedence), `classify_security_finding_validation()` (threat-model -> static evidence -> sandbox PoC gating), and `verify_live_deny_path_contract()`, wired into `battery_gate0_audit`.

## [2.3.0] - 2026-12-26

### Added

* **Defense-in-Depth Scanner (`did_scanner.py`):** Ported multi-plane `INVARIANT_REGISTRY`, `DefenseInDepthScanner`, `detect_project_profile`, and `discover_scan_targets`.
* **NASA Power-of-10 AST Gate (`nasa_power_of_ten.py`):** Ported `audit_nasa_power_of_ten` 12-rule Python stdlib AST checker.
* **OWASP Agentic ASI Auditor (`owasp_asi.py`):** Ported `COMMON_VULNERABILITY_CATALOG` (28 controls) and `audit_owasp_asi` for `ASI-01..ASI-10`.
* **Unified Surfaces (`plugin.py`):** Wired `sec_did_audit` MCP tool, `sec-did-audit` CLI command, and optional FastAPI router.

## [2.0.0] - 2026-12-24

Initial clean-genesis release of the `battery-gate0-security` (`tqr-battery-gate0-security`) starter battery.

### Added

* **Dynamic Gate-0 Rule Set (`register_gate0_rules`):** Added linear-time regex rule dictionaries guarding the `8000`-character single-line hook limit, unsafe dynamic evaluation/execution builtins, unsafe binary deserialization, and shell subprocess execution.
* **Python AST Security Scanner (`audit_python_ast`):** Added a pure-stdlib AST visitor detecting forbidden dynamic execution calls, shell keyword flags, and bare exception clauses without executing scanned code.
* **Hook Budget Checker (`check_hook_budget`):** Added deterministic length verification enforcing the `<= 8000`-character ceiling on hook payloads.
* **HarnessPack v1 Integration (`BatteryGate0SecurityPlugin`):** Registered `battery_gate0_audit` via `register_mcp_tools()`, dynamic rules via `register_gate0_rules()`, bounded host assets via `register_host_assets()`, and factory metadata via `register_factory_lines()`.
* **Verification and Federated Genesis:** Added `examples/01_minimal_fixture.py`, `tests/test_battery.py`, `factory.yaml`, `PUBLISH_ALLOWLIST.toml`, and `genesis/` reconstruction specs.
