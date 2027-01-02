# Changelog

This log records human-facing milestones for `tqr-domain-eloquence` (`eloquence`).

Each release summarizes new analyzers, CLI commands, and schema contracts so maintainers track changes cleanly.

## [2.6.0] - 2027-01-02

### Added

* **Smartphone-First Social Announcement Posters (`skills/eloquence-persuasive-copy/SKILL.md`):** Added 4:3 (`1200x900` @2x) mobile legibility rules (`>= 22px` font floor, `<= 38` words, `>= 4.5:1` contrast, `>= 48px` margins, `375px` preview).

### Changed

* Synchronized pack version, `genesis/` blueprints, `PUBLISH_ALLOWLIST.toml`, and `PUBLISH_RECEIPT.json` with `tqr-core v2.6.0`.

## [2.3.1] - 2026-12-30

### Added

* **Verbatim Citation Title Integrity (`rules/eloquence-governance.md`):** Added Invariant 6 protecting published paper, book, and statute titles inside inline code backticks so bibliographic metadata stays exact.

## [2.3.0] - 2026-12-26

### Added

* Added `mnemonic_palace_engine.py` (Method of Loci, *Imagines Agentes*, speech-thread cadence walker, 7-axis calibrator, `EditionAndFreshnessGuard`) and 37-article clean-room `monograph/` compendium.

## [2.0.0] - 2026-12-24

Initial clean-genesis public release under `harness-pack/v1`.

### Added

* **Prose and Style Engine (`tqr_domain_eloquence.plugin`):** Added Diataxis register classification, Williams cohesion and passive-voice detection, 21-category anti-AI-slop and em-dash linting, ASD-STE100 scoring, and SHA-256 QUIPU receipt emission.
* **Pack CLI Command (`register_cli_commands`):** Mounted `tqr eloquence {audit,ste100} [--json] [--strict]` dynamically onto the core microkernel parser.
* **MCP, HTTP, Workbench, and Workflow Hooks:** Exposed `eloquence_audit` and `eloquence_ste100`, `/api/v1/packs/eloquence/{status,audit,ste100}`, `#view=pack-eloquence`, Knowledge Palace wing `eloquence` (tunnels `decision_making`, `linguistics`), and `pack_doc_publication_flow`.
* **Tier-1 Documentation and Tests:** Added `pack.toml`, `factory.yaml`, 5-file `docs/`, `ccm/README.md`, host assets, `examples/01_quickstart_demo.py`, and `tests/test_pack.py`.
