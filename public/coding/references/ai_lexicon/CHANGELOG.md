# Changelog — Unified AI/ML/LLM/Agentic Terminology Lexicon

All notable changes to this lexicon will be documented in this file (Keep a Changelog 1.1.0).

## [2.0.0] - 2026-11-28

### Added & Upgraded
- Scaled corpus to **2052** deduplicated bilingual (`uk`/`en`) entries across **12/12** domains.
- Integrated deterministic extractions from migrated reference dictionaries and November 2026 domain shards.
- Upgraded `AILexiconEngine` with inverted BM25 posting lists and character 3-gram candidate pruning (`< 5 ms` query latency).
- Quipu SHA-256 Merkle Seal: `a845cadd6b360477c30379d5ab4779450f77b0bf5243881c81aa20bbdedee66a`.

## [1.0.0] - 2026-11-28

### Added
- Initial unified bilingual (UK/EN) AI/ML/LLM/Agentic Terminology Lexicon with **275** entries across all **12/12** canonical domains.
- Grounded in **10** authoritative PDF/Markdown dictionaries (Mintsyfry Slovnyk ShI v1.0 & v2.0, NIST AI 100-3, NIST AI 100-2e2025, NIST AI 600-1, OWASP Top 10 for LLMs v2025, arXiv Agentic AI 2026, EU JRC, OECD, EU EPRS) migrated via `editorial_corpus migrate`.
- Generated Dual-Ledger `AI_LEXICON_REFERENCE.md`, `sources_manifest.json`, and `README.md`.
- Quipu SHA-256 Merkle Seal: `484ee905b0595ebbc60ea988decfa882173a21e776285f61a93da5295ae49c74`.
