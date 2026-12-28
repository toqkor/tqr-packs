---
type: Rule
title: "MemPalace and Ars Memoriae Integration"
description: "Structural isomorphism and bidirectional operational workflow connecting classical Ars Memoriae, mnemonic_palace_engine.py, and MemPalace MCP persistence."
tags: [eloquence, memory, mempalace, ars-memoriae, aaak, knowledge-graph, rule]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T22:40:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T22:40:00Z" }
stale_after: "2027-05-29"
ccm_layer: rules
tqr_version: "2026.11.29"
---

# MemPalace and *Ars Memoriae* Integration

> **Core Principle:** Classical *Ars Memoriae* and `MemPalace` share the same spatial-associative architecture. A speech palace built in `mnemonic_palace_engine.py` compiles directly into AAAK wake-up notation, verbatim drawers, cross-wing tunnels, and temporal knowledge-graph facts.

---

## 1. Structural Isomorphism: Classical *Ars Memoriae* ↔ `MemPalace`

| Classical *Ars Memoriae* | `MemPalace` Primitive | Operational Role |
| :--- | :--- | :--- |
| **Palace / Building** (`Palats`) | **`Wing`** (`eloquence`, `editorial_corpus`, `coding`) | Top-level architectural domain holding related speeches or technical knowledge. |
| **Corridor / Wing** (`Korydor`) | **`Hall`** (`hall_discoveries`, `hall_events`) | Thematic corridor grouping rooms by cognitive role or rhetorical phase. |
| **Locus** (`Lokus`) | **`Room`** (`speech-locus-01`, `speech-locus-02`, …) | Distinct, non-overlapping spatial slot anchored in sequence. |
| ***Imago Agens*** (`Diyevyy obraz`) | **`Verbatim Drawer`** (`mempalace_add_drawer`) | Concrete, kinetic, multisensory encoding stored verbatim with its locus cue. |
| ***Quintus Locus*** (`P'yatyy lokus`) | **`★★★★★`** marker in AAAK | Every 5th station (`idx % 5 == 0`) marked with 5 stars to prevent off-by-one drift. |
| **Cross-Domain Metaphor** (`Mist`) | **`Cross-Wing Tunnel` + `KG` + `AAAK`** | Bridges technical facts (`editorial_corpus` / `coding`) into vivid rhetorical analogies (`eloquence`). |

---

## 2. Bidirectional Workflow (`Eloquence` ↔ `MemPalace`)

### 2.1 Forward Pipeline: Outline → Palace → AAAK → MemPalace Spec

1. **Build the Palace (`build_memory_palace()`):**
   Call `build_memory_palace(outline_text, loci=...)` in [mnemonic_palace_engine.py](../scripts/mnemonic_palace_engine.py) to map speech beats onto clockwise, non-overlapping stations (`MemoryPalacePlan`) with `quintus_locus: true` on every 5th station, an Ebbinghaus review schedule, and a Quipu attestation knot.
2. **Compile Compressed Wake-Up Notation (`compile_palace_to_aaak()`):**
   Call `compile_palace_to_aaak(plan, wing="eloquence", emotion="fierce")` to emit compact AAAK lines (`L01(front-door) | *fierce* <beat> | ★★★` and `★★★★★` on every 5th *Quintus Locus*).
3. **Export Drawers & Tunnels (`export_palace_to_mempalace_spec()`):**
   Call `export_palace_to_mempalace_spec(plan, wing="eloquence", room_prefix="speech")` to generate structured `drawers` (`wing`, `room`, `quintus_locus`, `content`), cross-wing `tunnels` (linking `editorial_corpus` worldview facts to `speech-locus-01` and looping Exordium to Peroratio), and the embedded AAAK payload.

### 2.2 Persistence, Tunnels, Spaced Review & Evolving Metrics

- **Persist Speech Palaces & Metaphors (`mempalace_add_drawer`):** Store each exported drawer from `export_palace_to_mempalace_spec()` (or a standalone rhetorical metaphor) into the `eloquence` wing under its designated `room`.
- **Bridge Technical & Rhetorical Wings (`mempalace_create_tunnel`):** Link technical wings (`editorial_corpus` or `coding`) to rhetorical wings (`eloquence`) so concrete domain facts feed directly into opening hooks and analogies.
- **Walk Cross-Domain Associations (`mempalace_traverse`):** Traverse rooms and tunnels from a technical concept into its paired *Imago Agens* or speech locus when preparing a talk or Q&A defense.
- **Log Ebbinghaus Spaced-Review Sessions (`mempalace_diary_write`):** Record each active-recall rehearsal (`1d`, `3d`, `7d`, `21d`, `60d`) in the agent diary, noting any dropped transitions or *Quintus Locus* drift.
- **Update Speech Metrics Atomically (`mempalace_kg_add` / `mempalace_kg_supersede`):** Track evolving speech telemetry (e.g., delivery duration, WPM, vividness score, rehearsal pass count) as temporal Knowledge Graph triples; use `mempalace_kg_supersede` rather than deleting history when a new rehearsal supersedes an older metric.

---

## 3. Resilience Note: Operation When Chroma HNSW Is Disabled

When MemPalace vector search reports `vector_disabled: true` (pending `mempalace repair` to rebuild the Chroma HNSW index):

- **`compile_palace_to_aaak()` and `export_palace_to_mempalace_spec()` remain 100% operational**, because they run purely deterministically on `MemoryPalacePlan` data in Python with zero vector-index dependency.
- **KG, Tunnel, and Diary operations remain 100% operational** (`mempalace_kg_add`, `mempalace_kg_supersede`, `mempalace_kg_query`, `mempalace_create_tunnel`, `mempalace_traverse`, `mempalace_diary_write`, `mempalace_diary_read`, `mempalace_list_drawers`).
- **Fallback for text search:** Do not rely on semantic vector queries while `vector_disabled: true`; use deterministic FTS5 search in `eloquence_knowledge_engine.py` or direct `mempalace_traverse` / `mempalace_kg_query` lookups.

---

## When NOT to Use

- **Secrets, Credentials, or PII (Gate 0 Rule 7):** Never store passwords, API tokens, private keys, bot handles (`*@editorial_corpus_bot`), or personal identifying data inside MemPalace drawers, AAAK strings, or diary entries.
- **Vector Search While HNSW Is Down:** Do not call `mempalace_search` when MemPalace status reports `vector_disabled: true`; route queries through `mempalace_kg_query`, `mempalace_traverse`, `mempalace_diary_read`, or `eloquence_knowledge_engine.py` FTS5 instead.
- **Unanchored Verbatim Transcripts:** Do not dump unedited 5,000-word speech transcripts into a single drawer without splitting them into *loci* (`build_memory_palace()`) and stripping abstract nominalization deserts first.

---

## Pre-Send Quality Checklist

- [ ] Speech outline mapped via `build_memory_palace()` with clockwise, non-overlapping loci and `★★★★★` on every 5th *Quintus Locus*.
- [ ] AAAK and MemPalace spec generated via `compile_palace_to_aaak()` and `export_palace_to_mempalace_spec()`.
- [ ] Drawers, cross-wing tunnels (`editorial_corpus`/`coding` ↔ `eloquence`), diary rehearsal logs, and KG metrics contain zero secrets or PII.
- [ ] Fallback path (`mempalace_kg_query` / `mempalace_traverse` / FTS5) used whenever `vector_disabled: true`.

---

## References

- [Ars Memoriae & Operational Mnemonic Systems](ars_memoriae_and_mnemonic_systems.md)
- [Imagery & Associative Thinking for Eloquence](imagery_and_associative_thinking_for_eloquence.md)
- [Speech & Text Memorization Playbook](speech_and_text_memorization_playbook.md)
- [mnemonic_palace_engine.py](../scripts/mnemonic_palace_engine.py)
- [Memory Resources Manifest](resources/manifest.json)
