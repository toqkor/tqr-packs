# Changelog

This log tracks human-facing releases for `tqr-domain-decision-making` (`decision_making`).

Every release groups notable edits under standard sections so operators review functional impact quickly without reading raw commit diffs.

## [2.6.0] - 2027-01-02

### Changed

* Synchronized pack version, `genesis/` blueprints, `PUBLISH_ALLOWLIST.toml`, and `PUBLISH_RECEIPT.json` with `tqr-core v2.6.0`.
* Aligned `harness-pack/v1.1` compatibility with the v2.6.0 mode-scoped task brief and session-scope release.

## [2.0.0] - 2026-12-24

Initial clean-genesis public release under `harness-pack/v1`.

### Added

* **Dung Grounded Solver (`solve_dung_grounded`):** Added deterministic fixed-point argumentation solving returning `accepted`, `rejected`, `undecided`, `conflict_free`, and `receipt_sha256`.
* **TOPSIS and VIKOR Scorer (`score_mcda_topsis_vikor`):** Added paired vector-normalized TOPSIS closeness and VIKOR compromise ranking over weighted benefit and cost criteria.
* **Door Reversibility Classifier (`classify_door_reversibility`):** Added deterministic `ONE_WAY_DOOR` versus `TWO_WAY_DOOR` classification with human-approval gating.
* **HarnessPack v1 Hooks (`DecisionMakingPackPlugin`):** Added `register_mcp_tools`, `register_fastapi_routers`, `register_workbench_views`, `register_palace_wings`, `register_host_assets`, `register_factory_lines`, and `register_workflows`.
* **Documentation and Verification Suite:** Added `pack.toml`, `factory.yaml`, 5-file `docs/`, `ccm/README.md`, host assets, `examples/01_quickstart_demo.py`, and `tests/test_pack.py`.

## [2.3.0] - 2026-12-26

### Changed

- Synchronized pack version, `genesis/` blueprints, and publish receipt with `tqr-core v2.3.0`.

