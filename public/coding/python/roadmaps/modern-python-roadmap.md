---
type: Reference
title: '2026 Senior → Principal/Staff Python Engineer: Master Index'
description: Why → This index is the single entry point for the 12-month plan. Every other doc is either a phase plan (when to do what) or a deep-dive (how to do it). Read this first, then dive.
tags:
- tqr
- coding
- python
- roadmaps
status: stable
generated:
  by: process:tqr-import-pipeline
  at: '2026-11-14T21:20:00Z'
verified:
- by: human:maintainer
  at: '2026-11-14T21:20:00Z'
stale_after: '2027-05-14'
ccm_layer: L3
tqr_version: 2026.11.13
---

# 2026 Senior → Principal/Staff Python Engineer: Master Index

> **Owner:** maintainer | **Started:** May 2026 | **Horizon:** 12 months | **Spine:** Cloud-native Conda Package Dependency Graph Service (pet project)

**Why →** This index is the single entry point for the 12-month plan. Every other doc is either a phase plan (when to do what) or a deep-dive (how to do it). Read this first, then dive into the current phase.

---

## The plan in one paragraph

You are a strong Senior with deep specialty in conda packaging and cross-platform builds. The Senior → Staff/Principal jump is not "more Python"; it is **three new dimensions layered on top of existing depth**: distributed-systems competence, AI-augmented engineering practice, and visible architectural judgment. The pet project is the vehicle that touches all three. The plan runs 12 months in four 3-month phases at ~6 focused hours/week, with two continuous threads (weekly cadence + quarterly Iceberg review). BSSN-aligned: simplest plan that meets the goal.

---

## Document map

### Phase plans (when / what)

| # | File | Period | Focus |
|---|---|---|---|
| 01 | [01-phase-1-foundations.md](01-phase-1-foundations.md) | Months 1–3 | GoF in real code, production Python, system-design vocabulary |
| 02 | [02-phase-2-distributed-cloud.md](02-phase-2-distributed-cloud.md) | Months 4–6 | AWS hands-on, distributed primitives, IaC with CDK |
| 03 | [03-phase-3-ai-engineering.md](03-phase-3-ai-engineering.md) | Months 7–9 | LLM tools, agent orchestration, evaluation infrastructure |
| 04 | [04-phase-4-staff-skills.md](04-phase-4-staff-skills.md) | Months 10–12 | ADRs, influence without authority, visible expertise |

### Topical deep-dives (how)

| # | File | Use when |
|---|---|---|
| 10 | [10-ddia-reading-notes.md](../systems-and-data/10-ddia-reading-notes.md) | Reading DDIA 2nd ed (2026); mapping each chapter to the pet project |
| 11 | [11-aws-primitives-playbook.md](../systems-and-data/11-aws-primitives-playbook.md) | Building anything on Lambda / DynamoDB / SQS / SNS / CDK |
| 12 | [12-ai-engineering-playbook.md](../ai-engineering/12-ai-engineering-playbook.md) | Building any LLM-powered tool; choosing models, evals, observability |
| 13 | [13-gof-patterns-in-python.md](../architecture-and-patterns/13-gof-patterns-in-python.md) | Refactoring existing code; explaining a pattern; design review |
| 14 | [14-adr-templates.md](../architecture-and-patterns/14-adr-templates.md) | Recording any non-trivial decision; need a template |
| 15 | [15-staff-engineer-resources.md](../staff-and-leadership/15-staff-engineer-resources.md) | leadership inflection points; need framing for an org conversation |
| 16 | [16-python-3.14-3.15-features.md](../tooling-and-versions/16-python-3.14-3.15-features.md) | Picking runtime; using new features (t-strings, free-threading, etc.) |

### Extended deep-dives (added later)

| # | File | Use when |
|---|---|---|
| 21 | [21-supply-chain-security.md](../security-engineering/21-supply-chain-security.md) | Publishing packages; SLSA, PEP 740 attestations, SBOMs |
| 22 | [22-modern-python-tooling.md](../tooling-and-versions/22-modern-python-tooling.md) | Tool consolidation: uv, Ruff, ty/mypy, pytest |
| 23 | [23-fastapi-pydantic-production.md](../async-and-web/23-fastapi-pydantic-production.md) | FastAPI + Pydantic V2 production patterns |
| 24 | [24-rust-python-interop.md](../rust-interop/24-rust-python-interop.md) | Writing Rust extensions with PyO3 + maturin |
| 25 | [25-testing-pyramid.md](../testing-and-verification/25-testing-pyramid.md) | Beyond unit tests: property, contract, mutation |
| 26 | [26-performance-optimization.md](../performance/26-performance-optimization.md) | Profile-first; NumPy/Polars/Cython/Numba decision tree |
| 27 | [27-security-playbook.md](../security-engineering/27-security-playbook.md) | OWASP ASVS 5.0 + Top 10:2025 applied |
| 28 | [28-database-patterns.md](../systems-and-data/28-database-patterns.md) | SQLAlchemy 2.0 async, asyncpg, pgvector, pooling |
| 29 | [29-cicd-python.md](../tooling-and-versions/29-cicd-python.md) | GitHub Actions release pipeline, cibuildwheel |
| 30 | [30-local-first-crdts.md](../systems-and-data/30-local-first-crdts.md) | When CRDTs apply; Pycrdt, Automerge |
| 31 | [31-formal-verification-ai.md](../ai-engineering/31-formal-verification-ai.md) | Hypothesis → CrossHair → AI-assisted proofs |

---

## Verification Checklist (where you are 12 months from now)

1. Take a vague enterprise problem → spec → one-diagram system → solo MVP in production within 4 weeks.
2. Review any Python codebase and identify the **three** highest-leverage architectural changes.
3. Design and operate a distributed service on AWS without reading the docs twice.
4. Build, evaluate, and harden an LLM-powered tool; treat its output as untrusted input.
5. One externally visible artifact: talk, OSS utility with users, or sustained blog (12+ posts).
6. **Non-functional:** every invested skill remains valuable if the model landscape changes radically twice in two years.

---

## In scope / out of scope

**In scope:** deep Python mastery, distributed-systems competence, cloud-native delivery, AI-augmented engineering, architectural decision-making, visible community presence.

**Out of scope:** front-end frameworks, mobile, data-science modeling theory, management-track skills. Chasing these dilutes specialty.

---

## Weekly cadence (the load-bearing habit)

Total: **~6 focused hours/week**. If you miss a week, do **not** double up; resume the cadence.

| Day | Block | Activity |
|---|---|---|
| Mon eve | 60 min | One DDIA chapter (Phase 1–2); one prompt-eng / agents doc (Phase 3); one staff-IC essay (Phase 4) |
| Tue eve | 90 min | Pet project (current phase) |
| Wed eve | 60 min | One refactor pass on real code (Phase 1); one CDK/AWS primitive (Phase 2); one eval (Phase 3); one ADR (Phase 4) |
| Thu eve | 90 min | Pet project (current phase) |
| Sat AM | 30 min | **Weekly reflection paragraph** to `docs/reflections/YYYY-MM.md` (non-negotiable) |

70/20/10: 70% hands-on, 20% peer learning, 10% formal study.

---

## Quarterly Iceberg review (continuous thread)

At months 3, 6, 9, 12 — write a one-page audit:

1. Which tasks moved from "I do this manually" → "I delegate to AI tooling with verification"?
2. Which skill adjacencies opened up?
3. Which judgment skills did I strengthen?
4. What did I commit to vs deliver? (planning calibration data)

Store at `docs/retrospectives/phase-N.md`.

---

## Strategy comparison (why anchored-breadth)

| Strategy | Strength | Weakness | AI-shift risk |
|---|---|---|---|
| Pure depth (best conda eng) | Identity clear; near-term recognition | Niche concentrates exposure | **High** — single specialty is AI-targetable |
| Pure breadth (full-stack + AI) | Maximum optionality | Shallow everywhere; no defensible specialty | Medium |
| **Anchored breadth (this plan)** | Specialty stays defensible; adjacencies multiply value | Slower in specialty; demands sustained commitment | **Low** — depth + adjacencies is most AI-resistant |

Your existing source-to-binary expertise is exactly what AI cannot replicate from pattern matching. The adjacencies (distributed systems, cloud, AI eng) all touch your specialty. You are not learning unrelated things; you are learning the layers above and below the layer you already command.

---

## Storage layout

```
~/leadership/
├── docs/
│   ├── specs/2026-leadership-development-plan.md         # this plan as spec
│   ├── plans/phase-1-foundations.md                  # phase plan docs
│   ├── plans/phase-2-distributed-cloud.md
│   ├── plans/phase-3-ai-engineering.md
│   ├── plans/phase-4-staff-skills.md
│   ├── reference/                                    # docs 10-16 here
│   ├── reflections/YYYY-MM.md                        # weekly paragraphs
│   ├── retrospectives/phase-N.md                     # quarterly Iceberg reviews
│   └── adr/                                          # ADRs for personal-repo decisions
└── pet-project/                                      # Conda Dep Graph Service
    └── docs/adr/                                     # pet project ADRs
```

---

## Closing sections

**Lesson →** A learning plan is BSSN for your growth: the simplest plan that meets the real need, no speculative skills, sustainable. The plan's value is the **cadence**, not the doc.

**For future →** Start the cadence this week. Run for one month before deciding whether the plan as a whole works. Adjust at the first quarterly Iceberg review.

**Automate it →** `conda-helpers/learning/weekly_review.py` (Typer CLI) opens tracker + reading list + reflection file every Sunday via `cron`/`launchd`. Detailed in Phase 1 doc.

**Watch out for →**
1. Over-collecting resources (12 books, 0 finished). One book per phase.
2. "I'll catch up next week" debt cycle. Resume, do not double up.
3. Treating breadth skills (writing, influence, community) as optional. They are the gate to Staff/Principal.

**Post-mortem →** End of each phase: 2-paragraph retro to `docs/retrospectives/phase-N.md`. After 4 phases you have empirical data on your own velocity that beats any framework prediction.

**Spec artifact →** This file lives at `docs/specs/2026-leadership-development-plan.md` in `~/leadership/`. Linked to from your Jira/Notion if applicable.

**Utility improvement →** See `conda-helpers/learning/weekly_review.py` spec in Phase 1.

**Docs →** This master index lives at `~/leadership/docs/00-master-index.md`.
