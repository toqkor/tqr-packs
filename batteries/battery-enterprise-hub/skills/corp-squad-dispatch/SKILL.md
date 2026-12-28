---
type: Skill
name: corp-squad-dispatch
title: "Corp Squad Dispatch"
description: "Dispatch cross-functional execution squads across 10 horizontal guilds governed by Kanban/TOC/12-Week PMO flow, span <= 7, Dual-Ladder IC pairing (0..4 mentees), and READ_ONLY QA gates."
status: draft
tags: [tqr, skill, battery-enterprise-hub]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# `/corp-squad-dispatch` - Horizontal Matrix Squad Dispatch (v2.4.0)

## Purpose
Translate approved boardroom specs and outcome-first `JobSpec` playbooks into **Bernstein-disjoint execution waves** (`W_i intersect W_j = empty`) across the **105-role matrix** and **10 horizontal guilds**, governed by horizontal PMO flow (`MAX_SPAN_OF_CONTROL <= 7`), anti-Conway generalist collapse, and independent `READ_ONLY` QA/Logic/Factgate verification.

## Core Operating Principles
1. **Horizontal PMO Matrix (`corp-director-pmo` & `corp-project-manager`):**
   - **Kanban WIP Limits:** Never launch new parallel writers if active review/verification queues exceed WIP capacity ("stop starting, start finishing").
   - **Span of Control (`<= 7`):** Every manager/lead node (`VP_DIRECTOR`, `SQUAD_LEAD`) oversees at most 7 direct reports; route larger initiatives through intermediate leads (`corp-tech-lead-engineer`, `corp-devex-platform-lead`, `domain-head-scientific-dept`, `domain-head-stem-dept`, `domain-head-editorial-dept`).
   - **TOC Drum-Buffer-Rope:** Identify the tightest bottleneck (e.g., `corp-vp-qa-reliability`, `domain-logician`, `domain-factchecker`, or Principal IC review) and pace upstream dispatch to protect that buffer.
   - **12-Week Year Cadence:** Tie every wave to measurable weekly lead indicators and a bounded weekly checkpoint.
2. **10 Horizontal Guilds:**
   - Core 6 guilds (Architecture, Reliability/QA, Knowledge/domain, Commercial/GTM, Delivery/PMO, Security/Compliance) plus:
     - `domain_editorial_board_guild`: domain editorial governance, branch moderation, and release sign-off.
     - `formal_logic_factgate_guild`: `domain-logician`, `domain-factchecker`, `domain-verifier`, `domain-scientific-reviewer`, `corp-ai-governance-officer`.
     - `creative_invention_domain_guild`: `corp-cco-creative-director`, `corp-domain-manager`, `corp-domain-designer`, `corp-chief-inventor`.
     - `people_wellbeing_facilitation_guild`: `corp-org-psychologist`, `corp-agile-facilitator`, `corp-trade-union-rep`, `corp-chro-talent`.
3. **Rainwater / Google Dual-Ladder IC (`corp-staff-principal-ic` & `corp-ai-ml-llm-engineer`):**
   - Assign Principal ICs directly to the highest-complexity critical-path slice rather than administrative coordination.
   - Pair **`0..4` optional mentees** (e.g., `corp-python-developer`, `corp-rust-developer`, `corp-backend-engineer`, `corp-frontend-engineer`) when architectural transfer raises squad velocity.
4. **Strict `READ_ONLY` QA & Governance Separation:**
   - Writers never self-certify final release readiness.
   - `corp-vp-qa-reliability`, `corp-tech-qa-engineer`, `corp-ai-governance-officer`, `domain-quality-manager`, `domain-logician`, `domain-factchecker`, `domain-verifier` (`write_access: false`) execute read-only verification.

5. **Outcome-First Job Triage and Anti-Conway Collapse:**
   - Before spawning multi-agent chains, resolve `resolve_job_execution_mode()` via `ent_governance` (`action="resolve_job_mode"`).
   - Run `type_i_trivial` and `type_ii_supervised` jobs as `single_generalist_with_playbook` unless justified by `permission_or_data_boundary`, `holdout_verification`, or `parallel_disjoint_throughput`.

## 4-Wave Dispatch Sequence

### Wave 0 - Flow & Readiness Check
- Have `corp-director-pmo` verify Kanban WIP headroom (`tqr enterprise compose`) and `roster_plan_waves` / `roster_check_readiness` via `call_mcp_tool`.
- Confirm `audit_job_catalog` reports zero Conway role-silo findings and `dag_valid: true`.
- Lock explicit file-ownership partitions so `W_i intersect W_j = empty` across all concurrent agents.

### Wave 1 - Flash Recon & Spec Lock (`depth <= 2`)
- Spawn read-only `flash` scouts via `invoke_subagent` for any area spanning `>3` files; require `<= 2000`-char YAML fact sheets.
- Confirm interface contracts and SIPOC playbooks with `corp-vp-engineering`, `corp-tech-lead-engineer`, and `corp-staff-principal-ic`.

### Wave 2 - Disjoint Parallel Execution
- Dispatch parallel specialists (`invoke_subagent` / `manage_subagents`) within isolated write sets (`isolation: worktree` for heavy code changes).
- Use `send_message` for peer-to-peer unblocking; invoke `corp-agile-facilitator` if cross-guild friction arises.

### Wave 3 - `READ_ONLY` QA & Release Attestation
- Trigger `corp-vp-qa-reliability` / `corp-tech-qa-engineer` (`write_access: false`) to run independent tests, lint, and Gate-0 checks (`tqr_gate0_inspect`).
- On `NO_GO`, route defects back to the owning file partition; on `GO`, record completion in the 12-Week scorecard and notify the caller/Founder via `send_message`.

## Dispatch Manifest Contract (YAML)
```yaml
wave_id: "<wave-slug>"
pmo_lead: corp-director-pmo
guilds_engaged: [formal_logic_factgate_guild]
wip_slot_status: WITHIN_CAP | THROTTLED
toc_constraint: "<bottleneck stage>"
principal_ic_mentees: 0 # 0..4 optional
partitions:
  - owner: "<agent-id>"
    write_set: ["<owned-path>"]
qa_verifier: corp-vp-qa-reliability # READ_ONLY
status: DISPATCHED | VERIFIED | BLOCKED
```

## domain Prototypes Arsenal Bindings

- **Handoff & Consensus:** `#24 agent-handoff-cascade`, `#26 lats-bft-consensus-engine`, `#25 agent-ready-completion-gate`
- **WIP & Flow:** `#1 toc-flow-profiler`, `#49 miller-guillotine-paradox-focus`, `#51 kintsugi-chaos-neznaiko-resilience`
