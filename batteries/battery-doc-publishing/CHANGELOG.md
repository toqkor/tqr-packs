# Changelog

This file records human-facing releases for `battery-doc-publishing` starting from the clean-genesis `2.0.0` baseline.

## [2.6.0] - 2027-01-02

### Changed

- Synchronized pack version, package `__version__`, compiled `genome/`, and publish allowlist/receipt with `tqr-core v2.6.0`.

## [2.0.0] - 2026-12-24

Initial clean-genesis release of the Tier-2 `battery-doc-publishing` starter battery.

### Added

* **Diataxis Classifier (`classify_diataxis_register`):** Classifies Markdown documents into `tutorial`, `howto`, `reference`, or `explanation` with deterministic cue scoring.
* **Dialectical ADR Rubric Checker (`check_adr_rubric`):** Verifies presence of Status, Context, Alternatives, Trade-offs, Decision, and Consequences sections.
* **ASD-STE100 Technical Prose Linter (`lint_technical_prose`):** Flags passive constructions, em-dashes, cliche filler phrases, heading jumps, long procedural sentences, and raw script HTML tags.
* **Workflow Formula (`pack_doc_publication_flow`):** Added `workflows/pack_doc_publication_flow.yaml` and dynamic `register_workflows()` registration.
* **MCP Tool and Tests:** Added `battery_doc_publish_check`, `examples/01_minimal_fixture.py`, `tests/test_battery.py`, and federated Pack-Genesis metadata.

## [2.3.0] - 2026-12-26

### Changed

- Synchronized pack version, `genesis/` blueprints, and publish receipt with `tqr-core v2.3.0`.

