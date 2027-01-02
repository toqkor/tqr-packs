# Changelog

This file records human-facing release milestones for `tqr-domain-artifacts`.

## [2.6.0] - 2027-01-02

### Changed

* Synchronized pack version, `genesis/` blueprints, `PUBLISH_ALLOWLIST.toml`, and `PUBLISH_RECEIPT.json` with `tqr-core v2.6.0`.
* Aligned `harness-pack/v1.1` compatibility with the v2.6.0 mode-scoped task brief and session-scope release.

## [2.0.0] - 2026-12-24

Initial clean-genesis public release of the `artifacts` domain pack under `harness-pack/v1`.

### Added

* **Artifact Bundle Validator (`validate_artifact_bundle`):** Added deterministic SDD stage classification (`spec`, `plan`, `tasks`, `walkthrough`, `verification`, `adr`, `handoff`), YAML frontmatter checks, ISO `stale_after` validation, and strict `author != verifier` enforcement.
* **SHA-256 Merkle Ledger Indexer (`build_artifact_ledger`, `verify_ledger_integrity`):** Added reproducible per-file SHA-256 hashing, binary Merkle root calculation, and diff detection for missing, added, or modified artifact files.
* **HarnessPack v1 Integration (`ArtifactsPackPlugin`):** Added `artifacts_inspect` MCP tool, FastAPI routes `/api/v1/packs/artifacts/{status,validate}`, Workbench view `#view=pack-artifacts`, dynamic Palace wing `artifacts` tunneling to `okf` and `software_factory`, bounded host assets (`<= 8000` chars), factory line, and workflow descriptors.
* **Tier-1 Documentation & Examples:** Added flagship `README.md`, OKF-compliant `SKILL.md`, L1 `ccm/README.md` router, five-file `docs/` suite, runnable zero-mutation `examples/01_quickstart_demo.py`, and full `pytest` coverage.

## [2.3.0] - 2026-12-26

### Changed

- Synchronized pack version, `genesis/` blueprints, and publish receipt with `tqr-core v2.3.0`.

