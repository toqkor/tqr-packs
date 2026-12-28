---
type: Skill
name: proposal-rationale
title: "Proposal Rationale"
description: "Implementation-independent umbrella skill & router for 5-layer First-Principles Proposal Rationale across both Generic (strategy, product, policy) and Software Engineering (architecture, RFCs, refactorings) domains."
status: draft
tags: [tqr, skill, battery-enterprise-hub]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

## 📐 TQR Concept Contract

```yaml
routing:
  when:
    [
      proposal,
      rationale,
      decision,
      migration,
      upgrade,
      improvement,
      refactoring,
      architecture,
      adr,
      blueprint,
      design-doc,
      strategy-memo,
    ]
  reads:
    - okf/standards/proposal-rationale.md
    - okf/standards/artifacts.md
  never_load:
    - okf/ccm-playbook.md
  tools: [call_mcp_tool, run_command, read_file, write_file, edit_file]
  artifact: optional
```

# Skill: First-Principles 5-Layer Proposal Rationale (`v2.0.0`, Implementation-Independent)

Routes and verifies non-trivial decisions across **General -> Specific** 5-layer first principles, independent of any single backend engine.

---

## 🔀 Variant Routing Matrix

| Request Context | Route to Specialized Skill | Profile / Variant |
| :--- | :--- | :--- |
| **Non-code / General Decisions** (executive strategy, product bets, pricing, policy, ops, research) | [`proposal-rationale-generic`](../proposal-rationale-generic/SKILL.md) | `generic` / `product-domain` / `scientific-research` |
| **Code & Systems Decisions** (RFCs, ADRs, refactorings, migrations, security hardening, OS/runtime) | [`proposal-rationale-software-engineering`](../proposal-rationale-software-engineering/SKILL.md) | `software-engineering` / `ai-ml-systems` / `security-governance` |

---

## 🔌 Implementation Independence (Pluggable Backends)

This skill defines the **epistemic contract**, not a single implementation. `tqr.pdd.rationale` resolves backends transparently via `RationaleBackend` (`backend="auto"`):

1. **`rationale-engine` OSS Backend (Preferred when installed):** Clean-room Python + Pure Safe Rust (`< 80 µs`), 36 epistemic rules, MCDA $\pm 15\%$ sensitivity, 4 export formats (`5-layer`, `madr`, `github-pr`, `executive-memo`), 7-Law FSM, and 11-tool standalone MCP (`rationale-engine mcp`).
2. **`tqr-native` Pure-Stdlib Backend (Zero-External-Dependency Fallback):** Self-contained TQR adapter supporting multi-decision parsing, code-fence isolation, One-Way Door kill-criteria gates, and `Constitution` compliance.
3. **`remote-http` Backend:** Dispatches to `TQRClient(base_url=...)` FastAPI `/api/v1/pdd/rationale`.

---

## 🧠 Why & When to Use With AI / LLM / ML / Agentic AI (4 Rigor Tiers)

- **Why:** Counters RLHF sycophancy (`RAT-037`), prevents post-hoc Chain-of-Thought rationalization (*Step-Back Abstraction* L1 before L4), enforces external symbolic `LLM-Modulo` verification, preserves causal intent across multi-agent compaction (`agent-handoff`), and blocks LLM/RAG hype without simple baselines (`RAT-038`).
- **4 Rigor Tiers (`TQRClient().pdd.advise_rationale(task, audience=...)`):**
  - `bypass`: Typos, formatting, CSS tweaks, single-symbol renames, wire payloads (`JSON-RPC`/`SQL`).
  - `compact_inline`: Small reversible 2-way PRs or subagent handoffs (`y-statement`, `agent-handoff`).
  - `standard_5_layer`: RFCs/ADRs, RAG/LLM pipelines, pricing & product bets.
  - `strict_one_way_gate`: Irreversible **One-Way Doors** requiring MCDA $\pm 15\%$ + numeric kill criteria (`RAT-042`).
- **8 Audiences:** `autonomous_ai_agent`, `staff_principal_engineer`, `ml_ai_systems_engineer`, `security_appsec_auditor`, `cto_vp_engineering`, `ceo_board_investor`, `product_ops_lead`, `scientific_reviewer`.
- **50-Example Global Benchmark:** See `competitive_landscape_50_examples_and_ai_guide.md`.

---

## 🛠️ Execution via `tqr` Package, CLI & MCP

```python
from tqr import TQRClient

client = TQRClient()
tpl = client.pdd.rationale_template(
    title="Regional Hub Consolidation",
    proposal_type="decision",
    variant="generic",
    decisions=["Consolidate 3 Depots into 1 Hub"],
)
report = client.pdd.verify_rationale(tpl, variant="generic", backend="auto")
```

- **CLI:** `tqr pdd rationale path/to/proposal.md --variant generic|software-engineering --backend auto`
- **Battery:** `tqr battery run proposal-rationale --target path/to/proposal.md`
- **MCP:** `tqr_proposal_rationale` (`action="template"` or `"verify"`) or standalone `rationale-engine` MCP (`rationale_chain`, `rationale_mcda`, `rationale_export`).

---

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and must always use the `tqr` Python package (`import tqr`, `from tqr import TQRClient`, or `tqr.batteries`) and the unified CLI (`tqr battery run proposal-rationale`) for all subroutines, verification checks, and state transitions. Never bypass the `tqr` runtime or Gate 0 security invariants.
