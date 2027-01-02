# Changelog

This file records human-facing release milestones for `tqr-domain-quality` starting from the clean-genesis `2.0.0` baseline.

## [2.6.0] - 2027-01-02

### Changed

* Synchronized pack version, `genesis/` blueprints, `PUBLISH_ALLOWLIST.toml`, and `PUBLISH_RECEIPT.json` with `tqr-core v2.6.0`.
* Aligned `harness-pack/v1.1` compatibility with the v2.6.0 mode-scoped task brief and session-scope release.

## [Unreleased]

## [2.3.0] - 2026-12-26

### Changed

- Synchronized pack version, `genesis/` blueprints, and publish receipt with `tqr-core v2.3.0`.

- Ready for federated public fleet verification under `harness-pack/v1`.

## [2.0.0] - 2026-12-24

Initial clean-genesis release of the public `quality` domain pack (`tqr-domain-quality`).

### Added

- **Deterministic Quality Calculators (`tqr_domain_quality.plugin`):** Added pure-Python `compute_spc()`, `compute_fmea_ap()`, `compute_msa()`, `compute_coq_paf()`, and `compute_flow_metrics()` engines with strict input validation.
- **ISO Edition Governance (`StandardEditionGuard`):** Added fail-closed detection for repealed editions (`ISO 9001:2008`, `ISO 9001:2000`, `ISO 9001:1994`, `ISO 19011:2003`, `ISO 19011:2011`, `OHSAS 18001`, `ISO 14001:2004`, `ISO 22000:2005`, `ISO/IEC 17025:2005`, `ISO/IEC 9126`, `ISO/IEC 25010:2011`, `ISO 31000:2009`) plus `ISO 9001:2015+Amd 1:2024` reminders.
- **HarnessPack v1 Hooks:** Added `register_cli_commands` (`quality`), `register_mcp_tools` (`quality_compute`, `quality_edition_check`), `register_fastapi_routers` (`/api/v1/packs/quality/{status,spc,iso}`), `register_workbench_views`, `register_palace_wings`, `register_host_assets`, `register_factory_lines`, and `register_workflows`.
- **Documentation, Examples, and Verification:** Added Tier-1 Diataxis guides, CCM router, `<= 8000`-char host skill and governance rule, `workflows/quality_flow.yaml`, zero-mutation quickstart script, and full `pytest` suite.
