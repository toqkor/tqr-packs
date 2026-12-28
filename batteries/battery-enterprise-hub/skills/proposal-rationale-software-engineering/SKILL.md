---
type: Skill
name: proposal-rationale-software-engineering
title: "Proposal Rationale Software Engineering"
description: "Software Engineering First-Principles 5-Layer Proposal Rationale for RFCs, ADRs, refactorings, migrations, security hardening, and systems blueprints."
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
      software-engineering,
      rfc,
      adr,
      refactoring,
      migration,
      security-hardening,
      systems-architecture,
      coding-blueprint,
      api-design,
    ]
  reads:
    - okf/standards/proposal-rationale.md
    - okf/standards/artifacts.md
  never_load:
    - okf/ccm-playbook.md
  tools: [call_mcp_tool, run_command, read_file, write_file, edit_file]
  artifact: optional
```

# Skill: Software Engineering 5-Layer Proposal Rationale (`v2.0.0`)

Enforces study-grade, first-principles technical explanations for software updates, migrations, refactorings, security fixes, ADRs, and PRs.

---

## 🎯 Trigger Conditions

Activate this skill when:
- Authoring `plan.md`, MADR 4.0 ADRs, RFCs, PR rationale sections, or migration blueprints.
- Explaining *why* specific OS syscalls, concurrency locks, memory layouts (`__slots__`), protocol headers, or `SemVer` shims were chosen.
- Auditing multi-decision engineering specs to catch changelog-only rationales, RLHF sycophancy (`RAT-037`), LLM/RAG without simple baselines (`RAT-038`), unguarded `CWE-*` failure modes, or missing rollback gates.
- **Target Audiences:** `staff_principal_engineer`, `ml_ai_systems_engineer`, `security_appsec_auditor`, `autonomous_ai_agent`, `cto_vp_engineering` (export formats: `madr`, `github-pr`, `y-statement`, `ml-design-doc`, `agent-handoff`).
- **When NOT to Use:** Typo fixes, formatting, single-symbol renames (`bypass` tier), or machine wire payloads.

---

## 🧱 The 5 Software Engineering Layers (General -> Specific)

1. **CS / OS / Protocol Fundamentals**: Underlying kernel, inode/FD, memory, type-system, cryptography, or wire-protocol principles.
2. **Threat Model / Failure Mode**: Exact `CWE-*` attack vector, `TOCTOU` race window, `OOM`/FD math, or silent degradation in naive code.
3. **Engineering Trade-off & Design Choice**: Concrete alternatives rejected across safety, latency, and complexity; *Via Negativa* cuts; and **major-version compatibility (`SemVer`)** (`N.x` opt-in vs `v(N+1).0.0` breaking boundary).
4. **Language Runtime & Stdlib Implementation**: Exact syscalls, POSIX flags, stdlib primitives, AST/logging hooks, and package/SDK symbol names.
5. **SDK / Package Use Cases & Edge Cases**: Production topologies, concurrency conditions, invalid-input guards, TDD/fuzz gates, and feature-flag rollback triggers.

---

## 🛠️ Execution via `tqr` Package, CLI & MCP

```python
from tqr import TQRClient

client = TQRClient()
tpl = client.pdd.rationale_template(
    title="Descriptor-Pinned File Streaming",
    proposal_type="refactoring",
    variant="software-engineering",
    decisions=["Eliminate TOCTOU Path Checks"],
)
report = client.pdd.verify_rationale(tpl, variant="software-engineering")
```

- **CLI:**
  - `tqr pdd rationale --template --variant software-engineering --type migration --decisions "Decision A,Decision B"`
  - `tqr pdd rationale path/to/adr.md --variant software-engineering --export-format madr`
- **Battery:** `tqr battery run proposal-rationale --target path/to/adr.md`
- **MCP:** `tqr_proposal_rationale` (`action="verify"` or `"template"`) or `tqr_pdd_speckit_verify(rationale_markdown=...)`.

---

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and must always use the `tqr` Python package (`import tqr`, `from tqr import TQRClient`, or `tqr.batteries`) and the unified CLI (`tqr battery run proposal-rationale`) for all subroutines, verification checks, and state transitions. Never bypass the `tqr` runtime or Gate 0 security invariants.
