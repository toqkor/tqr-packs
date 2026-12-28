# Changelog — Unified IT, Communications & Information Security Lexicon

All notable changes to this lexicon will be documented in this file (Keep a Changelog 1.1.0).

## [2.0.0] - 2026-11-28

### Added & Upgraded
- Scaled corpus to **3182** deduplicated bilingual (`uk`/`en`) entries across **12/12** domains.
- Integrated deterministic extractions from migrated reference dictionaries and November 2026 domain shards.
- Upgraded `AILexiconEngine` with inverted BM25 posting lists and character 3-gram candidate pruning (`< 5 ms` query latency).
- Quipu SHA-256 Merkle Seal: `24ad3d5dfde44d839f90b33d374aa1f2938b167a6e7fb283a3f9a766dee8e324`.

## [1.0.0] - 2026-11-28

### Added
- Initial unified bilingual (UK/EN) IT, Communications & Information Security Lexicon with **329** entries across all **12/12** canonical domains.
- Grounded in **17** authoritative PDF/Markdown dictionaries & standards (KAI «Hlobalne kibersuspilstvo» 2026, KPI ISZZI, NIST IR 7298 / CSF 2.0 / SP 800-207 / FIPS 203 / SP 800-61r3 / SP 800-190 / SP 800-218, IETF RFC 9499 / RFC 9000, CNCF Security Whitepaper, arXiv 6G Security) migrated via `editorial_corpus migrate`.
- Generated Dual-Ledger `IT_SEC_LEXICON_REFERENCE.md`, `sources_manifest.json`, and `README.md`.
- Quipu SHA-256 Merkle Seal: `ead365e7ef41f5bd51a51f37c4f9d58ce940a679b5ed96a8af1f301faf61f07c`.
