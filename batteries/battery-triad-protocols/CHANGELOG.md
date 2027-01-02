# Changelog

This changelog records human-facing releases for `battery-triad-protocols` starting from the clean-genesis `2.0.0` baseline.

## [2.6.0] - 2027-01-02

### Changed

* **v2.6.0 Release Alignment:** Bumped pack metadata, plugin `PACK_VERSION`, and README badge to `2.6.0`.

## [2.0.0] - 2026-12-24

Initial clean-genesis release of the `battery-triad-protocols` (`tqr-battery-triad-protocols`) starter battery.

### Added

* **QUIPU Receipt and Hash-Chain Helpers (`create_quipu_receipt`, `verify_quipu_chain`):** Added pure-stdlib canonical SHA-256 receipt generation and constant-time chain verification aligned with `tqr.protocols.quipu`.
* **ContextCodec Header and Atom Validator (`validate_context_codec_envelope`):** Added `@ContextCodec version=...` header verification, `P:Q:B(D,M)->E` atom parsing, bracket balance checking, and Unicode BiDi rejection.
* **QLOOM DAG and Bernstein Verifier (`verify_qloom_weave`):** Added deterministic Kahn topological sorting, earliest-wave partitioning, cycle detection, and POSIX prefix overlap checks across concurrent task write/read sets.
* **HarnessPack v1 Integration (`BatteryTriadProtocolsPlugin`):** Registered `battery_triad_check` via `register_mcp_tools()`, bounded host assets (`<= 8000` chars) via `register_host_assets()`, and factory metadata via `register_factory_lines()`.
* **Verification and Federated Genesis:** Added `examples/01_minimal_fixture.py`, `tests/test_battery.py`, `factory.yaml`, `PUBLISH_ALLOWLIST.toml`, and `genesis/` reconstruction specs.

## [2.3.0] - 2026-12-26

### Changed

- Synchronized pack version, `genesis/` blueprints, and publish receipt with `tqr-core v2.3.0`.

