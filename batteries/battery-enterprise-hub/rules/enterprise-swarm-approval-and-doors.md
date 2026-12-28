---
type: Rule
title: "Enterprise Swarm Approval, Door-Type Routing, and Span-of-Control Rule"
description: "Route TWO_WAY_DOOR stalemates through dialectical enterprise councils, gate ONE_WAY_DOOR actions on human approval, and enforce span <= 7."
trigger: model_decision
globs: "**/agents/corp-*.md, **/governance/**/*.md, **/server/**/*.py"
status: draft
tags: [rule, battery, enterprise, doors, governance]
generated: { by: "agent:w12-agents-skills-mcp", at: "2026-12-25T13:00:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: Enterprise Swarm Approval, Door-Type Routing, and Span-of-Control Rule (`battery-enterprise-hub`)

Route TWO_WAY_DOOR stalemates through dialectical enterprise councils, gate ONE_WAY_DOOR actions on human approval, and enforce span <= 7.

1. **Classify Door Reversibility Explicitly:** Resolve reversible `TWO_WAY_DOOR` choices via council consensus; halt irreversible `ONE_WAY_DOOR` decisions for human approval.
2. **Enforce Organizational Span of Control <= 7:** Decompose oversized squads into bounded sub-teams with clear escalation paths.
3. **Honor READ_ONLY Veto Roles:** Treat CISO, CLO, VP Quality, VP Security, and QA Director vetoes as hard stops until defects close with evidence.
4. **Use Prefix-Matchable Verification Commands:** Keep operational scripts deterministic, side-effect-transparent, and free of hidden shell wrappers.
5. **Collapse Unjustified Multi-Role Chains:** Before dispatching multi-agent squads, verify `resolve_job_execution_mode()` permits the split under an explicit boundary justification (`permission_or_data_boundary`, `holdout_verification`, or `parallel_disjoint_throughput`); otherwise run `single_generalist_with_playbook`.
