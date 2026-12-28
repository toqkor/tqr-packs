---
type: Reference
title: "Eloquence Domain — Flagship Human Presentation & Rhetoric Layer (v3.5.0)"
description: "Flagship overview of domain:eloquence (v3.5.0), featuring the 7-Axis Human Presentation Pipeline, Dual-Space Architecture (eloquence-engine v2.5.0 MIT with 11 MCP Tools + 2 TQR Library MCP Tools, 17 catalog surfaces + book, 168 ELQ rules, 7-facet FTS5 text corpus ignoring video/audio, ISO 24495, and Ukrainian orthography 2026), and complete subdomain routing table."
tags: [eloquence, domain, architecture, rhetoric, human-presentation, faceted-ia, okf, ccm]
status: stable
generated: { by: "agent:elq-core-arch", at: "2026-12-15T10:30:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: domain
tqr_version: "2027.01.03"
---

# `domain:eloquence` (`v3.5.0`) — Final Human-Presentation Layer

**Spine:** Every human-facing artifact emitted by TQR or Antigravity (`agy`) passes through a 7-axis rhetorical pipeline backed by `eloquence-engine v2.5.0` (**11 MCP Tools**), **2 TQR Library MCP Tools** (`tqr_eloquence_library_search`, `tqr_eloquence_check_freshness`), `168` rules (`RB-01..RB-14`), a 7-facet FTS5 text corpus (`CAT-01..CAT-16`, video/audio ignored), and `165,033` deduplicated FTS5 worldview entries.

---

## 1. The 7-Axis Human Presentation Pipeline

Before drafting a single sentence for human eyes, `eloquence` resolves the task across seven orthogonal axes and enforces a strict boundary against machine-wire formats.

```mermaid
flowchart TD
    IN["Incoming Output Request"] --> WIRE{"Human-Facing or Machine-Wire?"}
    WIRE -- "Machine-Wire (.quipu / .qloom / .convergence_engine / JSON-RPC)" --> BYPASS["Exit Eloquence Immediately"]
    WIRE -- "Human-Facing Prose or Speech" --> A13["Axes 1-3: 8 Domains, 8 Audiences, 8 Intents"]
    A13 --> A4["Axis 4: 17 Catalog Surfaces + book, 4 Live Modes, 4 Task Modes"]
    A4 --> A56["Axes 5-6: 8 Rhetorical Canons, Worldview & 7-Facet FTS5 Corpus"]
    A56 --> A7["Axis 7: Evidence -> Mechanism -> Takeaway, ISO 24495, Sigma Cadence"]
    A7 --> CORE["Rust C-ABI Verification, orthography 2026 & 11+2 MCP Surface"]
    CORE --> OUT["Verified Human-Ready Artifact"]
```

---

## 2. Dual-Space Architecture (Spatial Constraint Separation)

To ship a clean-room open-source engine (`MIT`) without leaking internal TQR corpora—and without losing deep Ukrainian, encyclopedic, and multilingual grounding—the system separates into two cooperating spaces:

```mermaid
flowchart LR
    subgraph SPACE1["Space 1: Universal Clean-Room Engine (eloquence-engine v2.5.0 MIT)"]
        RUST["Rust C-ABI Core + 7-Law Rhetorical FSM"]
        TAX["17 Catalog Surfaces + book & Context-Gated ASD-STE100"]
        LOC["LocalePack SPI (en, uk, multilingual) + 11 MCP Tools"]
        DIAG["6-Stage Tool Chain, polish_prose, Triad Attestation, SVG Scorecard"]
        RUST --> TAX --> LOC --> DIAG
    end

    ADAPTER["Orbital Adapter (TqrClient.eloquence / MCP / FastAPI)"]

    subgraph SPACE2["Space 2: Private TQR Orbital Corpora (domain:eloquence v3.5.0)"]
        editorial_corpus["165,033 FTS5 Worldview Entries (editorial_corpus + TRG)"]
        CORP["7-Facet Text Library FTS5 (CAT-01..CAT-16, Video/Audio Ignored) + 2 Library MCP Tools"]
        IZB["47 Izbornyk Works, Kyiv-Mohyla Canons & 168 ELQ Rules (RB-01..RB-14)"]
        MEM["Communication, Theory, Runbooks, Playbooks & Ars Memoriae Loci"]
    end

    SPACE1 <--> ADAPTER
    ADAPTER <--> SPACE2
```

---

## 3. Complete Subdomain Routing Table (`v3.5.0`)

| # | Subdomain | Entry Point | Scope & Verified Scale |
| :---: | :--- | :--- | :--- |
| **1** | **Architecture & Faceted IA** | [`architecture/README.md`](architecture/README.md) | 7-axis taxonomy, [`v3_5_faceted_ia_and_corpus_architecture.md`](architecture/v3_5_faceted_ia_and_corpus_architecture.md), `11+2` MCP surface, and Dual-Space decisions. |
| **2** | **Target Surfaces** | [`targets/README.md`](targets/README.md) | **17 catalog surfaces + `book`** (`17` directory/alias profiles including `personal_note`, `executive_brief`, `legal_forensic_brief`), pre-2022 examples, and verified PDFs. |
| **3** | **Unified Text Library (FTS5)** | [`library/README.md`](library/README.md) | 7-facet FTS5 corpus (`CAT-01..CAT-16`), Dual Ledger, `EditionAndFreshnessGuard`, `2` Library MCP tools. **Video & audio files are completely ignored in the text corpus pipeline.** |
| **4** | **Communication Systems & Dialogue** | [`communication/README.md`](communication/README.md) | Luhmann systems/media codes, semiotics & discourse analysis (Losev, Grinev-Grinevich, Phillips & Jørgensen, Prokhorov), interpersonal dialogue (Buber, Bohm, Rogers, Grice). |
| **5** | **Rhetorical & Narrative Theory** | [`theory/README.md`](theory/README.md) | Groupe μ metaboles, Mel'čuk Meaning-Text Theory (~60 lexical functions), Narrative Dramaturgy (Aristotle, McKee, Snyder, Chubbuck, Dicks), and de Man / Bakhtin hermeneutics. |
| **6** | **Operational Runbooks** | [`runbooks/README.md`](runbooks/README.md) | 4 executable runbooks: keynote/speech production, longform book/monograph editing, forensic linguistic & argument audit, modular Diátaxis × ISO 24495 migration. |
| **7** | **Strategic Playbooks** | [`playbooks/README.md`](playbooks/README.md) | Storytelling & dramaturgy selection matrix + multi-surface throughline campaign playbook. |
| **8** | **Workflows & Pipelines** | [`workflows/README.md`](workflows/README.md) | Inbound executive storytelling funnel, longform storytelling/speech pipeline, forensic argument & linguistic text expertise workflow. |
| **9** | **Rhetoric Canons** | [`rhetoric_canons/README.md`](rhetoric_canons/README.md) | `5` classical + `3` meta-canons, `68` `LA↔UK↔EN` terms, Attic/Hispanic/Kyiv-Mohyla (*Prokopovych*, *Dovhalevskyi*) traditions. |
| **10** | **Delivery (`Pronuntiatio`)** | [`delivery/README.md`](delivery/README.md) | Breath, `125–145` WPM pacing, `4` pause types, stage/camera kinesics, and *Chironomia*. |
| **11** | **Memory (`Ars Memoriae`)** | [`memory/README.md`](memory/README.md) | Method of Loci, Frances Yates, speech-thread retention, *imagines agentes*, `AAAK`, and `MemPalace` integration. |
| **12** | **Linguistics & Euphony** | [`linguistics/README.md`](linguistics/README.md) | `47` Izbornyk works, Ukrainian *Latinitas*, `u/v` & `i/y/ta` euphony, anti-calque rules, translator training, and lexical functions. |
| **13** | **Worldview & Fact Grounding** | [`worldview/README.md`](worldview/README.md) | `165,033` deduplicated FTS5 entries (`editorial_corpus_corpus_xml` + `SLOVNYK editorial_corpus` + `26` TRG) + corpus concept grounding bridge. |
| **14** | **Editing, Textology & Review** | [`editing/README.md`](editing/README.md) | `31` editorial manuals, orthography 2026, textology/paleography, forensic attribution, Audit Diff Matrix, and `write`/`edit`/`proofread`/`review` modes. |
| **15** | **Formal Logic & Argumentation** | [`logic/README.md`](logic/README.md) | `20` logic textbooks, Povarnin dispute art & eristics, `4` laws of thought, MECE division, `20` fallacies, and proof maps. |
| **16** | **Rules, L3 Standards & Governance** | [`rules/README.md`](rules/README.md) · [`ccm/standards/README.md`](ccm/standards/README.md) | **`168` rules** (`ELQ-R001..R168`, `RB-01..RB-14`), 5 concise L3 standards, and full offloaded governance rule [`ccm/rules_full/eloquence-governance-full.md`](ccm/rules_full/eloquence-governance-full.md). |
| **17** | **Practices, Examples & Labs** | [`practices_and_examples/README.md`](practices_and_examples/README.md) | Methodologies, `12` living examples (`EX-01..12`), and `10` bilingual `UK`/`EN` labs. |

---

## When NOT to Use

Do **not** route machine-to-machine wire formats or raw system telemetry through `domain:eloquence`:
- `.quipu` compressed context frames and codec payloads
- `.qloom` verification graphs and wave-planning manifests
- `.convergence_engine` semantic transduction streams
- `JSON-RPC` request/response envelopes and MCP tool schemas
- Binary payloads, cryptographic digests, and raw CLI telemetry

---

## References

- [`ccm/README.md`](ccm/README.md) — L1 Cascade Context Mapping router for `domain:eloquence v3.5.0`.
- [`ccm/rules_full/eloquence-governance-full.md`](ccm/rules_full/eloquence-governance-full.md) — Full offloaded governance rule (`v3.5.0`).
- [`architecture/v3_5_faceted_ia_and_corpus_architecture.md`](architecture/v3_5_faceted_ia_and_corpus_architecture.md) — v3.5.0 Faceted IA, `11+2` MCP surface, and text-only FTS5 corpus spec.
- [`references/deep_research_2026_rhetoric_ia_practices.md`](references/deep_research_2026_rhetoric_ia_practices.md) — Contemporary (2023–2026) standards & research synthesis (ISO 24495, DITA 2.0, computational argumentation, storytelling).
- **Specialized Sub-Skills:** [`eloquence-scientific-manuscript`](../../skills/eloquence-scientific-manuscript/SKILL.md) · [`eloquence-executive-memo`](../../skills/eloquence-executive-memo/SKILL.md) · [`eloquence-voice-ghostwriter`](../../skills/eloquence-voice-ghostwriter/SKILL.md) · [`eloquence-persuasive-copy`](../../skills/eloquence-persuasive-copy/SKILL.md) · [`eloquence-ukrainian-euphony`](../../skills/eloquence-ukrainian-euphony/SKILL.md) · [`eloquence-forensic-debate`](../../skills/eloquence-forensic-debate/SKILL.md) · [`eloquence-negotiation-dialogue`](../../skills/eloquence-negotiation-dialogue/SKILL.md) · [`eloquence-story-keynote`](../../skills/eloquence-story-keynote/SKILL.md) · [`eloquence-academic-editorial`](../../skills/eloquence-academic-editorial/SKILL.md) · [`asd-ste100`](../../skills/asd-ste100/SKILL.md) (context-gated for English technical prose).
