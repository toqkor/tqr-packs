---
type: Rule
title: Outcome-First Agent Job Catalog and SIPOC Playbooks Rule
description: Enforce outcome-first job specifications, 4-tier automation triage, anti-Conway generalist collapse, and complete SIPOC playbooks before multi-agent dispatch.
trigger: model_decision
globs: "**/src/**/*.py, **/skills/**/*.md, **/rules/**/*.md, **/agents/corp-*.md"
status: draft
tags: [rule, battery, enterprise, jobs, sipoc, playbooks]
generated: { by: "agent:ent-hub-jobs", at: "2026-12-27T21:30:00Z" }
verified: []
stale_after: "2027-06-27"
---

# Rule: Outcome-First Agent Job Catalog and SIPOC Playbooks (`battery-enterprise-hub`)

Enforce outcome-first job decomposition and SIPOC playbook completeness before spawning multi-agent role chains.

1. **Define Jobs Around Outcomes, Not Virtual Org Charts:** Every cataloged `JobSpec` MUST state a concrete measurable `outcome` and avoid duplicating normalized outcomes across multiple job IDs.
2. **Enforce 4-Tier Automation Triage and Horizon Discipline:** Classify work into `type_i_trivial`, `type_ii_supervised`, `type_iii_complex`, or `type_iv_human_only`, and defer rare `deferred_long_tail` work instead of over-automating low-ROI edge cases.
3. **Reject Unjustified Conway Role-Silo Chains:** For `type_i_trivial` and `type_ii_supervised` jobs (and `type_iii_complex` without boundary justifications), collapse multi-role chains to `single_generalist_with_playbook` unless justified by `permission_or_data_boundary`, `holdout_verification`, or `parallel_disjoint_throughput`.
4. **Keep Type IV Human-Owned:** Always resolve `type_iv_human_only` work to `human_owned` and escalate `ONE_WAY_DOOR` decisions for explicit human operator approval.
5. **Require Complete SIPOC Playbooks and Acyclic DAGs:** Every non-Type-IV job MUST bind a valid `PlaybookSpec` with complete `sipoc` (`suppliers`, `inputs`, `process_steps`, `outputs`, `customers`), `validation_tests`, and an acyclic `depends_on` graph verified via `audit_job_catalog()`.
6. **Respect Host Ceiling and ASCII Hygiene:** Keep all rule and skill files at or below `8000` characters in 7-bit ASCII English with zero loopback literals.
