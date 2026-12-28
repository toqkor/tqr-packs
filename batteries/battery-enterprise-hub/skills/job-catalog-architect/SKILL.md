---
type: Skill
name: job-catalog-architect
title: "Outcome-First Job Catalog and SIPOC Playbook Architect"
description: "Design outcome-first agent job catalogs, apply 4-tier automation triage, eliminate Conway role-silo chains, and author complete SIPOC playbooks."
status: draft
tags: [tqr, skill, battery-enterprise-hub, job-catalog, sipoc, playbooks]
generated: { by: "agent:ent-hub-jobs", at: "2026-12-27T21:30:00Z" }
verified: []
stale_after: "2027-06-27"
license: MIT
---

# `job-catalog-architect` - Outcome-First Job Catalog & SIPOC Playbooks

Design agent work around verifiable outcomes and bounded SIPOC playbooks rather than mimicking human virtual-employee role chains.

## When to Use

* Auditing an existing squad or workflow for unnecessary multi-role handoffs (Conway's Law role silos).
* Classifying candidate work across the 4 automation tiers (`type_i_trivial`, `type_ii_supervised`, `type_iii_complex`, `type_iv_human_only`) and 3 horizons (`established`, `deferred_long_tail`, `system_evolution`).
* Authoring and validating `PlaybookSpec` contracts with `SipocContract` before persisting jobs in `GovernanceStore`.

## Core Triage Rules

1. **Sweet Spot Focus:** Prioritize `type_i_trivial` and `type_ii_supervised` jobs on the `established` horizon to maximize `automation_sweet_spot_ratio`.
2. **Defer Long-Tail Noise:** Mark infrequent, high-variance edge workflows as `deferred_long_tail` instead of building fragile automation.
3. **Generalist Collapse by Default:** Resolve Type I/II jobs without `permission_or_data_boundary`, `holdout_verification`, or `parallel_disjoint_throughput` justifications to `single_generalist_with_playbook`.
4. **Human-Only Guard:** Keep `type_iv_human_only` work as `human_owned` and gate `ONE_WAY_DOOR` approvals on explicit human sign-off.

## Ordered Procedure

1. Register or update jobs via `ent_governance` (`action="upsert_job"`) or `POST /api/v1/packs/battery-enterprise-hub/jobs`.
2. Attach a complete SIPOC playbook via `ent_governance` (`action="upsert_playbook"`) or `POST /api/v1/packs/battery-enterprise-hub/playbooks`, specifying `suppliers`, `inputs`, `process_steps`, `outputs`, `customers`, `permission_boundary_role`, `validation_tests`, and `accountable_owner`.
3. Resolve execution mode via `ent_governance` (`action="resolve_job_mode"`) to verify whether a single generalist or bounded multi-agent split is justified.
4. Run `ent_governance` (`action="audit_job_catalog"`) or `GET /api/v1/packs/battery-enterprise-hub/jobs/audit` and confirm `passed: true`, zero `conway_role_silo_findings`, zero `missing_playbook_findings`, zero `duplicate_outcomes`, and `dag_valid: true`.
