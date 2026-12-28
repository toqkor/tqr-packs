---
type: Rule
title: "Handoff Tax and Role-Boundary Auditing Rule"
description: "Default Type I/II playbooks to one generalist plus an independent READ_ONLY verifier; reject Conway virtual-employee handoffs lacking parallel disjoint slices, permission boundaries, or author!=verifier separation."
trigger: model_decision
globs: "**/agents/*.md, **/workflows/*.yaml, **/factory.yaml, **/SKILL.md"
status: draft
tags: [rule, battery, multi-agent, handoff-tax, role-boundaries, conway]
generated: { by: "agent:multi-agent-handoffs", at: "2026-12-27T21:20:00Z" }
verified: []
stale_after: "2027-06-27"
---

# Rule: Handoff Tax and Role-Boundary Auditing (`battery-multi-agent`)

Avoid forced virtual-employee role silos that compound context loss and latency across sequential waves.

1. **Default Type I/II Work to Generalist + Verifier:** Run bounded sequential tasks (`Discovery -> Plan -> Implement`) in one generalist agent with a structured playbook, paired with one cold `READ_ONLY` verifier (`author != verifier`).
2. **Require Explicit Structural Justification for Extra Hops:** Split work across distinct agents only for `parallel_disjoint_slice` (Bernstein-disjoint concurrent writes), `permission_boundary` (distinct `permission_scope` or data/black-box isolation), or `independent_verification` (`author != verifier`).
3. **Block `CONWAY_VIRTUAL_EMPLOYEE_HANDOFF` Chains:** Reject sequential non-parallel writers sharing the same `permission_scope` (such as `planner -> coder -> tester` silos) unless bounded by a real permission boundary or parallel fan-in.
4. **Audit Handoff Tax Before Dispatch:** Run `audit_handoff_topology()` (via `battery_multi_agent_check(handoff_steps=...)`, `team_fleet(action="audit_topology")`, `POST /topology/audit`, or `team-fleet audit-topology`) to verify `(1.0 - context_loss_per_hop) ** sequential_handoffs` and `latency_overhead_ms`.
5. **Respect the 8000-Character Asset Ceiling:** Keep rules, skills, and coordination briefs compact (`<= 8000` characters, 7-bit ASCII).
