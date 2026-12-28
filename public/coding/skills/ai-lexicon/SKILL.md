---
name: ai-lexicon
type: Skill
description: Query, disambiguate, and produce structured epistemic intelligence dossiers ('Rozvidka hasla') for any AI, ML, LLM, RAG, or Agentic Workflow term using the unified TQR AI Lexicon (`tqr.lexicon`).
tags:
  - tqr
  - ai-lexicon
  - terminology
  - dictionary
  - llm
  - ml
  - agentic-workflow
  - rag
  - mcp
ccm_layer: core-skills
version: 1.0.0
status: stable
verified:
  - { by: "human:maintainer", at: "2026-11-28T11:50:00Z" }
stale_after: "2027-05-28"
tqr_version: "2026.11.27"
---

# AI/ML/LLM/Agentic Terminology Lexicon & Epistemic Dossier Skill

## Quick Execution (CLI, Python SDK, MCP)

- **CLI (Epistemic Dossier / Lookup / Search / Audit)**:
  ```bash
  tqr lexicon dossier "Ahentnyy robochyy protses"
  tqr lexicon --corpus all dossier "Zero Trust Architecture"
  tqr lexicon lookup "RAG" --json
  tqr lexicon search "protokol kontekstu instrumentiv" --domain protocols_interop --limit 5
  tqr lexicon audit --json
  ```
- **Python SDK (`tqr`)**:
  ```python
  from tqr import TqrClient, evaluate_ai_lexicon

  client = TqrClient()
  dossier = client.lexicon.dossier("Retrieval-Augmented Generation")
  hits = client.lexicon.search("prompt injection", domain="safety_security")
  ```
- **MCP Tool (`tqr_ai_lexicon`) & Resource (`tqr://lexicon/ai`)**:
  - `tqr_ai_lexicon(action="dossier", query="<term>")`
  - `tqr_ai_lexicon(action="search", query="<phrase>", domain="<optional>", limit=8)`
  - `tqr_ai_lexicon(action="upsert", entry={...}, changelog_note="...")`

---

## 4-Stage Epistemic Headword Intelligence ("Rozvidka hasla") Protocol

When a user asks for the meaning, mechanism, or distinction of any AI/ML/LLM/Agentic term:

1. **Deterministic Resolution**: Call `tqr_ai_lexicon(action="dossier", query="<term>")` (or `tqr lexicon dossier "<term>" --json`).
2. **Canonical Bilingual Definition**: State the verified Ukrainian (`headword_uk`) and English (`headword_en`) headwords, domain (`domain`), aliases, and normative definitions (`definition_uk` / `definition_en`).
3. **Deep Technical Intelligence ("Rozvidka")**:
   - **Arkhitekturnyy mekhanizm (`mechanism`)**: How it operates in models, pipelines, or protocols.
   - **Rozmezhuvannya (`disambiguation`)**: Contrast with adjacent terms (e.g., RAG vs Fine-Tuning, MCP vs A2A, SFT vs RLHF/DPO).
   - **Ryzyky ta invarianty (`pitfalls`, `tqr_mapping`)**: Failure modes, security risks (OWASP/NIST), and where TQR implements or guards it.
   - **Dzherela (`sources_detail`)**: Cite authoritative standards (Mintsyfry Slovnyk ShI, NIST AI 100-3/100-2/600-1, OWASP LLM 2025, EU/OECD/arXiv).
4. **Zero-Hallucination Abstention & Incremental Enrichment**:
   - If `confidence_tier == "UNRESOLVED_GAP"`, NEVER fabricate a dictionary citation.
   - Check migrated Markdown dictionaries in `${HOME}/src/editorial_corpus/content_plain_text/publications/ai_dictionaries/` or authoritative primary sources, present a clearly labeled synthesis, and offer/run `tqr lexicon upsert` to record the new entry and update `references/ai_lexicon/CHANGELOG.md`.

---

## Updating & Extending the Lexicon

- **Single Entry**: `tqr lexicon upsert --entry-json '<json>' --note "Added <term>"`
- **Bulk Markdown Glossary**: `tqr lexicon ingest path/to/glossary.md --source-id src-mincifry-2026 --domain llm_genai`
- **Verification**: Always run `tqr lexicon audit --json` after updates to confirm zero broken links and valid Quipu SHA-256 seal.
- **Canonical Standard**: `okf/standards/ai-terminology-lexicon.md` · **Reference**: [references/ai_lexicon/README.md](../../references/ai_lexicon/README.md)
