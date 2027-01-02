# Changelog

This file records human-facing releases for `battery-genesis-sdk` starting from the clean-genesis `2.0.0` baseline.

## [2.6.0] - 2027-01-02

### Changed

- Expanded `rules/semver-and-protocol-compatibility.md` with module-scoped AST residency guidance for the Evolution Shock Governor and literal CLI list / live flat-XDG convergence verification rules.
- Synchronized pack version, package `__version__`, compiled `genome/`, and publish allowlist/receipt with `tqr-core v2.6.0`.

## [2.0.0] - 2026-12-24

Initial clean-genesis release of the Tier-2 `battery-genesis-sdk` starter battery.

### Added

* **Manifest Conformance Checker (`check_manifest_conformance`):** Enforces `pack_manifest.schema.json` patterns, private quarantine locks, `1..8000` hook ceilings, and `CLEAN-002` module prefix hygiene.
* **Zero-Mutation Scaffolder (`scaffold_pack_preview`):** Generates compliant in-memory previews for `pack.toml`, `pyproject.toml`, and `factory.yaml` across `battery`, `public`, and `private` tiers.
* **HarnessPack Plugin (`GenesisSdkBatteryPlugin`):** Registers `battery_genesis_scaffold_preview` over MCP and `<= 8000`-character host assets.
* **Factory Manifest and Tests:** Added `pack.toml`, `factory.yaml`, `examples/01_minimal_fixture.py`, `tests/test_battery.py`, and federated Pack-Genesis metadata.

## [2.3.0] - 2026-12-26

### Changed

- Synchronized pack version, `genesis/` blueprints, and publish receipt with `tqr-core v2.3.0`.

## [2.4.0] - 2026-12-27

### Added

- Support for quarantined private batteries (`tier = "battery"`, `private_quarantined = true`, `allow_public_release = false`) in `scaffold_pack_preview()`, the `battery_genesis_scaffold_preview` MCP schema, and `_validate_entry_module()` (`<brand>_private_battery_<topic>`).

