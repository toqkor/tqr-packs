---
name: cs-se-lexicon
type: Skill
description: Query, disambiguate, and generate 'Rozvidka hasla' bilingual dossiers across 12 CS, Software Engineering, and Technical Publishing domains via CSSELexiconEngine and tqr_cs_se_lexicon.
tags:
  - tqr
  - cs-se-lexicon
  - terminology
  - computer-science
  - software-engineering
  - publishing
  - bilingual
ccm_layer: core-skills
version: 1.0.0
status: stable
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
tqr_version: "2026.11.28"
---

# CS / SE / Publishing Terminology Lexicon & "Rozvidka hasla" Skill

Resolve, disambiguate, and enrich Computer Science, Software Engineering, and Technical Publishing terms across 12 canonical domains with bilingual Ukrainian/English precision.

## Quick Execution (CLI, Python SDK, MCP)

- **CLI (`tqr cs-lexicon` & Battery Gate)**:
  ```bash
  tqr cs-lexicon dossier "Idempotency"
  tqr cs-lexicon search "idempotentnist" --domain distributed_systems --limit 5
  tqr cs-lexicon audit --json
  tqr battery run cs-se-lexicon --text "<term_or_draft>"
  ```
- **Python SDK (`tqr`)**:
  ```python
  from tqr import TqrClient, CSSELexiconEngine

  client = TqrClient()
  engine = CSSELexiconEngine()
  dossier = engine.dossier("Backpressure")
  hits = engine.search("Diataxis", domain="technical_publishing", limit=5)
  ```
- **MCP Tool (`tqr_cs_se_lexicon`)**:
  - `tqr_cs_se_lexicon(action="dossier", query="<term>")`
  - `tqr_cs_se_lexicon(action="search", query="<phrase>", domain="<optional>", limit=8)`
  - `tqr_cs_se_lexicon(action="upsert", entry={...}, changelog_note="...")`

---

## 12 Canonical CS / SE / Publishing Domains

1. `algorithms_data_structures` — Complexity, graphs, trees, hashing, amortized bounds.
2. `os_systems_concurrency` — POSIX descriptors, processes, locks, memory models, IPC.
3. `networking_protocols` — TCP/QUIC, HTTP/TLS, DNS, RPC, load balancing.
4. `distributed_systems` — Consensus, CAP/PACELC, idempotency, backpressure, sagas.
5. `databases_storage` — ACID, MVCC, LSM/B-Tree indexes, isolation levels, WAL.
6. `compilers_languages` — Type systems, AST/IR, GC, ownership, runtime dispatch.
7. `software_architecture` — DDD, Hexagonal, CQRS, modularity, coupling/cohesion.
8. `testing_verification` — TDD, property-based testing, mutation testing, contracts.
9. `security_cryptography` — Threat modeling, CWE classes, PKI, AEAD, zero-trust.
10. `devops_observability` — CI/CD, containers, OpenTelemetry, SLOs, incident response.
11. `ui_ux_accessibility` — WCAG, ARIA, latency budgets, interaction states.
12. `technical_publishing` — Diataxis, ASD-STE100, Williams cohesion, Provost rhythm, editorial_corpus norms.

---

## 4-Stage "Rozvidka hasla" Dossier Protocol

1. **Deterministic Lookup**: Call `tqr_cs_se_lexicon(action="dossier", query="<term>")` or `tqr cs-lexicon dossier "<term>"`.
2. **Bilingual Headword & Definition**: Present verified `headword_uk`, `headword_en`, `domain`, and normative definitions without English calques.
3. **Engineering Dossier**:
   - **Mechanism (`mechanism`)**: How the primitive or law operates at runtime or in prose.
   - **Disambiguation (`disambiguation`)**: Contrast adjacent concepts (e.g., *Concurrency vs Parallelism*, *Idempotency vs Reentrancy*, *Reference vs Tutorial*).
   - **Failure Modes & Invariants (`pitfalls`)**: Exact failure scenarios and TQR guards.
4. **Zero-Hallucination Abstention**: If `confidence_tier == "UNRESOLVED_GAP"`, state the gap explicitly and offer `tqr cs-lexicon upsert` after primary-source verification.

## When NOT to Use

- For pure AI/ML/LLM/Agentic terms (e.g., *RAG*, *LoRA*, *RLHF*), route to `ai-lexicon` (`tqr_ai_lexicon`) instead.
