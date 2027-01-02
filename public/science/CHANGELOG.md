# Changelog

This file records human-facing release milestones for `tqr-domain-science` starting from the clean-genesis `2.0.0` baseline.

## [2.6.0] - 2027-01-02

### Changed

* Synchronized pack version, `genesis/` blueprints, `PUBLISH_ALLOWLIST.toml`, and `PUBLISH_RECEIPT.json` with `tqr-core v2.6.0`.
* Aligned `harness-pack/v1.1` compatibility with the v2.6.0 mode-scoped task brief and session-scope release.

## [2.3.0] - 2026-12-26

### Added

* Added `inquiry_fsm.py` (`ScientificInquiryFSM` 7-stage falsifiable inquiry FSM and RO XDG `science_library_fts.db` guard) and clean-room `SCI-R001..SCI-R160` canonical rulebooks (`canons/INDEX.md` + `SRB-01..SRB-08`).

## [Unreleased]

- Ready for federated public fleet verification under `harness-pack/v1`.

## [2.0.0] - 2026-12-24

Initial clean-genesis release of the public `science` domain pack (`tqr-domain-science`).

### Added

- **Popperian Refutation Guard (`check_falsifiability`):** Added `SCI-R001` hypothesis auditing detecting explicit refutation criteria, observables, numeric thresholds, and unfalsifiable tautology markers.
- **VanderWeele Causal `E-value` (`compute_evalue`):** Added exact confounding sensitivity computation (`RR + sqrt(RR * (RR - 1))`) for harmful and protective risk ratios with confidence-bound support and `SCI-R003` to `SCI-R006` causal checklists.
- **Edition Freshness Guard (`ScientificEditionAndFreshnessGuard`):** Added fail-closed detection of superseded standards (`ICD-10`, `ICD-9`, `DSM-IV`, `DSM-5`, `PRISMA 2009`, `CONSORT 2010`, `CONSORT 2001`, `ARRIVE 2010`) against active baselines (`ICD-11`, `DSM-5-TR`, `PRISMA 2020`, `CONSORT 2025`, `RO-Crate 1.2`, `FAIR4RS`, `ARRIVE 2.0`).
- **TOST and Epistemic Abstention (`evaluate_tost_and_abstention`):** Added Gaussian Two One-Sided Tests paired with the 4-state abstention classifier (`VERIFIED`, `UNVERIFIED`, `QUARANTINED`, `INCONCLUSIVE`).
- **HarnessPack v1 Hooks:** Added `register_cli_commands` (`science`), `register_mcp_tools` (`science_verify`, `science_evalue`), `register_fastapi_routers` (`/api/v1/packs/science/{status,verify,evalue}`), `register_workbench_views`, `register_palace_wings`, `register_host_assets`, `register_factory_lines`, and `register_workflows`.
