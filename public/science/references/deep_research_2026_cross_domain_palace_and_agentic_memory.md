---
type: Reference
title: "Deep Research: Cross-Domain Memory Palaces, Boundary Objects & SOTA 2025–2026 Agentic Memory"
description: "Comparative systems analysis of MemPalace (with 2026 critical audit), NeurIPS 2025 A-MEM Zettelkasten, HippoRAG 2 Personalized PageRank, Zep/Graphiti bi-temporal KG, Mem0, Letta/MemGPT, Llull/Bruno wheels, Star/Galison Boundary Objects, Stafford Beer VSM, and TQR's 18-Wing Palace + N-of-18 Tunnel architecture."
tags: [science, memory, deep-research, agentic-memory, mempalace, a-mem, hipporag, graphiti, boundary-objects, vsm, tqr-palace]
status: stable
generated: { by: "agent:mnemonics-research", at: "2026-12-15T21:24:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: references
x-tqr-version: "2027.01.03"
---

# Deep Research: Cross-Domain Memory Palaces, Boundary Objects & SOTA 2025–2026 Agentic Memory

## Executive Summary

Between 2024 and 2026, long-term memory for LLM agents fractured into five competing architectural paradigms: (1) **spatial-hierarchical verbatim stores** exemplified by **MemPalace** (`Wings -> Halls -> Rooms -> Closets -> Drawers`), (2) **evolving Zettelkasten semantic graphs** exemplified by **A-MEM** (NeurIPS 2025, `arXiv:2502.12110`), (3) **hippocampal indexing with Personalized PageRank (PPR) spreading activation** exemplified by **HippoRAG 2** (`arXiv:2502.14802`), (4) **bi-temporal knowledge graphs** separating event validity time from ingestion transaction time exemplified by **Zep / Graphiti** (`arXiv:2501.13956`), and (5) **OS-tiered / RL-managed memory controllers** (**Letta/MemGPT**, **Mem0**, **Memory-R1**, **MIRIX**). Each paradigm solves one bottleneck while introducing predictable pathologies—lossy extraction drops exact clauses, flat vector indexes suffer semantic dilution, static KGs choke on temporal supersession, and lossy shorthand compression degrades recall.

Crucially, the independent 2026 audit *Spatial Metaphors for LLM Memory: A Critical Analysis of the MemPalace Architecture* ([arXiv:2604.21284](https://arxiv.org/abs/2604.21284)) separated genuine engineering wins from marketing hype. MemPalace's **96.6% LongMemEval Recall@5** (local, zero-LLM write path, `~170`-token wake-up footprint) is real and reproducible—driven primarily by **verbatim-first storage** paired with metadata filtering (`WHERE wing = ... AND room = ...`). Yet the same audit documented a **12.4-point recall drop** under AAAK compression and exposed MemPalace's rudimentary triple store lacking multi-hop PPR traversal and temporal conflict resolution.

To scale memory cleanly across **18 heterogeneous knowledge domains** (`editorial_corpus`, `coding`, `science`, `eloquence`, `enterprise`, `capital_allocation`, `decision_making`, `quality`, `email_service`, `linguistics`, etc.), agentic architectures must recover four classical-cybernetic principles: **Ramon Llull & Giordano Bruno's combinatorial wheels** (typed cross-domain intersections), **Susan Leigh Star & James Griesemer's Boundary Objects** (1989) + **Peter Galison's Trading Zones** (plastic enough for local domain rules, rigid enough for cross-domain identity), and **Stafford Beer's Viable System Model (VSM, Systems 1–5)** enforcing **Ashby's Law of Requisite Variety**. Synthesizing these pillars yields **TQR's 18-Wing Palace + N-of-18 Tunnel architecture**: verbatim domain Drawers for zero-loss provenance, FSRS v5 DSR salience decay for retrieval hygiene, Graphiti-style bi-temporal edges for non-destructive supersession, HippoRAG 2 PPR for multi-hop cross-wing synthesis, and A-MEM-style retrospective link evolution.

---

## Key Findings

1. **Verbatim-First Storage Beats LLM-Extracted Summaries on Recall Fidelity:** Independent replication confirms MemPalace reaches `96.6%` local Recall@5 on LongMemEval with zero write-path LLM calls because raw drawers preserve details that "extract-then-store" summarizers silently drop ([arXiv:2604.21284](https://arxiv.org/abs/2604.21284); [LongMemEval](https://arxiv.org/abs/2410.10813)).
2. **Spatial Metadata Partitioning Acts as High-Precision Index Isolation, Not Magic:** MemPalace's reported `+34%` palace boost reduces mathematically to scoped `WHERE` metadata filtering across `Wing / Hall / Room` hierarchies—a pragmatic engineering win against flat-corpus embedding collision, but insufficient alone for multi-hop reasoning ([MemPalace](https://github.com/MemPalace/mempalace); [arXiv:2604.21284](https://arxiv.org/abs/2604.21284)).
3. **A-MEM Proves Retrospective Memory Evolution Matters:** NeurIPS 2025 **A-MEM** models each memory as an atomic Zettelkasten note (`content, timestamp, keywords, tags, contextual description, links`) that dynamically *updates older connected notes* upon new ingestion, outperforming MemGPT and MemoryBank on LoCoMo multi-session QA ([arXiv:2502.12110](https://arxiv.org/abs/2502.12110); [LoCoMo](https://arxiv.org/abs/2402.17753)).
4. **HippoRAG 2 Unifies Dense Passage Recall With Multi-Hop Spreading Activation:** Modeling hippocampal indexing theory via open KG triples + passage nodes traversed by **Personalized PageRank (PPR)** mirrors Nick Kolenda's cognitive *spreading activation*, closing the gap between single-hop vector RAG and multi-hop associative recall ([arXiv:2502.14802](https://arxiv.org/abs/2502.14802); [arXiv:2405.14831](https://arxiv.org/abs/2405.14831)).
5. **Zep / Graphiti Solves Temporal Supersession Without Destructive Deletion:** Maintaining dual timelines—*valid time* ($T_{\text{valid}}$, when a fact held in reality) and *transaction time* ($T_{\text{tx}}$, when the agent learned or invalidated it)—enables point-in-time queries and contradiction resolution without losing audit history ([arXiv:2501.13956](https://arxiv.org/abs/2501.13956); [getzep/graphiti](https://github.com/getzep/graphiti)).
6. **Boundary Objects & Trading Zones Prevent Cross-Domain Semantic Leakage:** Star & Griesemer (1989) and Galison (2010) explain how disjoint epistemic communities cooperate without flattening local rigor: cross-wing tunnels must carry typed **Boundary Objects** (e.g., canonical FDO/Quipu envelopes, exact metric definitions) rather than raw context dumps ([DOI:10.1177/030631289019003001](https://doi.org/10.1177/030631289019003001); [DOI:10.7551/mitpress/9780262014724.003.0003](https://doi.org/10.7551/mitpress/9780262014724.003.0003)).
7. **Stafford Beer's VSM Maps Directly to Multi-Wing Palace Governance:** Local vault analysis of Beer's *Brain of the Firm* (offset `106,231`) plus [Beer (1984)](https://doi.org/10.1057/jors.1984.2) establishes that an 18-wing memory OS requires **System 1** (autonomous domain wings), **System 2** (anti-oscillation schema & collision damping), **System 3/3\*** (audit & FSRS/staleness verification), **System 4** (cross-wing N-of-18 scouting & PPR synthesis), and **System 5** (constitutional Gate-0 identity & zero-leakage policy).

---

## Detailed Analysis

### 1. Comparative Architecture Matrix: 2025–2026 SOTA Agentic Memory Systems

| System | Core Primitive | Write Path | Retrieval Engine | Temporal Supersession | Multi-Hop Graph | Primary Strength | Verified Weakness |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **MemPalace** ([GitHub](https://github.com/MemPalace/mempalace); [arXiv:2604.21284](https://arxiv.org/abs/2604.21284)) | `Wing -> Hall -> Room -> Closet -> Drawer` + AAAK | Zero-LLM verbatim + heuristic metadata | ChromaDB dense vector + `WHERE` metadata filter | Rudimentary triple flags | Minimal (exact-match triples) | `96.6%` local LongMemEval R@5; `$0` write cost; `~170` tok wake-up | AAAK drops recall by `12.4` pts; weak multi-hop & conflict resolution |
| **A-MEM** (NeurIPS 2025, [arXiv:2502.12110](https://arxiv.org/abs/2502.12110)) | Atomic Zettelkasten note with tags, keywords & links | LLM note generation + retrospective link evolution | Dense similarity + Zettelkasten neighbor expansion | Implicit via note evolution | Medium (1–2 hop associative links) | Dynamic retrospective refinement of older memories; strong LoCoMo QA | LLM write-path latency & token cost per ingested turn |
| **HippoRAG 2** ([arXiv:2502.14802](https://arxiv.org/abs/2502.14802)) | Open KG entity triples + verbatim passage nodes | LLM triple extraction + synonymy linking | Dense retrieval + **Personalized PageRank (PPR)** | Static KG unless re-indexed | **High** (global multi-hop spreading activation) | Unifies factual recall, sense-making, and multi-hop associative integration | Extraction overhead on write; no native bi-temporal invalidation |
| **Zep / Graphiti** ([arXiv:2501.13956](https://arxiv.org/abs/2501.13956)) | Episodic, Entity & Community subgraphs | Incremental entity/edge extraction | Hybrid semantic + BM25 + graph BFS | **Native Bi-Temporal** ($t_{\text{valid}}, t_{\text{invalid}}, t_{\text{tx}}$) | High (community + entity hops) | Clean point-in-time historical queries and non-destructive supersession | Graph database operational weight; LLM extraction cost |
| **Mem0** ([arXiv:2504.19413](https://arxiv.org/abs/2504.19413)) | Extracted user/session/agent memory facts (+ optional graph) | LLM `ADD / UPDATE / DELETE / NOOP` reconciliation | Vector + optional entity graph lookup | Destructive/overwrite `UPDATE`/`DELETE` | Optional graph tier | Low query token footprint and simple SaaS/OSS developer ergonomics | Lossy extraction risks dropping nuanced verbatim constraints |
| **Letta / MemGPT** ([arXiv:2310.08560](https://arxiv.org/abs/2310.08560)) | Core RAM blocks + Recall Log + Archival Storage | Agent self-directed tool edits (`core_memory_replace`) | Self-managed paging + archival vector search | Manual agent edits | None native | OS virtual-memory transparency; persistent persona/working state | Agent paging mistakes; high sensitivity to prompt compliance |
| **GraphRAG / LightRAG** ([2404.16130](https://arxiv.org/abs/2404.16130) / [2410.05779](https://arxiv.org/abs/2410.05779)) | Leiden community summaries / dual-level local+global KG | Offline/incremental KG + community clustering | Map-reduce community or dual-level vector+KG | Static corpus snapshots | High (global thematic synthesis) | Strong corpus-wide thematic summarization (`LightRAG` lowers indexing cost) | Poor fit for rapid per-turn episodic conversational updates |
| **Memory-R1 / MIRIX** ([2508.19828](https://arxiv.org/abs/2508.19828) / [2507.07957](https://arxiv.org/abs/2507.07957)) | RL-trained memory ops / 6-type multi-agent memory (Core, Episodic, Semantic, Procedural, Resource, Vault) | Policy-optimized / specialized manager agents | Multi-store routed retrieval | Managed per memory type | Modular cross-store | Specialized separation of episodic, procedural, and vault privacy tiers | Higher orchestration complexity and multi-model compute overhead |

### 2. Historical & Cybernetic Foundations of Cross-Domain Synthesis

1. **Camillo's Drawers & Llull/Bruno's Combinatorial Wheels:** As documented in Frances Yates's *The Art of Memory* (local vault `rhetoric-yeyts-iskusstvo-pamyati.md`, offset `48,906`), Giulio Camillo physically constructed a 7×7 wooden Theatre of Memory filled with literal **drawers (`yashchychky`)** storing indexed rhetorical excerpts—the exact 16th-century ancestor of MemPalace's `Wing/Room/Drawer` model. Ramon Llull's *Ars Magna* and Giordano Bruno's *De Umbris Idearum* extended static storage into **concentric rotating wheels**: placing independent domains on concentric rings so rotating Ring A against Ring B systematically generates cross-domain hypotheses (e.g., *FSRS Spaced Repetition* × *editorial_corpus Editorial Fact-Checking*). In unaided human cognition, Bruno's wheels hit Miller/Cowan working-memory overload; in computational agent memory, **combinatorial cross-wing tunnels** realize Bruno's wheels without human memory strain ([arXiv:1307.0254](https://arxiv.org/abs/1307.0254)).
2. **Star & Griesemer Boundary Objects + Galison Trading Zones:** When 18 specialized domains share a single flat vector store, terminology collides (e.g., *"stability"* means Lyapunov stability in control theory, FSRS days-to-90%-recall in cognitive science, and API SemVer stability in `email_service`). Star & Griesemer (1989) proved that heterogeneous institutional worlds collaborate via **Boundary Objects**—standardized repositories, ideal types, coincident boundaries, and standardized forms that preserve strict local semantics while exposing a shared cross-boundary interface ([DOI:10.1177/030631289019003001](https://doi.org/10.1177/030631289019003001)). Galison's **Trading Zones** add that cross-disciplinary exchange succeeds through compact pidgins/creoles (typed schemas, JSON envelopes, QUIPU attestations) rather than forcing a single monolithic ontology ([DOI:10.7551/mitpress/9780262014724.003.0003](https://doi.org/10.7551/mitpress/9780262014724.003.0003)).
3. **Stafford Beer's Viable System Model (VSM) & Requisite Variety:** Extracted from `psykholohiya-mozh-fyrmy.md` (offset `106,231`) and [Beer (1984)](https://doi.org/10.1057/jors.1984.2), **Ashby's Law of Requisite Variety** dictates that a controller's variety must match the variety of the environment it regulates. A single flat RAG store violates Requisite Variety: it collapses 18 domains into undifferentiated embedding noise. Beer's 5-system recursion resolves this:
   - **System 1 (Operations):** Each domain Wing (`editorial_corpus`, `science`, `eloquence`, `coding`, `email_service`, etc.) maintains local verbatim Drawers and local FTS5/schema invariants.
   - **System 2 (Coordination):** Naming conventions, OKF frontmatter schemas, and anti-Palace-Ghosting collision guards damp inter-wing naming oscillations.
   - **System 3 & 3\* (Internal Optimization & Audit):** FSRS v5 DSR salience decay, edition freshness checks, and `author != verifier` audits prune stale traces without erasing provenance.
   - **System 4 (Intelligence / Adaptation):** Cross-wing **N-of-18 Tunnels** and HippoRAG 2 PPR spreading activation scan outside each wing to synthesize novel cross-domain insights (mirroring Kolenda's spreading activation, vault offset `16,258`).
   - **System 5 (Policy / Identity):** Constitutional Gate-0 invariants (Zero-Leakage PII firewall, read-only corpus locks, QUIPU cryptographic attestation) govern all memory writes and reads.

### 3. Architectural Blueprint: TQR 18-Wing Palace & N-of-18 Tunnels

Uniting the verified strengths of all 2025–2026 architectures—while neutralizing each system's documented flaws—defines TQR's hybrid Palace specification:

| Layer | Design Choice | Borrowed Provenance | Defect Neutralized |
| :--- | :--- | :--- | :--- |
| **L0–L1 Addressing** | **18 Domain Wings** (`editorial_corpus`, `coding`, `science`, `eloquence`, `enterprise`, `capital_allocation`, `decision_making`, `quality`, `email_service`, `linguistics`, `ideation`, `leadership`, `automation_line`, `commands`, `evals_governance`, `okf`, `software_factory`, `artifacts`) + **Halls** (`facts`, `decisions`, `discoveries`, `events`, `failures`) + **Rooms** | MemPalace + VSM System 1 + Camillo Theatre | Eliminates flat-vector cross-domain collision while keeping `~170`-token L0 wake-up overhead |
| **Verbatim Drawer Grounding** | Immutable raw source/evidence Drawers indexed by SQLite FTS5 + `rg` + optional dense embeddings (`vector_disabled` resilient!) | MemPalace verbatim-first (`arXiv:2604.21284`) | Avoids lossy LLM extraction and eliminates single-point-of-failure Chroma HNSW outages |
| **Compressed Index Cards** | AAAK wake-up pointers paired strictly with Drawer IDs (never replacing verbatim retrieval!) | MemPalace AAAK + A-MEM metadata card | Captures ~170-token wake-up speed while avoiding the `12.4`-pt AAAK-only recall penalty |
| **Bi-Temporal Supersession** | `(subject, predicate, object, valid_from, valid_to, tx_recorded_at, superseded_by)` KG edges | Zep / Graphiti (`arXiv:2501.13956`) | Prevents historical editions (e.g., `DSM-IV`, `HOST 7.1`) from poisoning active queries while preserving full audit trail |
| **N-of-18 Cross-Wing Tunnels** | Typed Boundary-Object bridges (`analogous_to`, `falsifies`, `operationalizes`, `governs`, `supplies_metric`) traversed via **PPR spreading activation** | HippoRAG 2 (`arXiv:2502.14802`) + Llull/Bruno wheels + Star/Galison Boundary Objects | Enables multi-hop synthesis across any $k \le 18$ wings without leaking domain-private jargon |
| **Salience & Rehearsal Decay** | **FSRS v5 DSR** power-law retrievability ($R(t, S) = (1 + \frac{19}{81}\frac{t}{S})^{-0.5}$) scoring drawer freshness and prompting retrospective A-MEM evolution | Jarrett Ye FSRS v5 (`10.1145/3534678.3539081`) + A-MEM (`2502.12110`) | Replaces arbitrary TTL expiry with evidence-calibrated memory decay and prevents Ease Hell |

---

## Contrarian Views And Risks

1. **AAAK Compression Recall Regression (`-12.4` pts):** As measured in [arXiv:2604.21284](https://arxiv.org/abs/2604.21284), compressing memories into shorthand AAAK notation and retrieving solely against compressed text degrades LongMemEval recall by `12.4` percentage points relative to verbatim drawers. *Rule:* Use AAAK strictly as an L0/L1 *index header* or human rehearsal prompt; ALWAYS resolve ground-truth answers from verbatim Drawers or FTS5 full text.
2. **Retrieval Recall vs. End-to-End QA Gap:** Achieving `96.6%` Recall@5 means the right passage appears somewhere in top-5 candidates; downstream LLM synthesis still fails on temporal arithmetic, contradiction resolution, or multi-hop aggregation unless structured bi-temporal edges and explicit reranking/verification run before answering ([arXiv:2604.21284](https://arxiv.org/abs/2604.21284); [LongMemEval](https://arxiv.org/abs/2410.10813)).
3. **LLM Extraction Hallucination & Memory Poisoning:** Autonomous write paths (A-MEM, Mem0, Graphiti) that invoke LLMs to extract triples or rewrite prior notes risk compounding hallucinations across sessions—the agentic mirror of Loftus/Shaw human false-memory implantation. *Rule:* Keep write paths deterministic/verbatim by default, tag LLM-inferred edges as `epistemic_tier: inferred` (`verified: []`), and enforce `author != verifier` promotion gates.
4. **Cross-Wing Tunnel Proliferation & Semantic Drift:** Unbounded N-of-18 tunnels degrade a clean 18-wing palace back into a tangled hairball, violating VSM System 2 damping and causing cross-domain category errors (e.g., applying poetic metaphors from `eloquence` inside safety-critical `coding`/`email_service` contracts). *Rule:* Every tunnel MUST declare an explicit Boundary Object contract and directional `When NOT to Cross` guard.
5. **Vector Index Fragility vs. Deterministic Search Resilience:** Local HNSW vector stores (e.g., ChromaDB on WSL2) can corrupt or disable under concurrent writes. Coupling a palace tightly to vector search breaks availability; deterministic SQLite FTS5 (`?mode=ro`) + `rg` + JSON/SQLite KG adjacency guarantees 100% degraded-mode continuity.

---

## Open Questions

1. **Optimal PPR Damping Factor ($\alpha$) Across 18 Heterogeneous Wings:** Standard HippoRAG 2 uses homogeneous corpus graphs; should cross-wing tunnel edges carry lower transition probability than intra-wing room edges to prevent noisy far-domain leaps?
2. **Unified FSRS v5 Decay Constants for Agentic vs. Human Memory:** Human episodic traces follow `decay = -0.5, factor = 19/81` over days; should agentic Palace drawers calibrate stability $S$ in *session invocations* or *calendar days* (or dual-clock min-retrievability)?
3. **Automated Retrospective Evolution Guardrails (A-MEM × Quipu):** When a new scientific finding supersedes an older drawer, what deterministic AST/citation rule prevents an A-MEM evolution pass from corrupting cryptographically sealed QUIPU provenance?
4. **Evaluating N-of-18 Tunnels:** Neither LongMemEval nor LoCoMo benchmarks *cross-domain* multi-wing synthesis across 18 professional disciplines; TQR needs a dedicated sealed canary benchmark testing `2`-wing, `3`-wing, and `5`-wing tunnel queries.

---

## Sources

1. [GitHub — `MemPalace/mempalace` Official Repository](https://github.com/MemPalace/mempalace) — Source implementation of the local-first Wing/Hall/Room/Closet/Drawer spatial AI memory architecture and AAAK format.
2. [arXiv:2604.21284 — *Spatial Metaphors for LLM Memory: A Critical Analysis of the MemPalace Architecture* (2026)](https://arxiv.org/abs/2604.21284) — Independent empirical replication confirming 96.6% local LongMemEval R@5, metadata-filtering mechanics, and the 12.4-pt AAAK compression penalty.
3. [arXiv:2502.12110 — Xu et al. (2025), *A-MEM: Agentic Memory for LLM Agents* (NeurIPS 2025)](https://arxiv.org/abs/2502.12110) — Zettelkasten-inspired agentic memory introducing structured note attributes, dynamic linking, and retrospective memory evolution.
4. [GitHub — `agiresearch/A-mem` Official Repository](https://github.com/agiresearch/A-mem) — Reference implementation of NeurIPS 2025 A-MEM benchmarks and note-evolution pipeline.
5. [GitHub — `WujiangXu/A-mem-sys` System Implementation](https://github.com/WujiangXu/A-mem-sys) — Packaged Python system library for A-MEM Zettelkasten agent integration.
6. [arXiv:2405.14831 — Gutiérrez et al. (2024), *HippoRAG: Neurobiologically Inspired Long-Term Memory for Large Language Models*](https://arxiv.org/abs/2405.14831) — Foundational hippocampal indexing architecture combining open KGs with Personalized PageRank.
7. [arXiv:2502.14802 — Gutiérrez et al. (2025), *From RAG to Memory: Non-Parametric Continual Learning for Large Language Models (HippoRAG 2)*](https://arxiv.org/abs/2502.14802) — Integrates verbatim passage nodes with KG triples via PPR for unified factual, sense-making, and associative recall.
8. [GitHub — `OSU-NLP-Group/HippoRAG` Repository](https://github.com/OSU-NLP-Group/HippoRAG) — Official open-source codebase for HippoRAG and HippoRAG 2.
9. [arXiv:2501.13956 — Rasmussen et al. (2025), *Zep: A Temporal Knowledge Graph Architecture for Agent Memory*](https://arxiv.org/abs/2501.13956) — Bi-temporal knowledge graph design tracking valid time and transaction time across episodic and semantic subgraphs.
10. [GitHub — `getzep/graphiti` Bi-Temporal KG Engine](https://github.com/getzep/graphiti) — Core open-source temporal knowledge graph library powering Zep agent memory.
11. [arXiv:2504.19413 — Chhikara et al. (2025), *Mem0: Building Production-Ready AI Agents with Scalable Long-Term Memory*](https://arxiv.org/abs/2504.19413) — Production extraction/reconciliation memory layer with optional graph memory tier.
12. [GitHub — `mem0ai/mem0` Repository](https://github.com/mem0ai/mem0) — Official Mem0 Python/JS memory layer implementation.
13. [arXiv:2310.08560 — Packer et al. (2023), *MemGPT: Towards LLMs as Operating Systems*](https://arxiv.org/abs/2310.08560) — Virtual-context OS paging architecture separating core working memory from archival storage.
14. [GitHub — `letta-ai/letta` Repository](https://github.com/letta-ai/letta) — Stateful agent framework evolving MemGPT's tiered memory architecture.
15. [arXiv:2404.16130 — Edge et al. (2024), *From Local to Global: A Graph RAG Approach to Query-Focused Summarization*](https://arxiv.org/abs/2404.16130) — Microsoft GraphRAG using Leiden hierarchical community detection for global corpus synthesis.
16. [GitHub — `microsoft/graphrag` Repository](https://github.com/microsoft/graphrag) — Official Microsoft GraphRAG indexing and query framework.
17. [arXiv:2410.05779 — Guo et al. (2024), *LightRAG: Simple and Fast Retrieval-Augmented Generation*](https://arxiv.org/abs/2410.05779) — Dual-level local/global graph retrieval cutting GraphRAG indexing and query cost.
18. [GitHub — `HKUDS/LightRAG` Repository](https://github.com/HKUDS/LightRAG) — Official LightRAG implementation.
19. [arXiv:2508.19828 — Yan et al. (2025), *Memory-R1: Enhancing Large Language Model Agents to Manage and Utilize Memories via Reinforcement Learning*](https://arxiv.org/abs/2508.19828) — RL-optimized memory write, update, and retrieval policies for long-horizon agents.
20. [GitHub — `yansikuan/memory-r1` Repository](https://github.com/yansikuan/memory-r1) — Official Memory-R1 code and training recipes.
21. [arXiv:2507.07957 — *MIRIX: Multi-Agent Memory System for LLM-Based Agents* (2025)](https://arxiv.org/abs/2507.07957) — Modular six-type memory architecture (Core, Episodic, Semantic, Procedural, Resource, Knowledge Vault).
22. [GitHub — `Mirix-AI/MIRIX` Repository](https://github.com/Mirix-AI/MIRIX) — Official MIRIX multi-agent memory codebase.
23. [arXiv:2410.10813 — Wu et al. (2024), *LongMemEval: Benchmarking Chat Assistants on Long-Term Interactive Memory*](https://arxiv.org/abs/2410.10813) — Five-ability long-term memory benchmark testing information extraction, multi-session reasoning, knowledge updates, temporal reasoning, and abstention.
24. [GitHub — `xiaowu0162/LongMemEval` Benchmark Suite](https://github.com/xiaowu0162/LongMemEval) — Official dataset and evaluation harness for LongMemEval.
25. [arXiv:2402.17753 — Maharana et al. (2024), *Evaluating Very Long-Term Conversational Memory of LLM Agents (LoCoMo)*](https://arxiv.org/abs/2402.17753) — Multi-session longitudinal conversation benchmark used across A-MEM, Mem0, and Zep evaluations.
26. [GitHub — `snap-research/locomo` Benchmark Suite](https://github.com/snap-research/locomo) — Official LoCoMo benchmark dataset and scoring scripts.
27. [Star & Griesemer (1989) — *Social Studies of Science* (DOI:10.1177/030631289019003001)](https://doi.org/10.1177/030631289019003001) — Foundational theory of Boundary Objects enabling cross-domain coordination without forced consensus.
28. [Galison (2010) — *Trading Zones and Interactional Expertise*, MIT Press (DOI:10.7551/mitpress/9780262014724.003.0003)](https://doi.org/10.7551/mitpress/9780262014724.003.0003) — Trading Zone framework explaining exchange pidgins across distinct epistemic subcultures.
29. [Stafford Beer (1984) — *Journal of the Operational Research Society* (DOI:10.1057/jors.1984.2)](https://doi.org/10.1057/jors.1984.2) — Canonical formulation of the Viable System Model (Systems 1–5) and organizational cybernetics.
30. [Ye, Su & Cao (2022) — *ACM SIGKDD* (DOI:10.1145/3534678.3539081)](https://doi.org/10.1145/3534678.3539081) — Stochastic Shortest Path spaced-repetition theory powering FSRS v5 DSR salience decay.
31. [arXiv:1307.0254 — *The Art of Memory and the Growth of the Scientific Method*](https://arxiv.org/abs/1307.0254) — Bridges Camillo's Memory Theatre and Llull/Bruno combinatorial wheels to structured knowledge architectures.

---

## Rerun Inputs

- `workflow: deep-research`
- `topic: Cross-Domain Memory Palaces, Boundary Objects, VSM & SOTA 2025-2026 Agentic Memory Architectures`
- `depth: thorough`
- `output: markdown`
- `canonical_deep_urls: 31`
- `local_vault_cross_refs: Yates, Stafford Beer, Kolenda, Kurpatov, Shaw/Loftus`
- `date_utc: 2026-12-15`
