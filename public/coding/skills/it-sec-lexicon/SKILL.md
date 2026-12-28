---
name: it-sec-lexicon
type: Skill
description: Query, disambiguate, and produce structured epistemic intelligence dossiers ('Rozvidka hasla') for any IT, Telecommunications, Networking, Cloud, Cryptography, or Information Security term using `tqr.lexicon` (`it_sec` & federated `all`).
tags:
  - tqr
  - it-sec-lexicon
  - cybersecurity
  - telecom
  - networking
  - cryptography
  - infosec
  - dictionary
  - mcp
ccm_layer: core-skills
version: 1.0.0
status: stable
verified:
  - { by: "human:maintainer", at: "2026-11-28T14:55:00Z" }
stale_after: "2027-05-28"
tqr_version: "2026.11.27"
---

# IT, Communications & Information Security Lexicon Skill

## Quick Execution (CLI, Python SDK, MCP)

- **CLI (`tqr it-lexicon` & federated `tqr lexicon --corpus all`)**:
  ```bash
  tqr it-lexicon dossier "Arkhitektura nulovoyi doviry"
  tqr it-lexicon lookup "QUIC" --json
  tqr it-lexicon search "postkvantova kryptohrafiya" --domain cryptography_pki --limit 5
  tqr lexicon --corpus all dossier "Model Context Protocol"
  tqr it-lexicon audit --json
  ```
- **Python SDK (`tqr`)**:
  ```python
  from tqr import TqrClient, FederatedLexiconEngine

  client = TqrClient()
  dossier = client.it_lexicon.dossier("Zero Trust Architecture")
  unified = FederatedLexiconEngine().dossier("ML-KEM")
  ```
- **MCP Tools (`tqr_it_sec_lexicon`, `tqr_ai_lexicon`) & Resources (`tqr://lexicon/it-sec`, `tqr://lexicon/unified`)**:
  - `tqr_it_sec_lexicon(action="dossier", query="<term>")`
  - `tqr_it_sec_lexicon(action="search", query="<phrase>", domain="<optional>", corpus="it_sec")`
  - `tqr_it_sec_lexicon(action="upsert", entry={...}, changelog_note="...")`

---

## 4-Stage Epistemic Headword Intelligence ("Rozvidka hasla") Protocol

1. **Deterministic Resolution**: Call `tqr_it_sec_lexicon(action="dossier", query="<term>")` (or `corpus="all"` for cross-domain AI + IT/Security queries).
2. **Canonical Bilingual Definition**: Present verified `headword_uk`, `headword_en`, `domain`, `aliases`, and `definition_uk` / `definition_en`.
3. **Deep Technical Intelligence ("Rozvidka")**:
   - **Mekhanizm / Protokol (`mechanism`)**: Architecture, RFC/NIST/ITU/ISO mechanics, or cryptographic flow.
   - **Rozmezhuvannya (`disambiguation`)**: Contrast against adjacent terms (e.g., AuthN vs AuthZ, QUIC vs TCP+TLS, SIEM vs SOAR, KSZI vs SUIB).
   - **Ryzyky ta invarianty (`pitfalls`, `tqr_mapping`)**: CWE/CVE attack vectors, operational pitfalls, and TQR security gates.
   - **Dzherela (`sources_detail`)**: Cite authoritative standards (KAI «Hlobalne kibersuspilstvo», KPI, NIST IR 7298 / CSF 2.0 / SP 800-207 / FIPS 203, IETF RFC 9000/9499, CNCF).
4. **Zero-Hallucination Abstention & Incremental Enrichment**:
   - If `confidence_tier == "UNRESOLVED_GAP"`, NEVER fabricate a definition; consult `${HOME}/src/editorial_corpus/content_plain_text/publications/it_dictionaries/` and enrich via `tqr it-lexicon upsert` + `tqr it-lexicon audit --json`.

---

## References
- **Standard**: `okf/standards/it-comms-infosec-lexicon.md`
- **SSOT & Changelog**: [references/it_sec_lexicon/README.md](../../references/it_sec_lexicon/README.md) · [CHANGELOG.md](../../references/it_sec_lexicon/CHANGELOG.md)
