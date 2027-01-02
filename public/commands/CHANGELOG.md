# Changelog

This file records human-facing release milestones for `tqr-domain-commands`.

## [2.6.0] - 2027-01-02

### Changed

* Documented prefix-matchable mode-scoped task brief invocations (`tqr-agy -m <mode>`, `tqr prompt -m <mode>`) in `README.md`.
* Synchronized pack version, `genesis/` blueprints, `PUBLISH_ALLOWLIST.toml`, and `PUBLISH_RECEIPT.json` with `tqr-core v2.6.0`.

## [2.5.0] - 2026-12-28

### Added

* **Anti-Goodhart Checklist Bloat & Router Tax Guard (`advisor.py`):** Added `audit_checklist_bloat()` guarding against item-count creep, total byte overflow, single-item byte stuffing, and multiple always-on lifecycle routers.

### Fixed

* **Skill Path Hygiene (`skills/aci-commands-methodology/SKILL.md`):** Repaired legacy relative documentation links.

## [2.3.0] - 2026-12-26

### Added

* Added `advisor.py` (`EngineeringResponseAdvisor` with 8 archetypes, 4 Diataxis quadrants, 9 editorial house profiles, CLI & MCP `commands_response_advise`).

## [2.0.0] - 2026-12-24

Initial clean-genesis public release of the `commands` domain pack under `harness-pack/v1`.

### Added

* **17-Pattern Gate-0 Shell Quarantine (`QUARANTINE_RULES`, `register_gate0_rules`):** Added 17 linear-time regex rule dictionaries (`CMD_Q01`..`CMD_Q17`) screening unsafe Python invocations, shell injection modes, remote script pipes, destructive filesystem or Git actions, TLS bypasses, world-writable permissions, and unbounded hook dumps.
* **Curated CLI/MCP Command Atlas (`COMMAND_ATLAS`, `advise_commands`):** Added 14 verified deterministic recipes across diagnostics, governance, MCP, hooks, testing, linting, typing, read-only Git, search, and packaging.
* **Prefix-Matchable Command Checker (`check_prefix_matchable`):** Added deterministic hazard detection for command substitutions, shell variable expansions, command chaining, wrapper binaries, brace expansion, and shell backgrounding.
* **HarnessPack v1 Surfaces (`CommandsPackPlugin`):** Added MCP tools `commands_advise` and `commands_quarantine_check`, FastAPI routes `/api/v1/packs/commands/{status,atlas}`, Workbench view `#view=pack-commands`, dynamic Palace wing `commands` tunneling to `coding` and `software_factory`, bounded host assets (`<= 8000` chars), factory line, and workflow descriptors.
