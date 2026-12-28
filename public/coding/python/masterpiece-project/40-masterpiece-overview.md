---
type: Reference
title: 'CondaGraph: The Masterpiece Project — Overview'
description: You're going to build this while learning the topics — not learn the topics then build something. That ordering matters. The 23 reference docs in ~/leadership/docs/reference/ are the t.
tags:
- tqr
- coding
- python
- masterpiece-project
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

# CondaGraph: The Masterpiece Project — Overview

> **What this is:** A 12-month build of a real cloud-native conda dependency graph service. Seven docs (this one + six phase walkthroughs) tell the story of building it from empty repo to published OSS library. The story is the curriculum.

---

## Why this exists, honestly

You're going to build this *while* learning the topics — not learn the topics *then* build something. That ordering matters. The 23 reference docs in `~/leadership/docs/reference/` are the textbook; this seven-doc series is the lab notebook. When you're three weeks into Phase 2 and SQLAlchemy is refusing to commit, you open `28-database-patterns.md` to find the rule, then come back here to find the place in the narrative where the rule got applied.

Reading reference docs cover-to-cover and remembering nothing is the most common failure of self-directed learning. The fix is to read them *when the problem appears*. CondaGraph generates those problems on a predictable cadence so the reading lands.

---

## What you're actually going to have at month 12

Not a checklist — a thing. A working production service at `condagraph.example.com` (or your domain), backed by:

- A graph engine written in Python with a hot path in Rust
- A FastAPI service exposing REST + an MCP server endpoint
- An AWS event pipeline (SNS → SQS → Lambda → DynamoDB) ingesting live conda-forge feedstock changes
- An AI-assisted CVE triage workflow with versioned prompts and CI evals
- A documentation site
- ~30 ADRs telling the story of every non-trivial choice you made
- 12 blog posts walking external readers through the highlights
- One OSS library extracted to PyPI with full release pipeline
- One conference talk submission

The artifacts collectively are evidence. The version of you that produced them is the actual deliverable.

---

## The architecture you'll end up with

```
                          ┌──────────────────────────┐
                          │  conda-forge feedstocks  │
                          │  (3000+ Git repos)       │
                          └────────────┬─────────────┘
                                       │ (Phase 3 ingest)
                                       ▼
                        ┌──────────────────────────────┐
                        │  SNS topic: feedstock-changed│
                        └──────────┬───────────────────┘
                                   │ (fan-out)
                ┌──────────────────┼──────────────────┐
                ▼                  ▼                  ▼
        ┌─────────────┐    ┌──────────────┐   ┌─────────────┐
        │ SQS graph-q │    │ SQS cve-q    │   │ SQS audit-q │
        └──────┬──────┘    └──────┬───────┘   └──────┬──────┘
               │                  │                  │
               ▼                  ▼                  ▼
        ┌─────────────┐    ┌──────────────┐   ┌─────────────┐
        │ Lambda      │    │ Lambda       │   │ Lambda      │
        │ graph-      │    │ cve-triage   │   │ audit-      │
        │ updater     │    │ (Phase 4)    │   │ logger      │
        └──────┬──────┘    └──────┬───────┘   └─────────────┘
               │                  │
               ▼                  │
        ┌─────────────────┐       │
        │   DynamoDB      │◄──────┘
        │   single-table  │
        │   (graph state) │
        └────────┬────────┘
                 │
                 ▼
        ┌─────────────────┐         ┌──────────────────┐
        │ FastAPI service │────────▶│ Rust hot path    │
        │ (Phase 2)       │         │ (PyO3, Phase 5)  │
        │  - REST routes  │         │  transitive      │
        │  - MCP server   │         │  closure         │
        │  - Pydantic v2  │         └──────────────────┘
        └────────┬────────┘
                 │
        ┌────────┴─────────┐
        ▼                  ▼
   [REST clients]    [MCP clients:
                      Claude Desktop,
                      Cursor, agents]
```

You won't build this all at once. Each phase builds one layer and leaves a working artifact behind. You could stop after Phase 2 and have a useful tool. You could stop after Phase 3 and have a production service. Each phase ships something.

---

## How to use this seven-doc set

| Doc | Read when | What's in it |
|---|---|---|
| **40-masterpiece-overview.md** *(this file)* | Now, then re-read first Monday of each month | Narrative arc + how to navigate |
| **41-phase-1-walkthrough.md** | Start of month 1 | Building the local graph engine, week by week |
| **42-phase-2-walkthrough.md** | Start of month 3 | Adding the API and persistence layer |
| **43-phase-3-walkthrough.md** | Start of month 5 | Deploying to AWS; chaos day |
| **44-phase-4-walkthrough.md** | Start of month 8 | The AI integration and eval harness |
| **45-phase-5-walkthrough.md** | Start of month 10 | Rust hot path + free-threading experiment |
| **46-phase-6-walkthrough.md** | Start of month 12 | Polish, publication, OSS extract |

Each phase doc opens with the situation at the start of that phase ("It's month 3. The Phase 1 CLI works. Now what?"), walks you through the build with real working code shown in full at teaching moments, surfaces the surprises that will come up, and closes with what shipped and what you learned.

You don't read all seven at once. You read each at its phase boundary. The overview ties them together.

---

## The narrative voice

These walkthroughs are written *as if I were doing this work and showing you my workbench*. When I say "I added a Pydantic model that..." — that's the voice. You'll read your way through the build, see the actual code, hit the surprises with me, and decide whether to do the same in your repo. Where I show code, the code is real — runnable, type-checked, working. Where I show a decision, I show the alternatives that were rejected.

This is the **worked example** methodology applied at project scale. Per [13-gof-patterns-in-python.md](../architecture-and-patterns/13-gof-patterns-in-python.md): patterns become vivid when you find them *inside code you wrote*. We invert that here — patterns become vivid when you watch them being put into code as you read.

---

## The honest preamble (read once a quarter)

A project doesn't make anyone outstanding. Five behaviors do, and this project is designed to *force* them into the open:

1. **Ship the smallest version of each phase before perfecting it.** Phase 1 has a "minimum shippable" core (~30% of what you might want to build). Build that first. Polish if time remains.
2. **Write decisions while making them, not after.** ADRs are the load-bearing artifact. ~30 of them by year's end.
3. **Make thinking visible to others.** 12 blog posts. One channel, sustained.
4. **Optimize the boring 80%.** Tests, observability, security, docs. The parts AI can do but most engineers skip.
5. **Tell the truth in retrospectives.** End of each phase: two paragraphs about variance between commitment and delivery.

If you do those five, CondaGraph is the project you'll point to in three Staff/Principal conversations over the next five years. If you don't, it's another half-finished repo.

The masterpiece isn't the system. It's the version of you that builds the system.

---

## The "if I fall behind" rule

The phases are designed so you can drop later ones without losing the narrative arc. Order of importance if time gets tight:

1. **Phase 0–3** — non-negotiable. Without a deployed-and-operated production service, the rest is undergrad.
2. **Phase 4** — high value. AI engineering is rare-and-hireable in 2026. Cut features within Phase 4 before cutting Phase 4 itself.
3. **Phase 5** — deletable. Rust is sexy but not load-bearing for promotion.
4. **Phase 6** — partly deletable. The blog series and one OSS extract should survive even if the conference talk doesn't.

So: if month 8 arrives and Phase 3 is incomplete, you do **not** start Phase 4. You finish Phase 3. A complete Phase 3 with no Phase 4 is much stronger evidence than half a Phase 4 on top of half a Phase 3.

---

## The cadence (the load-bearing habit)

| Day | Block | Activity |
|---|---|---|
| Mon eve | 60 min | One reference-doc reading (DDIA chapter / Larson post / AI eng article) |
| Tue eve | 90 min | CondaGraph code: current phase's primary deliverable |
| Wed eve | 60 min | One supporting artifact: ADR, blog draft paragraph, test, or refactor |
| Thu eve | 90 min | CondaGraph code: tests, docs, observability for what you built Tuesday |
| Sat AM | 30 min | **Weekly reflection paragraph** → `docs/reflections/YYYY-MM.md` |

**Total: ~5.5 hours/week, sustainable for 50 weeks.** If you miss a week, do **not** double up. Resume.

The Saturday reflection is the single non-negotiable. If you do nothing else in a week, you do that.

---

## What's in the repo at each phase boundary

A useful mental anchor — what `condagraph/` looks like at the end of each phase:

```
End of Phase 0 (month 0):
condagraph/
├── README.md
├── pyproject.toml
├── .github/workflows/ci.yml
├── .pre-commit-config.yaml
├── docs/specs/condagraph-mvp.md
├── docs/adr/0001-record-architecture-decisions.md
├── src/condagraph/__init__.py
└── tests/test_smoke.py

End of Phase 1 (month 2):
+ src/condagraph/{models.py, graph.py, kahn.py, cli.py, ingest.py}
+ src/condagraph/safe_types.py
+ tests/test_graph_properties.py
+ docs/adr/{0002..0005}

End of Phase 2 (month 4):
+ src/condagraph/api/{main.py, deps.py, routes.py, db.py}
+ src/condagraph/db/{models.py, session.py}
+ migrations/  (Alembic)
+ tests/test_api_contract.py
+ docker-compose.yml
+ docs/adr/{0006..0010}

End of Phase 3 (month 7):
+ infra/  (CDK Python)
+ src/condagraph/lambdas/{graph_updater.py, audit_logger.py}
+ docs/runbook.md
+ docs/chaos-day-1.md
+ docs/adr/{0011..0020}

End of Phase 4 (month 9):
+ src/condagraph/ai/{cve_triage.py, mcp_server.py, router.py}
+ src/condagraph/ai/prompts/cve_triage_v{1,2,3}.md
+ evals/{golden/, promptfoo.yaml, inspect_task.py}
+ docs/adr/{0021..0024}

End of Phase 5 (month 11):
+ rust/  (Cargo workspace)
+ rust/graph_solver/src/lib.rs
+ benches/test_perf.py
+ docs/adr/{0025..0027}

End of Phase 6 (month 12):
+ site/  (MkDocs)
+ separately: pydantic-safe-types/  (extracted OSS repo)
+ docs/retrospectives/year-1.md
+ docs/adr/{0028..0030}
```

You'll be able to walk anyone through this layout at any month and say "this exists because of this decision, here's the ADR." That's the conversation that produces a Staff promotion.

---

## Closing sections

**Lesson →** The masterpiece project is not "a project I worked on for a year." It's "a project where every commit is one of: shipping a working layer, recording a decision, or making the reasoning visible to others." Treat any work that isn't one of those three as procrastination in disguise.

**For future →** Read the relevant phase doc on the *Monday before* that phase starts. The doc is a navigational aid; reading it the day-of is too late.

**Automate it →** Build `phase_tracker.py` in Phase 0 (see `41-phase-1-walkthrough.md`). It opens the current phase doc, your reflection file, and your reading list every Sunday at 18:00. This is the smallest "personal CI" possible for solo learning, and removes the friction that kills self-directed projects.

**Watch out for →**
1. Reading the seven docs all at once. You'll feel productive and learn nothing. Read each at its phase boundary.
2. Skipping the Saturday reflection. It's the only habit that compounds across the whole year.
3. Treating ADRs as paperwork. The value is the *thinking* they force, not the artifact they produce.
4. Confusing the architecture diagram with the project. The diagram is a target; the artifacts are evidence.

**Post-mortem →** End of each phase: 2-paragraph retro to `docs/retrospectives/phase-N.md`. End of year: full retrospective at `docs/retrospectives/year-1.md`. After year 1, those six retros are the most honest data anyone has about your real engineering velocity. Show them in the promotion conversation. Calibrated self-assessment is itself a Staff-level signal.

**Utility improvement →** `conda-helpers/learning/{phase_tracker.py, reflection_lint.py, adr_new.py, blog_skeleton.py, retro_template.py}` — five small CLIs, each <50 lines, collectively the meta-infrastructure for the year. Build them in Phase 0.

**Docs →** This overview lives at `~/leadership/docs/specs/2026-condagraph-overview.md` and is linked from every phase walkthrough and every reference doc.
