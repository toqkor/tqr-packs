---
type: Skill
name: context-cascade-architect
title: "Context Cascade Architect"
description: "Cascade Context Mapping (CCM), router synthesis, progressive disclosure hierarchy design, and token budgeting for AI agents."
status: stable
tags: [tqr, skill, battery-genesis-sdk]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: ["human:maintainer"]
stale_after: "2027-06-28"
---

## 📐 TQR Concept Contract

```yaml
routing:
  when:
    [
      context-cascade-architect,
      ccm,
      context-engineering,
      router-synthesis,
      progressive-disclosure,
      token-budgeting,
      context-architecture,
      layer-ownership,
      manual-rag,
    ]
  reads:
    - ../../ccm/README.md
    - ../../rules/battery-genesis-sdk.md
  never_load:
    - tests/fixtures/
  tools: [run_command, read_file, write_file, edit_file]
  computations: ["tqr-maintenance drift --json", "tqr doctor --json"]
  artifact: optional
```

# Skill: Context Cascade Architect (CCM & Router Engineering)

Design, synthesis, auditing, and maintenance of Cascade Context Mapping (CCM) hierarchies, progressive disclosure routers, and token budgets across TQR repositories.

---

## 🎯 The Core Problem: Context Explosion vs Rule Duplication

As agent-driven repositories scale, flat documentation files (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`) suffer from two symmetric failure modes:

1. **Context Explosion:** Satiating the prompt with rules from all domains causes confusion, cross-module rule poisoning, and high token costs.
2. **Rule Duplication:** Copying the same rule into multiple skill files leads to documentation rot; when one copy is updated, stale copies mislead the agent.

**Cascade Context Mapping (CCM)** solves both simultaneously by organizing repository knowledge into cascading layers connected by explicit references (never copies).

---

## 🏛️ The 4 Core Principles of CCM

| Principle | Operational Meaning in TQR |
| :--- | :--- |
| **Single Source of Truth** | Every rule lives in exactly one file. Skills *link* to standards via `file:///` paths, never duplicate them. |
| **Separation of Concerns** | Each layer owns one specific category of knowledge (router vs procedure vs standard vs entity vs infra). |
| **Just-In-Time (JIT) Loading** | Context is pulled dynamically at the exact turn needed, not preloaded at startup. |
| **Manual RAG** | Retrieval through structured file hierarchy and explicit links rather than probabilistic vector databases. Zero embeddings, zero vector pipelines. |

---

## 🧭 The 5-Layer Cascade Funnel

Every agent interaction resolves context sequentially through the 5-layer hierarchy:

```text
L0 Root Router       (AGENTS.md / GEMINI.md)
                         │  • Token budget strictly < 2,000 tokens
                         │  • Framework identity, safety invariants, registered domains
L1 Domain Router     (domains/<domain>/ccm/README.md)
                         │  • Subdomain index, active skills table, standard references
L2 Primary Skill     (skills/<skill>/SKILL.md)
                         │  • Procedural execution workflow, how to verify (< 24 KB cap)
L3 JIT Concepts      (standards/, rules/, entities/, infrastructure/)
                         │  • Loaded on demand via explicit links; never inlined
L4 Work & Verify     (Targeted search -> surgical edit -> machine receipt)
```

> [!IMPORTANT]
> **Exception (Direct Search First):** If the user request names an exact file path, symbol, class name, or explicit error string, jump directly to localized inspection.
> **Cascade First:** For broad, structural, or domain requests, always navigate through the Cascade before touching code.

---

## 📂 The Layer Ownership Matrix

When authoring or placing a new piece of documentation, determine its single correct home using this matrix:

```text
Who does the rule concern?
  ├── Task Procedure ("How to execute X")       ──> L2 Primary Skill (skills/<skill>/SKILL.md)
  ├── Cross-Cutting Policy (Style, typing, sec) ──> L3 Shared Standard (standards/<std>.md)
  ├── domain Domain Logic (Billing, auth)      ──> L3 Domain Rule (domains/<domain>/rules/)
  ├── Specific Data Model (User, Token, Schema)  ──> L3 Entity Rule (entities/<entity>.md)
  ├── Runtime / Environment / Tooling Config     ──> L3 Infrastructure Note (infrastructure/)
  └── Repeatable Human/Agent Runbook Workflows   ──> L3 Manual Command Runbook (runbooks/)
```

### The 3 Placement Questions:
1. *Who does it concern?* (Map to one specific layer).
2. *How frequently does it change?* (Stable $\to$ Root/Domain router; Volatile $\to$ Specific standard).
3. *Does it duplicate existing text?* (If yes $\to$ Link, do not rewrite).

---

## 🛠️ High-Performance Router Synthesis

Every router (L0 or L1) must adhere to the standard schema:

```markdown
---
type: Reference
title: "<Domain> Router"
description: "L1 entry point for <Domain>, defining registered skills and standards."
tags: [tqr, ccm, routing, <domain>]
status: stable
generated: { by: "human:architect", at: "2026-10-19T19:50:00Z" }
verified:
  - { by: "human:architect", at: "2026-10-19T19:50:00Z" }
stale_after: "2027-04-19"
ccm_layer: domain-router
tqr_version: "2026.10.20"
---

# <Domain> Router — TQR Framework

## 🔀 Registered Skills & Workflows
| Skill | Trigger Keywords | Path |
| :--- | :--- | :--- |
| `<skill-name>` | `keyword1, keyword2` | [SKILL.md](file://~/.local/share/tqr/skills/context-cascade-architect/SKILL.md) |

## 📚 Standard References (JIT Load Only)
- [Coding Standard](~/.local/share/tqr/okf/standards/cascade-context-mapping.md) — Description.
```

---

## ⚖️ Token Budgeting & Hard Cap Enforcement

1. **L0 Root Router Budget Gate:**
   - The root router must load in strictly $< 2,000$ tokens ($\approx 8,000$ bytes).
   - Audited via:
     ```bash
     python3 harness/lint/l0-budget.py
     ```
2. **Skill Hard Cap Invariant:**
   - Every `SKILL.md` must be strictly $< 24\text{ KB}$ ($< 24,576\text{ bytes}$).
   - Audited via:
     ```bash
     python3 tqr gate0 --json # audit-skills
     ```
3. **Prefix Stability & KV-Cache Alignment:**
   - Keep the "Stable Head" byte-identical across sessions to maintain $90\%+$ cache hits.
   - Never inject volatile per-turn timestamps into L0/L1 text.

---

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and must always use the `tqr` Python package (`import tqr`, `from tqr import TQRClient`, or `tqr.batteries`) and the unified CLI (`tqr battery run context-cascade-architect`) for all subroutines, verification checks, and state transitions. Never bypass the `tqr` runtime or Gate 0 security invariants.
