# Changelog

This log records human-facing milestones for `tqr-domain-linguistics` (`linguistics`).

Structured entries let maintainers audit every orthography rule, CLI flag, and statistical drift contract across releases.

## [2.6.0] - 2027-01-02

### Changed

* Synchronized pack version, `genesis/` blueprints, `PUBLISH_ALLOWLIST.toml`, and `PUBLISH_RECEIPT.json` with `tqr-core v2.6.0`.
* Aligned `harness-pack/v1.1` compatibility with the v2.6.0 mode-scoped task brief and session-scope release.

## [2.3.0] - 2026-12-26

### Added

* Added `lexicon_3way.py` (`AILexiconEngine`, `ITSecLexiconEngine`, `CSSELexiconEngine`, `FederatedLexiconEngine`, `LexiconEntry`, `TermDossier` with RO XDG FTS5/JSON and BM25+prefix scoring).

## [2.0.0] - 2026-12-24

Initial clean-genesis public release under `harness-pack/v1`.

### Added

* **CNL and ASD-STE100 Checker (`check_cnl_ste100`):** Added deterministic sentence word-count ceilings and English passive-voice detection with line-numbered findings.
* **Orthography and Typography Engine (`check_orthography_and_typography`):** Added rules `ORTHO-001` through `ORTHO-006` covering duplicate words, double spaces, unbalanced brackets, non-ASCII punctuation, spelling canon, and punctuation spacing.
* **Markov Terminology-Drift Detector (`detect_markov_terminology_drift`):** Added first-order bigram Jensen-Shannon divergence and L1 distance scoring with ranked transition deltas.
* **Pack CLI Command (`register_cli_commands`):** Mounted `tqr orthography {check,cnl,drift} [--json] [--strict]` dynamically onto the core parser.
* **MCP, HTTP, Workbench, and Palace Hooks:** Exposed `linguistics_check` and `linguistics_drift`, `/api/v1/packs/linguistics/{status,orthography,drift}`, `#view=pack-linguistics`, and Knowledge Palace wing `linguistics` (tunnels `eloquence`, `okf`).
* **Tier-1 Documentation and Tests:** Added `pack.toml`, `factory.yaml`, 5-file `docs/`, `ccm/README.md`, host assets, `examples/01_quickstart_demo.py`, and `tests/test_pack.py`.
