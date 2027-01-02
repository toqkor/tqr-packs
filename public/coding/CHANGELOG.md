# Changelog

This file records human-facing release milestones for `tqr-domain-coding`.

## [2.6.0] - 2027-01-02

### Changed

* Synchronized pack version, `genesis/` blueprints, `PUBLISH_ALLOWLIST.toml`, and `PUBLISH_RECEIPT.json` with `tqr-core v2.6.0`.
* Aligned `harness-pack/v1.1` compatibility with the v2.6.0 mode-scoped task brief and session-scope release.

## [2.5.0] - 2026-12-28

### Added

* **Semantic Code Context Graph (`code_context_graph.py`, `plugin.py`):** Added `CODE_GRAPH_EDGE_KINDS` (`calls`, `imports`, `extends`, `contains`, `instantiates`, `references`, `decorates`), dual `ACCURACY_TIERS` (`ast_best_effort`, `compiler_index_verified`), `validate_codegraph_census()` (blocking secret and connection-string leaks), and `CodeContextGraph` (`index_sources`, `ingest_compiler_index_occurrences`, `sync_diff`, `query_blast_radius`, `select_affected_tests`) with `contextlib.closing` SQLite persistence.
* **CLI, MCP & HTTP Integration:** Exposed `coding_code_graph` MCP tool, `tqr coding code-graph` CLI subcommand, and `POST /api/v1/packs/coding/code-graph`.
* **SymLease AST-Symbol SSI Concurrency (`symlease.py`, `plugin.py`):** Added `extract_symbol_signatures()`, `classify_source_delta()`, `detect_rw_antidependency_cycles()`, and `SymLeaseCoordinator` (SQLite-WAL body-only parallelism + Cahill SSI cycle detection), exposed via `tqr coding symlease`, `coding_symlease` MCP tool, `POST /api/v1/packs/coding/symlease`, and `skills/symlease/SKILL.md`.

## [2.3.0] - 2026-12-26

### Added

* Added `review_gates.py` (`COD-R001..R008` `<= 700` non-test LOC auditor, AST complexity delta checker, `UndoTheFixVerifier`) and 4 pure-stdlib labs under `labs/`.

## [2.0.0] - 2026-12-24

Initial clean-genesis public release of the `coding` domain pack under `harness-pack/v1`.

### Added

* **Dynamic CLI Subcommand (`cs-lexicon`):** Added `register_cli_commands()` attaching `cs-lexicon lookup <term> [--json]` and `cs-lexicon list [--category <cat>] [--json]` onto `tqr-core`.
* **Python & Rust Complexity and CRAP Engine:** Added `analyze_python_source()`, `analyze_rust_source()`, `compute_crap_score()`, and `classify_crap_band()` detecting cyclomatic complexity, CRAP risk bands, mutable defaults, bare `except`, missing return annotations, unsafe Rust blocks, and unwrap calls.
* **Refactoring Safety Checker (`check_refactoring_safety`):** Added before/after Python AST public signature diffing and complexity delta verification.
* **HarnessPack v1 Surfaces (`CodingPackPlugin`):** Added MCP tools `coding_cs_lexicon` and `coding_ast_metrics`, FastAPI routes `/api/v1/packs/coding/{status,diagnostics,lexicon}`, Workbench view `#view=pack-coding`, dynamic Palace wing `coding` tunneling to `commands` and `quality`, bounded host assets (`<= 8000` chars), factory line, and workflow descriptors.
