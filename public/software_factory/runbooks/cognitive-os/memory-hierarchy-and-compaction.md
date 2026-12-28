---
type: Runbook
title: "Runbook: Tiered Memory & Context Dynamics"
description: "Core/Recall/Archival memory tiers, stable-head prompt cache, tombstone GC, ExpeL, and Voyager."
tags: [cognitive-os, memory, context-compaction, caching]
status: stable
generated: { by: "process:tqr-import-pipeline", at: "2026-10-20T07:40:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-10-20T07:40:00Z" }
stale_after: "2027-04-20"
ccm_layer: runbooks
domain: coding
subdomain: cognitive-os
tqr_version: "2026.10.20"
---

## 4. Memory Hierarchy, Context Dynamics & Caching

Context is the scarcest and most expensive resource in LLM agent systems. APEX-OS provides a tiered memory structure, prompt cache alignment, and information-theoretic compaction.

### 4.1 Tiered Memory Hierarchy (Core, Recall, Archival)
---
type: Standard
title: Letta Tiered Memory Hierarchy Standard
description: Operating system-inspired memory architecture dividing agent state into Core, Recall, and Archival tiers.
tags: [open-spec, standards, letta, memgpt, tiered-memory, core-memory, archival-memory]
status: stable
generated: { by: "agent-runner", at: "2026-09-06T20:34:00Z" }
verified:
  - { by: "human:architect", at: "2026-09-06T20:33:25Z" }
stale_after: "2027-03-06"
apex_version: "1.0.0"
---

# Letta Tiered Memory Hierarchy Standard

## 1. Memory Architecture
Agent state is strictly stratified into three tiers to prevent context exhaustion and retain high cognitive fidelity:

| Tier | Analogy | Target Storage | Token Budget | Update Frequency |
|:---|:---|:---|:---:|:---|
| **Tier 1: Core Memory** | RAM / Registers | `active_context.md` | $< 250$ tokens | Every turn |
| **Tier 2: Recall Memory** | Cache / Paging | Windowed tool receipts in transcript | $< 1,000$ tokens | Sliding window (last 20 steps) |
| **Tier 3: Archival Memory** | NVMe / File System | `open-spec/` standards, domain appendices | Unlimited on disk (JIT only) | On-demand associative lookup |

## 2. Memory Invariants
- Core Memory MUST be ephemeral and tightly bounded.
- Archival knowledge is NEVER dumped into prompt context; it is retrieved via explicit JIT references.


### 4.2 Prompt Cache Alignment (Stable Head / Volatile Tail)
---
type: Standard
title: Prompt Caching & Prefix Stability Specification
description: Standard for maximizing LLM KV-cache reuse, prefix determinism, and latency reduction via the Stable Head, Volatile Tail pattern.
tags: [open-spec, caching, context-engineering, performance]
status: stable
generated: { by: "agent-runner", at: "2026-09-06T20:02:00Z" }
verified:
  - { by: "human:architect", at: "2026-09-06T20:00:16Z" }
stale_after: "2027-03-06"
ccm_layer: standard
apex_version: "1.0.0"
---

# Prompt Caching & Prefix Stability Specification

**Spine:** engineered context + validated spec + closable verification + measured harness.

---

## 🎯 Intent: Why Prefix Stability Matters
Modern LLM inference engines (Claude, Agent-LLM, GPT-4) leverage Key-Value (KV) caching to reuse computed attention states for prompt prefixes.
* When prompt prefixes are **byte-identical**, the model hits the KV cache, cutting input token costs by **50% to 90%** and time-to-first-token (TTFT) by **80%**.
* Inserting a single dynamic character (e.g. timestamp, random session ID, or volatile greeting) at the start of a prompt **invalidates the entire cache** for subsequent turns.

---

## 📜 The "Stable Head, Volatile Tail" Architectural Pattern

Every agent interaction under APEX-OS MUST structure its context window into two distinct zones:

```text
┌────────────────────────────────────────────────────────┐
│ 1. THE STABLE HEAD (Static, Cached Prefix — 90%+ Hits) │
│    • System Instructions & Identity                   │
│    • L0 Root Router (AGENTS.md / GEMINI.md)            │
│    • Tool Schemas & ACI Specifications                │
│    • Canonical Standards & Negative Knowledge          │
├────────────────────────────────────────────────────────┤
│ 2. THE VOLATILE TAIL (Dynamic, Per-Turn Context)       │
│    • Active Scope (artifacts/<scope>/active_context.md)│
│    • Real-time User Prompt                             │
│    • Recent Tool Outputs & Sensor Receipts            │
└────────────────────────────────────────────────────────┘
```

---

## 🛡️ Prefix Invariants

1. **No Ephemeral Timestamps in L0:** `AGENTS.md` and domain routers MUST NOT inject dynamic execution timestamps or runtime counters into static markdown text. (Frontmatter `verified.at` uses static ISO dates, not per-turn runtime clocks).
2. **Deterministic File Ordering:** When JIT standards or skills are loaded, they MUST be loaded in lexicographical or defined matrix order, never based on non-deterministic filesystem iteration.
3. **Byte-Identical Whitespace:** Indentation, newlines, and headers in framework files MUST remain strictly consistent across sessions.

---

## 🔍 Sensor Verification

The sensor `harness/lint/cache_audit.py` checks all L0/L1 root files for cache-invalidating dynamic expressions and measures prefix stability.


### 4.3 Information-Theoretic Context Compactor (Extractive Noise Pruning)
---
type: Standard
title: Information-Theoretic Context Compactor Standard
description: Protocol for rule-based, lossless and near-lossless extractive context compression, pruning boilerplate and log noise.
tags: [open-spec, standards, context-compaction, token-efficiency, llmlingua, information-theory]
status: stable
generated: { by: "agent-runner", at: "2026-09-06T21:05:00Z" }
verified:
  - { by: "human:architect", at: "2026-09-06T21:02:30Z" }
stale_after: "2027-03-06"
apex_version: "1.0.0"
---

# Information-Theoretic Context Compactor Standard

## 1. Principle & Motivation
Large contexts degrade reasoning fidelity (the "lost in the middle" effect) and inflate token costs. Inspired by LLMLingua-2 and extractive summarization, APEX-OS applies deterministic, zero-dependency token compaction to large payloads (logs, traces, raw data) before feeding them into LLM reasoning loops.

---

## 2. Compaction Rules & Strategies

1. **Repetitive Trace Pruning:** Condense repetitive log lines (e.g., `100 identical polling loops`) into summarized occurrence counts (`[repeated x100]`).
2. **Boilerplate Stripping:** Remove generic markdown spacers, redundant license headers, and ASCII borders that carry zero decision entropy.
3. **Salient Anchor Preservation:** Retain all timestamps, error codes, file paths, line numbers, variable names, and assertion messages verbatim.
4. **Compaction Metric:** Measured as Compression Ratio $R = 1 - (T_{compacted} / T_{raw})$. Target: $R \ge 0.40$ (40%+ reduction) on noisy outputs.

---

## 3. Tooling
- **Sensor:** `harness/context_compactor.py`


### 4.4 Memory Half-Life & Tombstone Garbage Collection
---
type: Standard
title: Ebbinghaus Memory Decay & Epistemic Ephemerality Specification
description: Cognitive decay standard categorizing memory artifacts into ephemeral, operational, and archival tiers with automatic half-life compaction.
tags: [open-spec, memory, decay, ebbinghaus, context-engineering]
status: stable
generated: { by: "agent-runner", at: "2026-09-06T20:10:00Z" }
verified:
  - { by: "human:architect", at: "2026-09-06T20:06:18Z" }
stale_after: "2027-03-06"
ccm_layer: standard
apex_version: "1.0.0"
---

# Ebbinghaus Memory Decay & Epistemic Ephemerality Specification

**Spine:** engineered context + validated spec + closable verification + measured harness.

---

## 📉 Concept: Cognitive Half-Life for Agent Memory
Human memory naturally prunes low-utility details via the **Ebbinghaus Forgetting Curve**.
Without deliberate forgetting, an AI agent suffers from **Context Satiation** and **Attention Pollution**—retaining hundreds of temporary debug lines, obsolete scratch thoughts, and transient log snippets.

---

## ⏳ Memory Tier Taxonomy

| Decay Tier | Half-Life | Target Artifacts | Retention Policy |
| :--- | :--- | :--- | :--- |
| **`ephemeral`** | **2 Hours** | Raw grep outputs, scratch test scripts, temporary diffs | Automatically compacted into 1-line tombstones unless reinforced by an exit-code-0 receipt. |
| **`operational`** | **7 Days** | Active task notes, ongoing epic trackers, benchmark logs | Retained throughout active epic execution; archived upon task completion. |
| **`archival`** | **Permanent** | OPEN-SPEC standards, signed rules, production skills, PBOM manifests | Immutable; protected by Merkle attestation hashes. |

---

## 🧹 Decay Sweeper

The utility `harness/context_gc.py --decay` sweeps temporary workspaces, applying mathematical half-life decay to prune obsolete memory artifacts into compact tombstones.


### 4.5 Experiential Trajectory Distillation (Heuristic Extraction)
---
type: Standard
title: ExpeL Experiential Trajectory Distillation Standard
description: Cross-session experiential learning, failure post-mortems, and atomic heuristic indexing without fine-tuning.
tags: [open-spec, standards, expel, experience, trajectory-distillation, learning]
status: stable
generated: { by: "agent-runner", at: "2026-09-06T20:34:00Z" }
verified:
  - { by: "human:architect", at: "2026-09-06T20:33:25Z" }
stale_after: "2027-03-06"
apex_version: "1.0.0"
---

# ExpeL Experiential Trajectory Distillation Standard

## 1. Principle
True agentic intelligence accumulates knowledge across sessions. The ExpeL standard captures verified execution trajectories, extracts concise generalizable heuristics, and stores them in an indexed experience ledger.

## 2. Experience Lifecycle
1. **Harvesting:** On session completion, scan `transcript.jsonl` for resolved blockers and corrective feedback.
2. **Distillation:** Formulate the extracted lesson into an atomic card (`open-spec/experiences/EXP-XXX.md`):
   - Trigger Condition: When does this lesson apply?
   - Anti-Pattern: What mistake was made?
   - Corrective Heuristic: What is the optimal action?
3. **Recall:** During JIT Cascade routing, query relevant experience cards before formulating plans.


### 4.6 Curricular Skill Mastery & Contract Gates
---
type: Standard
title: Voyager Curricular Skill Contract Standard
description: Formal specification of executable preconditions, postconditions, and test witnesses for agent skills.
tags: [open-spec, standards, voyager, skills, curriculum, preconditions, postconditions]
status: stable
generated: { by: "agent-runner", at: "2026-09-06T20:34:00Z" }
verified:
  - { by: "human:architect", at: "2026-09-06T20:33:25Z" }
stale_after: "2027-03-06"
apex_version: "1.0.0"
---

# Voyager Curricular Skill Contract Standard

## 1. Principle
Skills in APEX-OS are not passive markdown notes; they represent executable capability modules within an evolving curriculum. Every skill must explicitly declare its operational contracts.

## 2. Mandatory Contract Schema
Every `SKILL.md` must declare under `routing`:
```yaml
curriculum:
  preconditions:
    - "Path or environment invariant required before execution"
  postconditions:
    - "Verifiable invariant guaranteed after execution"
  witness: "harness/lint/<sensor>.py"
```

## 3. Enforcement
The `curriculum_gate.py` sensor audits all skills in `skills/` to ensure no orphan or unverified skills exist.


---
