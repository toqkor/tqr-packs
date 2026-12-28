---
type: Skill
name: proposal-rationale-generic
title: "Proposal Rationale Generic"
description: "Generic First-Principles 5-Layer Proposal Rationale for executive strategy, product bets, pricing, policy, operations, domain, and research decisions."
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
      strategy,
      executive-brief,
      product-decision,
      pricing,
      policy,
      operations,
      investment-memo,
      pre-mortem,
      mcda,
      generic-rationale,
    ]
  reads:
    - okf/standards/proposal-rationale.md
  never_load:
    - okf/ccm-playbook.md
  tools: [call_mcp_tool, run_command, read_file, write_file, edit_file]
  artifact: optional
```

# Skill: Generic First-Principles 5-Layer Proposal Rationale (`v2.0.0`)

Structures and audits **non-software / cross-industry decisions** — executive memos, product strategy, pricing, vendor selection, organizational policy, and research bets — from invariant axioms down to falsifiable kill criteria.

---

## 🎯 Trigger Conditions

Activate this skill when:
- Writing an executive decision brief, product strategy memo, pricing proposal, vendor build-vs-buy evaluation, or policy change.
- Evaluating irreversible (**One-Way Door**) commitments that require pre-mortem risk asymmetry and explicit numeric abort triggers (`RAT-042`).
- Running Multi-Criteria Decision Analysis (MCDA) where $\pm 15\%$ weight sensitivity could flip the winning option.
- **Target Audiences:** `ceo_board_investor`, `product_ops_lead`, `scientific_reviewer`, `cto_vp_engineering` (export formats: `executive-memo`, `5-layer`).
- **When NOT to Use:** Routine status updates, reversible micro-tweaks (`bypass` tier), or raw machine telemetry.

---

## 🧱 The 5 Generic Layers (General -> Specific)

1. **First-Principles Laws & Domain Axioms**: Physical, economic, legal, unit-economic, or behavioral invariants governing the problem.
2. **Pre-Mortem Failure Modes, Risks & Asymmetry**: Assume the initiative failed 12 months later; trace the failure cascade and downside tail risk.
3. **Alternatives Matrix, *Via Negativa* & Reversibility Door**: Compare `>= 2` concrete alternatives (including doing nothing / subtracting complexity) and classify as **One-Way Door** (irreversible) or **Two-Way Door** (reversible).
4. **Concrete Operational Mechanism & Ownership Bindings**: Specify exact workflows, budget caps, SLAs, incentives, and a single-threaded owner.
5. **Stress Edge Cases, Metrics & Falsifiable Kill Criteria**: Define peak/adversarial boundary cases, leading metrics, and numeric stop-loss/rollback triggers.

---

## 🛠️ Execution via `tqr` Package, CLI & MCP

```python
from tqr import TQRClient

client = TQRClient()
tpl = client.pdd.rationale_template(
    title="Enterprise Tier Pricing Migration",
    proposal_type="decision",
    variant="generic",
    decisions=["Introduce Usage-Based Floor"],
)
report = client.pdd.verify_rationale(tpl, variant="generic", door_type="one_way")
```

- **CLI:**
  - `tqr pdd rationale --template --variant generic --title "Pricing Migration"`
  - `tqr pdd rationale path/to/memo.md --variant generic --export-format executive-memo`
- **Battery:** `tqr battery run proposal-rationale --target path/to/memo.md`
- **MCP:** `tqr_proposal_rationale(action="verify", proposal_type="general", ...)`

---

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and must always use the `tqr` Python package (`import tqr`, `from tqr import TQRClient`, or `tqr.batteries`) and the unified CLI (`tqr battery run proposal-rationale`) for all subroutines, verification checks, and state transitions. Never bypass the `tqr` runtime or Gate 0 security invariants.
