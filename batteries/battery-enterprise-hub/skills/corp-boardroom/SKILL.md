---
type: Skill
name: corp-boardroom
title: "Corp Boardroom"
description: "Convene an executive boardroom review across Engineering, Data/AI, Commercial, Knowledge/domain, Creative/domain, Wellbeing/Union, QA/Reliability (READ_ONLY veto), PMO flow, and Dual-Ladder Principal IC."
status: draft
tags: [tqr, skill, battery-enterprise-hub]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# `/corp-boardroom` - Executive Decision & Arbitration Playbook (v2.4.0)

## Purpose
Run structured, low-overhead executive reviews across the 105-role matrix (`104` AI + `human:maintainer`) and 10 horizontal guilds before committing capital, architectural changes, domain editorial canon shifts, or multi-squad capacity. Every boardroom session resolves in bounded turns using only native `agy` tools.

## Quorum & Authority Matrix
| Seat | Agent ID | Write Mode | Core Vote / Veto |
| :--- | :--- | :--- | :--- |
| CEO / Chief of Staff | `corp-ceo-chief-of-staff` | Read/Write | Strategic alignment, cross-VP tie-breaking (`TWO_WAY_DOOR`) |
| VP Engineering | `corp-vp-engineering` | Read/Write | Technical feasibility, system boundaries, delivery cost |
| VP Commercial | `corp-vp-commercial` | Read/Write | Buyer value, unit economics, GTM timing |
| VP Knowledge, Docs & domain Encyclopedia | `corp-vp-knowledge-domain` | Read/Write | Ontology fit, provenance, domain editorial governance |
| CDO Data & Analytics | `corp-cdo-data-analytics` | Read/Write | Data contracts, telemetry, AI/ML readiness |
| CCO Creative Director | `corp-cco-creative-director` | Read/Write | domain invention, divergent framing, brand/UX coherence |
| VP QA & Reliability | `corp-vp-qa-reliability` | `READ_ONLY` (`write_access: false`) | Binding `NO_GO` veto on unverified/unsafe gates |
| Trade Union / Wellbeing Rep | `corp-trade-union-rep` | `READ_ONLY` (`write_access: false`) | Workload sustainability, cognitive-load & ethical guard |
| Director of PMO | `corp-director-pmo` | Read/Write | Kanban WIP capacity, TOC constraint impact, 12-Week fit |
| Staff / Principal IC | `corp-staff-principal-ic` | Read/Write | Rainwater/Google Dual-Ladder technical reality check |
| domain Director / Editor-in-Chief | `domain-director` / `domain-editor-in-chief` | Read/Write | domain institutional & encyclopedic canon sign-off |

## 4-Step Boardroom Protocol

### 1. Proposal Framing (Stage 0)
- Inspect relevant specs or telemetry via `read_file` (or delegate multi-file recon `>3` files to `flash` scouts via `invoke_subagent`) and optionally verify org/role boundaries via `tqr enterprise org` or `tqr enterprise role` (`action="competency_matrix"`).
- Review `JobSpec` automation tier (`type_i_trivial`..`type_iv_human_only`), `work_horizon`, and SIPOC `PlaybookSpec` completeness via `ent_governance` (`action="audit_job_catalog"`), keeping `type_iv_human_only` work as `human_owned`.
- Classify the decision door:
  - `TWO_WAY_DOOR`: Reversible internally; resolved in 1 boardroom round.
  - `ONE_WAY_DOOR`: Irreversible schema, legal, pricing, security, or domain canon commitment; requires explicit Founder (`human:maintainer`) sign-off via `send_message`.

### 2. Parallel Functional Assessment
Invoke the minimal relevant seats in parallel (`invoke_subagent`) with a shared read-only brief and disjoint output targets:
- `corp-vp-engineering` + `corp-staff-principal-ic`: verify architecture, blast radius, and whether a spike prototype is needed.
- `corp-cdo-data-analytics` + `corp-cco-creative-director`: assess data/AI governance and domain creative leverage.
- `corp-vp-commercial`: score commercial leverage and opportunity cost.
- `corp-vp-knowledge-domain` (+ `domain-director` / `domain-editor-in-chief` / `domain-logician` for domain initiatives): verify taxonomy alignment, formal logic, and zero-drift knowledge updates.
- `corp-director-pmo`: check active Kanban WIP limits, `MAX_SPAN_OF_CONTROL <= 7`, TOC system constraint load, and 12-Week Year scorecard alignment.

### 3. Independent QA, Logic & Wellbeing Audit
- Invoke `corp-vp-qa-reliability` (`READ_ONLY`, `write_access: false`) to inspect acceptance criteria, rollback paths, and Gate-0 compliance (`call_mcp_tool` -> `tqr_gate0_inspect`).
- For organizational/process changes affecting squad load, consult `corp-trade-union-rep` or `corp-org-psychologist` (`READ_ONLY`).
- Any `NO_GO` from `corp-vp-qa-reliability` blocks execution until remediated by an owning write-capable agent.

### 4. Resolution & Handoff
- Synthesize a crisp decision record and, if approved, transition directly to `/corp-squad-dispatch` (or `/domain-editorial-matrix` for domain workflows) for wave execution.
- Notify the Founder via `send_message` whenever a `ONE_WAY_DOOR` trade-off or unresolved tie occurs.

## Boardroom Resolution Contract (YAML)
```yaml
decision_id: "<scope-slug>"
door_type: TWO_WAY_DOOR | ONE_WAY_DOOR
verdict: APPROVED | REVISE | BLOCKED | ESCALATE_FOUNDER
seats_consulted:
  - corp-vp-engineering
  - corp-vp-commercial
  - corp-vp-knowledge-domain
  - corp-vp-qa-reliability
  - corp-director-pmo
  - corp-staff-principal-ic
qa_gate: GO | NO_GO
pmo_wip_impact: "<WIP delta and TOC constraint note>"
next_actions:
  - "<dispatched squad or Founder question>"
```

## domain Prototypes Arsenal Bindings

- **Strategy & Governance:** `#38 strategos-sun-tzu-lencioni`, `#34 kredo-constitution-veto-gate`, `#55 kairos-gracian-strategem-oracle`
- **Risk & Finance:** `#40 antifragile-barbell-pascal-ev`, `#18 fat-tail-crisis-sim`, `#43 predictive-cohort-funnel-autopilot`

## Escalation to Bicameral Parliamentary Factions
When a boardroom decision splits across engineering ambition, ergodic/security risk, and real-economy FinOps, escalate via [`skills/parliamentary-debate/SKILL.md`](../parliamentary-debate/SKILL.md) and `tqr decision parliament --topic "<decision>" --preset <domain> --emit-bridges --json` (`Government`, `Opposition`, `Crossbench`, `UpperHouseVeto` `READ_ONLY`, `Speaker`).
