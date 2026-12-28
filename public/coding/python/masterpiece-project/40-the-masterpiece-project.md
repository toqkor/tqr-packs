---
type: Reference
title: 'The Masterpiece Project: CondaGraph'
description: This project is the evidence layer for your Senior → Staff/Principal promotion. Reading the 23 reference docs makes you well-read. Building this proves you can apply what you read.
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

# The Masterpiece Project: CondaGraph

> **Codename:** CondaGraph | **Duration:** 12 months, ~6 hrs/week (~300 hrs total) | **Outcome:** Production-deployed system + 12 blog posts + 1 talk + 1 extracted OSS library + ~30 ADRs

---

## 0. The honest preamble

This project is the **evidence layer** for your Senior → Staff/Principal promotion. Reading the 23 reference docs makes you well-read. Building this proves you can *apply* what you read. The docs are the textbook; this is the lab.

The single most important rule: **ship the smallest working version of each phase before moving on.** A finished Phase 3 beats an in-progress Phase 5. The variance between "engineer who knows things" and "engineer who ships" is the only variance that matters at Staff level.

**What this project must prove (the promotion evidence):**

1. You can take a vague problem (conda dependency resolution is slow / fragile / opaque) and turn it into a designed system.
2. You can operate that system in production, including its failures.
3. You can extend it across domains (cloud + AI + performance) without losing coherence.
4. You can make your reasoning legible to others (ADRs, blog, talk).
5. You can finish.

---

## 1. The problem CondaGraph solves

**Real problem:** Computing the correct build/test order for Python buildouts across four platforms (linux-64, linux-aarch64, osx-arm64, win-64) involves traversing thousands of feedstock dependency relationships. Today this is done with ad-hoc scripts, partial caches, and "rebuild everything when in doubt." It's slow, opaque, and a source of recurring PKG-* tickets.

**What CondaGraph does:**

- Ingests conda-forge feedstock metadata via `percy`.
- Builds an authoritative dependency graph keyed by `(feedstock, version, platform)`.
- Answers queries: forward deps, reverse deps, transitive closure, build order (topological sort), conflict detection, "what if I upgrade X" simulation.
- Exposes the graph as a REST API + an MCP server (any AI client can query it natively).
- Runs an AI-assisted CVE triage that, given a CVE report, proposes which feedstocks are affected and drafts a curation file.

**Why this project (not yet another todo app):**

| Property | Why it matters for Staff evidence |
|---|---|
| Real internal pain point | Adoption is the strongest possible signal of value |
| Touches your specialty | Builds on existing credibility, not in spite of it |
| Crosses domains (graphs, cloud, AI, perf) | Forces breadth without sacrificing depth |
| Solo-completable | Demonstrates end-to-end ownership |
| Produces visible artifacts | OSS lib + blog + talk are interview-ready |
| Has a "wrong" answer (correctness verifiable) | Lets you write evals, contracts, formal-ish checks |

---

## 2. Architecture (one diagram, learned by drawing it three times)

```
                                  ┌──────────────────────┐
                                  │ conda-forge metadata │
                                  │   (feedstock repos)  │
                                  └──────────┬───────────┘
                                             │
                                  ┌──────────▼───────────┐
                                  │  Ingest Lambda + SQS │ ← SNS fan-out
                                  └──────────┬───────────┘
                                             │
       ┌─────────────────────────────────────▼────────────────────────────┐
       │                                                                  │
       │        ┌──────────────────┐         ┌────────────────────┐       │
       │        │  Graph engine    │ ◄─────► │  DynamoDB          │       │
       │        │  (Python+Rust)   │         │  single-table      │       │
       │        └──────────────────┘         └────────────────────┘       │
       │                  ▲                                               │
       │                  │                                               │
       │        ┌─────────┴────────┐        ┌──────────────────────┐      │
       │        │  FastAPI service │ ◄──────│  S3: graph snapshots │      │
       │        └────────┬─────────┘        └──────────────────────┘      │
       │                 │                                                │
       └─────────────────┼────────────────────────────────────────────────┘
                         │
              ┌──────────┼──────────┐
              │          │          │
        ┌─────▼───┐  ┌───▼────┐  ┌──▼──────────┐
        │ REST    │  │ MCP    │  │ CVE triage  │
        │ clients │  │ server │  │ assistant   │
        └─────────┘  └────────┘  │ (Claude+    │
                                 │  Pydantic)  │
                                 └─────────────┘
```

Every box becomes one phase. You'll draw this diagram from memory at the end of Phase 2 and again at the end of Phase 6 — the diff is the visible learning.

---

## 3. Learning methodologies embedded in the design

This isn't accidentally well-structured. Each phase deliberately exercises specific methodologies from your Master Learning framework.

| Methodology | Where it lives |
|---|---|
| **Decomposition Learning** | 6 phases; each phase decomposes into ~4 weekly deliverables |
| **Project-Based Learning** | The whole project; one concrete artifact at the end of each phase |
| **Worked Example Analysis** | Each phase points to a reference impl (pydantic-core, ruff, polars, percy) |
| **Spaced Repetition** | DDIA chapters spread across Phases 1–3; Pydantic patterns recur in P1/P2/P4 |
| **Retrieval Practice** | Weekly reflection paragraph; quarterly Iceberg review |
| **Build-Break-Fix Cycle** | "Chaos day" in Phase 3; deliberate failure injection |
| **Code-Read-Predict-Execute** | Reading PyO3/MCP/LangGraph source before using them in P4/P5 |
| **Comparative Implementation** | Same algorithm in pure Python (P1) then Rust (P5); plain Python agent vs LangGraph (P4) |
| **Cross-Paradigm Implementation** | Sync CLI (P1) → async API (P2) → distributed events (P3) |
| **Test-Driven Learning** | Hypothesis properties in P1 before implementations exist |
| **Architectural Decision Records** | One ADR per non-trivial choice, ~30 total |
| **README-Driven Development** | Each phase opens with a README diff before code |
| **Build in Public** | One blog post per phase, ~12 posts/year |
| **Identity-Based Learning** | "I am building this *as* a Staff Engineer would" — write proposals, not requests |
| **70/20/10 split** | 70% phase work, 20% reading DDIA + Larson + Reilly, 10% formal study |
| **Pareto Principle** | Each phase has a "must ship" core (20%) and "nice to have" (80%) — ship the core first |

---

## 4. The 12-month plan at a glance

| Phase | Months | Theme | Single most important deliverable |
|---|---|---|---|
| 0 | 0 (weeks 1–2) | Scaffolding | Public GitHub repo + ADR 0001 + first CI green |
| 1 | 1–2 | Local graph engine (pure Python) | `condagraph build-order numpy` works on real conda-forge data |
| 2 | 3–4 | API + persistence | FastAPI service backed by Postgres, returns build order for 1,000 feedstocks |
| 3 | 5–7 | AWS deployment + event pipeline | Production-deployed service ingesting live feedstock changes; chaos-day report |
| 4 | 8–9 | AI integration | CVE triage assistant + MCP server with eval harness in CI |
| 5 | 10–11 | Performance + Rust hot path | 10× faster transitive-closure via PyO3; published abi3 wheels |
| 6 | 12 | Polish, publication, OSS extract | Talk submitted; 12 blog posts live; one OSS lib released |

If you fall behind: **delete Phase 5 first**, then Phase 4, never compress Phase 3. Phase 3 is the deliverable that proves you can run a distributed system. Without it, the rest is undergrad.

---

## 5. Phase 0 — Scaffolding (weeks 1–2, ~12 hours)

**Why this phase exists:** Every project I've abandoned died because Phase 0 was skipped and I bolted on tooling later. Two hours up front saves twenty later.

### Deliverables

1. Public GitHub repo `condagraph/condagraph`.
2. `pyproject.toml` with: project metadata, uv workspace config, dependency groups, Ruff config, mypy config, pytest config.
3. Pre-commit with Ruff + uv-lock + gitleaks.
4. GitHub Actions: lint + type-check + test matrix (Python 3.13, 3.14).
5. `README.md` explaining the project in 200 words (README-Driven Development).
6. `docs/adr/0001-record-architecture-decisions.md` (the meta-ADR).
7. `docs/specs/condagraph-mvp.md` (the spec, BSSN-sized).
8. License (MIT or Apache-2).
9. First blog post draft: *"What I'm building this year and why."*

### Topics exercised

[22-modern-python-tooling.md](../tooling-and-versions/22-modern-python-tooling.md) (entire doc), [14-adr-templates.md](../architecture-and-patterns/14-adr-templates.md), [29-cicd-python.md](../tooling-and-versions/29-cicd-python.md) (basic), [01-phase-1-foundations.md](../roadmaps/01-phase-1-foundations.md) (SDD setup).

### Success criteria (you cannot leave this phase until)

- `uv sync && uv run pytest && uv run ruff check && uv run mypy src/` all pass.
- A stranger reading the README understands what the project does in 60 seconds.
- The first ADR is committed; you can articulate why you chose MIT/Apache, single-package vs workspace, etc.

### Common failure mode

Spending 4 weeks on tooling because "I might need it later." **Hard stop at 12 hours.** Anything you don't have at hour 12, you don't need yet.

---

## 6. Phase 1 — Local graph engine (months 1–2, ~50 hours)

**Why this phase exists:** Before distributed anything, you must own the algorithm. Solo, in-memory, on one machine. If you can't solve dependency resolution on one laptop, no amount of AWS will save you.

### Deliverables

1. `condagraph` Typer CLI with subcommands: `ingest`, `build-order`, `deps`, `revdeps`, `closure`, `conflict`.
2. Pydantic V2 models for `Feedstock`, `Dependency`, `VersionConstraint`, `Platform` — strict mode, `extra='forbid'`.
3. Graph stored as adjacency lists in memory; serialized to JSON+zstd.
4. **Kahn's algorithm** for topological sort + cycle detection.
5. **Hypothesis property tests** on graph invariants:
   - Topological order respects all edges.
   - Cycle detection is symmetric with absence-of-topo-sort.
   - Forward and reverse deps are mutual inverses.
6. Three named GoF refactors (see [13-gof-patterns-in-python.md](../architecture-and-patterns/13-gof-patterns-in-python.md)): Strategy for platform-specific resolvers, Factory for `SourceType` parsing, Chain of Responsibility for validation pipeline.
7. Real-data smoke test: ingest 1,000 conda-forge feedstocks; compute build order; sub-second on a laptop.
8. `docs/specs/local-graph-engine.md` written **first**, code written against it.
9. ADRs 0002–0005: graph data structure choice, traversal algorithm, persistence format, version-constraint parser.
10. Blog post: *"Building a conda dependency graph from scratch — the algorithm part."*

### Topics exercised

[16-python-3.14-3.15-features.md](../tooling-and-versions/16-python-3.14-3.15-features.md) (use t-strings for shell composition, `compression.zstd`, deferred annotations), [13-gof-patterns-in-python.md](../architecture-and-patterns/13-gof-patterns-in-python.md), [10-ddia-reading-notes.md](../systems-and-data/10-ddia-reading-notes.md) Ch. 1–3, [25-testing-pyramid.md](../testing-and-verification/25-testing-pyramid.md) (Hypothesis), [23-fastapi-pydantic-production.md](../async-and-web/23-fastapi-pydantic-production.md) (Pydantic models), [27-security-playbook.md](../security-engineering/27-security-playbook.md) (`safe_types.py`).

### Worked examples to study

- `networkx` source — how production-grade graph libs structure traversal.
- `pip`'s resolver (`resolvelib`) — backtracking SAT-like dep resolution.
- `percy` (your own) — for the metadata-fetching layer.

### Success criteria

- `condagraph build-order numpy` returns a topologically valid order in <1s.
- Hypothesis runs 500 examples on each property without finding a counterexample.
- `mypy --strict` clean.
- Coverage ≥85% with branch coverage; mutation score (mutmut) ≥70% on `graph/` module.
- The spec was written before the code. (Self-honesty check.)

### Mid-phase checkpoint (~end week 6)

Open a draft PR titled "Phase 1 complete." Diff your week-1 spec vs week-6 reality. Where did the spec lie? **Write a paragraph about that diff.** This is your first calibration data point and a teaching artifact for your future self.

### Common failure modes

- **Optimization too early.** No Rust yet. Pure Python, readable, slow if needed.
- **Over-modeling.** Three Pydantic models, not thirty. You can always split later.
- **Skipping Hypothesis** because "I have unit tests." Properties find bugs unit tests can't. Spend 4 hours; it'll pay back forever.

---

## 7. Phase 2 — API + persistence (months 3–4, ~50 hours)

**Why this phase exists:** A CLI that runs once is a toy. A service that runs continuously is a system. Phase 2 is where you cross that line.

### Deliverables

1. FastAPI 0.136+ service exposing `GET /feedstocks/{name}`, `GET /feedstocks/{name}/deps`, `GET /build-order?packages=...`, `POST /simulate`.
2. PostgreSQL 17 via SQLAlchemy 2.0 async + asyncpg + Alembic.
3. testcontainers-Postgres for component tests.
4. Schema designed from access patterns (write the access patterns *first*).
5. OpenTelemetry instrumentation: traces on every request + DB query.
6. schemathesis contract tests in CI against the OpenAPI spec.
7. Docker image for the service; docker-compose for local dev (`app + postgres + jaeger`).
8. Structured logging with correlation IDs.
9. ADRs 0006–0010: API design, DB choice, schema design, migration strategy, observability stack.
10. Blog post: *"FastAPI + Pydantic V2 + SQLAlchemy 2.0 async — what changed since 2023."*

### Topics exercised

[23-fastapi-pydantic-production.md](../async-and-web/23-fastapi-pydantic-production.md), [28-database-patterns.md](../systems-and-data/28-database-patterns.md), [25-testing-pyramid.md](../testing-and-verification/25-testing-pyramid.md) (schemathesis + testcontainers), [10-ddia-reading-notes.md](../systems-and-data/10-ddia-reading-notes.md) Ch. 5–8, [01-phase-1-foundations.md](../roadmaps/01-phase-1-foundations.md) (OTel).

### Worked examples to study

- `fastapi-best-practices` repo on GitHub.
- A real production FastAPI codebase (e.g., `langchain-ai/langserve`, `pydantic/logfire`).

### Success criteria

- Service starts, accepts requests, returns build orders for ≥1,000 feedstocks loaded from Postgres.
- p99 latency <200ms for typical queries.
- `schemathesis run` is green; coverage phase finds no schema-shape violations.
- One end-to-end trace visible in Jaeger showing request → API → DB → response.
- Migrations run forward and backward cleanly.
- One **proposal document** circulated to a colleague at Anaconda for feedback on the API shape. This is the influence-without-authority muscle.

### Common failure modes

- **Designing the schema before the access patterns.** You'll end up with a relational model that doesn't fit DynamoDB later. Patterns first.
- **Skipping testcontainers** because SQLite is faster. SQLite hides Postgres-specific bugs; you'll find them in prod.
- **Not instrumenting from day 1.** Adding OTel after the service exists is 5× the work.

---

## 8. Phase 3 — AWS deployment + event pipeline (months 5–7, ~80 hours)

**Why this phase exists:** This is the phase that proves you can run distributed systems. If you finish nothing else, finish this.

### Deliverables

1. AWS CDK Python stack deploying: VPC, RDS Postgres (or DynamoDB single-table — choose one with an ADR), Lambda ingest, SQS, SNS, S3, API Gateway, CloudWatch.
2. SNS → SQS fan-out: feedstock-change events trigger graph updates.
3. Lambda Powertools v3.29+: structured logger, `@idempotent` decorator, Pydantic parser, batch processor.
4. Migration from Postgres to DynamoDB single-table — **or** documented ADR explaining why Postgres stays. Either is fine; the decision must be written down.
5. RDS Proxy (if Postgres) or DAX (if DynamoDB) for connection management.
6. **Chaos day exercise**: deliberately kill a Lambda mid-execution, double-publish a message, simulate SQS visibility-timeout mismatch. Document in `docs/chaos-day-1.md`.
7. SLOs defined: 99.5% success rate, p99 <500ms ingest-to-queryable.
8. CDK-nag in CI; zero high-severity findings.
9. OpenTelemetry → Honeycomb (free tier) or Grafana Cloud.
10. ADRs 0011–0020: every AWS resource choice has an ADR.
11. Blog post: *"Chaos day on a serverless dependency-graph pipeline — what broke and what didn't."*

### Topics exercised

[11-aws-primitives-playbook.md](../systems-and-data/11-aws-primitives-playbook.md) (entire doc), [02-phase-2-distributed-cloud.md](../roadmaps/02-phase-2-distributed-cloud.md), [10-ddia-reading-notes.md](../systems-and-data/10-ddia-reading-notes.md) Ch. 9–12, [27-security-playbook.md](../security-engineering/27-security-playbook.md) (IAM least-privilege, secrets), [21-supply-chain-security.md](../security-engineering/21-supply-chain-security.md) (provenance for Lambda artifacts).

### Worked examples to study

- AWS Lambda Powertools example apps (`aws-lambda-powertools/powertools-lambda-python/examples`).
- `aws-samples/aws-cdk-examples/python`.
- Anthropic's own service architecture posts (the `anthropic.com/engineering` blog).

### Success criteria

- The service is live at a real URL (even if behind auth).
- A change to a real conda-forge feedstock results in a graph update visible to the API within 30 seconds.
- Chaos-day report exists and is honest about what broke.
- CloudWatch dashboard shows SLO compliance for the past 7 days.
- Cost is documented (target: <$30/month at idle).
- You can draw the production architecture diagram from memory. Test yourself.

### The promotion-conversation artifact

At the end of Phase 3 you have **a deployed system you operate**. This is the single most important sentence on a Staff promotion packet. Not "I designed" or "I prototyped" — **"I operate."**

### Common failure modes

- **Over-engineering the IaC.** One CDK app, not three. One stack per environment.
- **Skipping chaos day.** This is the entire point of the phase.
- **Treating an ADR as paperwork.** Each one should answer "why not the alternative?"
- **Not setting a cost ceiling.** AWS bills will surprise you.

---

## 9. Phase 4 — AI integration (months 8–9, ~50 hours)

**Why this phase exists:** Without this phase, you're a strong systems engineer in 2026. With it, you're a strong systems engineer who can build *and evaluate* LLM-powered features — and that combination is rare and hireable.

### Deliverables

1. **CVE triage assistant**: input a CVE report; the agent uses your graph service to identify affected feedstocks; emits a Pydantic-validated `CurationDraft`; refuses to commit anything without human confirmation.
2. **MCP server** exposing the graph: forward/reverse deps, transitive closure, conflict detection. Any MCP client (Claude Desktop, Cursor, Claude Code) can query it.
3. **Model routing**: Haiku 4.5 for classification, Sonnet 4.6 default, Opus 4.7 only for hard reasoning. Documented in an ADR.
4. **Eval suite**: 50 golden CVE triage cases. promptfoo in CI runs against every prompt change. Accuracy drop >5% blocks the PR.
5. **Inspect AI** task for safety/capability eval at higher rigor.
6. **Langfuse** observability on every Claude call: cost, latency, quality.
7. **Cross-paradigm implementation**: build the agent workflow once in plain Python + Pydantic, then once in LangGraph. Write the diff up.
8. ADRs 0021–0024: model selection, eval methodology, MCP transport choice, prompt versioning strategy.
9. Blog post: *"Building an eval harness before you build the agent — what I wish I'd done in 2024."*

### Topics exercised

[12-ai-engineering-playbook.md](../ai-engineering/12-ai-engineering-playbook.md), [03-phase-3-ai-engineering.md](../roadmaps/03-phase-3-ai-engineering.md), [25-testing-pyramid.md](../testing-and-verification/25-testing-pyramid.md) (evals are tests with different language).

### Worked examples to study

- Anthropic's "code execution with MCP" blog post.
- LangGraph's own examples repo.
- A real MCP server like `modelcontextprotocol/servers/src/filesystem` to copy structure from.

### Success criteria

- The eval suite runs in CI; you can show its results from the last 10 PRs.
- The CVE assistant has produced ≥10 real curation drafts; humans accepted ≥7 with minor edits.
- Cost per triage is <$0.10 on average (routing works).
- Refusal handling is explicitly tested.
- Langfuse dashboard exists; you can answer "is v3 prompt better than v2" with data, not vibes.

### Common failure modes

- **Building the agent before the eval.** Without evals, you're guessing.
- **Auto-merging AI output.** Always a human-confirmation gate.
- **Letting the framework drive.** Plain-Python first; LangGraph because you need state, not because it's fashionable.
- **Skipping prompt versioning.** "It worked yesterday" with no diff is unfixable.

---

## 10. Phase 5 — Performance + Rust hot path (months 10–11, ~50 hours)

**Why this phase exists:** Phase 5 is where you prove you understand performance is a measurement problem, not a coding problem — and that you can drop to Rust when measurement justifies it. This is the most *deletable* phase if time gets tight, but skipping it leaves the Rust-Python interop topic uncrossed.

### Deliverables

1. **Profile** the production service with Scalene + py-spy + memray. Identify the top-3 hot paths.
2. **Benchmark suite** with pytest-benchmark; baseline numbers checked in.
3. **Decision tree** applied (see [26-performance-optimization.md](../performance/26-performance-optimization.md)): for each hot path, pick Numba / Cython / Rust / no-op, with rationale.
4. **One Rust+PyO3 module** for transitive-closure computation: abi3 wheel, free-threading-safe (`gil_used = false`), maturin-built, cibuildwheel matrix.
5. **Benchmark diff**: Python vs Rust, with statistical comparison (pytest-benchmark's compare).
6. **Free-threading experiment**: same workload on Python 3.14 GIL vs 3.14t. Write up findings.
7. ADRs 0025–0027: which hot path to rewrite, Rust vs Cython, free-threading deploy decision.
8. Blog post: *"When Rust earned its place in my Python service (and where it didn't)."*

### Topics exercised

[26-performance-optimization.md](../performance/26-performance-optimization.md), [24-rust-python-interop.md](../rust-interop/24-rust-python-interop.md), [16-python-3.14-3.15-features.md](../tooling-and-versions/16-python-3.14-3.15-features.md) (free-threading reality check).

### Worked examples to study

- pydantic-core source (the canonical Python+Rust hybrid).
- ruff (more complex, larger).
- polars-python bindings (for the Arrow FFI patterns).

### Success criteria

- Measurable speedup ≥5× on the rewritten hot path.
- abi3 wheels build cleanly for linux-x86_64, linux-aarch64, macos-arm64, win-x86_64.
- A regression test prevents future Python and Rust impls from disagreeing on output.
- You can explain, on a whiteboard, why this hot path benefits from Rust and a different one wouldn't.

### Common failure modes

- **Rewriting without measuring.** This is the entire trap.
- **Choosing Rust because it's fun.** Choose it because the profile points there.
- **Forgetting cross-platform wheels.** Test on at least three OS in CI.
- **Free-threading in production.** Test, document, but don't deploy until your deps support it.

---

## 11. Phase 6 — Polish, publication, OSS extract (month 12, ~30 hours)

**Why this phase exists:** A Staff promotion is partly about what you built and partly about what others learned from you. Phase 6 turns the project into a teaching artifact.

### Deliverables

1. **Supply-chain hardening**: PyPI Trusted Publishers, PEP 740 attestations on every release, SLSA Build Track L3 provenance, CycloneDX SBOM in every wheel (hatchling 1.29 PEP 770).
2. **Documentation site** (MkDocs Material): architecture, ADRs, ops runbook, API reference (from OpenAPI).
3. **Extract one OSS library** from `condagraph` — most natural candidates: `pydantic-safe-types` (your `safeconf` lesson), `aws-idempotency-key`, or `mcp-graph-server-template`. Publish to PyPI with full release pipeline.
4. **Conference talk submission** to EuroPython 2026 (deadline ~early 2026) or PyCon US 2027 (CFP opens autumn 2026). Topic: "Building, evaluating, and operating an AI-augmented dependency graph service — what one year of solo work taught me."
5. **12 blog posts** total, polished and indexed at your site.
6. **Year-1 retrospective** at `~/leadership/docs/retrospectives/year-1.md`: what shipped vs what was committed; calibration data.
7. **Mentorship artifact**: a "how to onboard to CondaGraph in one day" doc, tested by giving it to a junior colleague.
8. ADRs 0028–0030: OSS extraction choice, doc tooling choice, future direction.

### Topics exercised

[21-supply-chain-security.md](../security-engineering/21-supply-chain-security.md), [29-cicd-python.md](../tooling-and-versions/29-cicd-python.md), [04-phase-4-staff-skills.md](../roadmaps/04-phase-4-staff-skills.md), [15-staff-engineer-resources.md](../staff-and-leadership/15-staff-engineer-resources.md).

### Success criteria

- The OSS library has ≥1 user other than you.
- A junior colleague successfully onboarded to the codebase using your guide alone.
- The retrospective is honest about the gap between plan and delivery.
- The talk proposal was submitted (not necessarily accepted — submission is the deliverable).

---

## 12. Visibility plan (the often-skipped half)

Visibility is what converts work into promotion evidence. Pick **one channel** and stick to it. The recommendation from [04-phase-4-staff-skills.md](../roadmaps/04-phase-4-staff-skills.md) is a sustained blog (one post per phase = 12 posts, sustainable, compounding). If you genuinely prefer talks, swap in: one internal lunch-and-learn per phase, plus one external talk submission at end.

### The 12 blog post queue (titles in present-tense to force completion)

| # | Title (working) | Phase |
|---|---|---|
| 1 | "What I'm building this year and why" | 0 |
| 2 | "Building a conda dependency graph from scratch — the algorithm part" | 1 |
| 3 | "Hypothesis property-based testing on graph invariants" | 1 |
| 4 | "FastAPI + Pydantic V2 + SQLAlchemy 2.0 async — what changed since 2023" | 2 |
| 5 | "schemathesis in CI: contract tests you actually run" | 2 |
| 6 | "Chaos day on a serverless dependency-graph pipeline" | 3 |
| 7 | "Single-table DynamoDB for a dep-graph service — three months later" | 3 |
| 8 | "Building an eval harness before you build the agent" | 4 |
| 9 | "Exposing your service as an MCP server in 200 lines" | 4 |
| 10 | "When Rust earned its place in my Python service" | 5 |
| 11 | "Free-threaded Python in 2026: the cross-platform builder POV" | 5 |
| 12 | "The 12-month plan retrospective" | 6 |

If you write nothing else, write posts 1, 6, 8, 10, and 12. Those five tell the entire story.

### Distribution channel order

1. Your own blog (own the URL, own the SEO).
2. Cross-post to `dev.to` and `Medium` (engineering pubs).
3. Share to `r/Python`, `Hacker News`, Bluesky/Mastodon. (Not Twitter/X for engineering content in 2026.)
4. Link from your `staffeng.com` profile and LinkedIn.

---

## 13. Promotion evidence map

This is the table you assemble at the end of year 1 for the promotion conversation. Fill it in as you go.

| Staff-Engineer competency | Evidence from CondaGraph |
|---|---|
| Designs systems end-to-end | Architecture diagram + ADRs 0001–0030 |
| Operates production systems | Phase 3 deployed service; chaos-day report; SLO dashboard |
| Cross-domain technical depth | Graph algorithms + AWS + AI + Rust + perf + security |
| Distributed-systems judgment | DDIA-vocabulary design docs; chaos day; idempotency proof |
| Modern AI-eng practice | Eval suite in CI; MCP server; routing; refusal handling |
| Visible expertise | 12 blog posts; conference talk submitted; OSS library published |
| Influence without authority | 6+ proposal documents circulated; junior onboarded |
| Architectural decision-making | ~30 ADRs with rationale and alternatives |
| Mentoring & knowledge transfer | Onboarding guide; lunch-and-learns; blog posts |
| Finishes what you start | Year-1 retro showing actual ship rate |

If even half of these cells are filled with concrete artifacts at year end, the promotion conversation writes itself.

---

## 14. Watch out for — the seven failure modes that kill solo projects

1. **Scope creep into Phase 7.** There is no Phase 7. Cut early; ship what you have.
2. **"I'll catch up next week."** No. Resume the cadence; don't double up.
3. **Optimizing tooling instead of shipping features.** Phase 0 has a 12-hour cap.
4. **Building Phase 4 (AI) without Phase 3 (production).** AI on a toy is a toy.
5. **Writing zero blog posts because "I'll polish them later."** A messy post shipped > a perfect post unshipped.
6. **Treating ADRs as paperwork.** Each ADR's value is what it forces you to *think*, not what it records.
7. **Confusing motion with progress.** Two hours of refactoring is not two hours of shipping. Track shipped-deliverables-per-month, not hours.

---

## 15. The weekly cadence (drawn from [00-master-index.md](../../runbooks/secure-engineering/00-master-index.md))

| Day | Block | Activity |
|---|---|---|
| Mon eve | 60 min | One DDIA chapter (P1–3); one AI-eng essay (P4); one Larson/Reilly post (P5–6) |
| Tue eve | 90 min | CondaGraph code: current phase's primary deliverable |
| Wed eve | 60 min | One supporting artifact: ADR, blog draft paragraph, refactor, or eval case |
| Thu eve | 90 min | CondaGraph code: tests, docs, observability for what you built Tuesday |
| Sat AM | 30 min | Weekly reflection paragraph → `docs/reflections/YYYY-MM.md` |

**Total: ~5.5 hours/week, sustainable for 50 weeks.**

If you only do one thing per week, do the Saturday reflection. It is the load-bearing habit.

---

## 16. The masterpiece question (honest)

Will building CondaGraph make you outstanding?

**No project can make you outstanding by itself.** What this project does is give you the *evidence* to be recognized as such — *if* you ship it well. Five things separate engineers who finish from those who don't:

1. They ship the smallest version of each phase before perfecting it.
2. They write down decisions while making them, not after.
3. They make their thinking visible to others (blog, talks, ADRs).
4. They optimize for the boring 80% (tests, observability, docs, security).
5. They tell the truth in retrospectives.

If you do those five, CondaGraph will be the project you point to in three Staff/Principal interviews over the next five years. If you don't, it'll be another half-finished repo.

The masterpiece isn't the system. **The masterpiece is the version of you that builds the system.**

---

## 17. Closing sections

**Lesson →** A 12-month project is not 52 weeks of work; it is 6 phases of decisive shipping with reflection between them. The cadence matters more than any single phase. Skipping reflection is how the year ends with a half-built repo and no story to tell.

**For future →** When CondaGraph reaches a stable v1.0, year 2 deepens one direction: probably AI eng (the highest-leverage adjacency given 2026 trends) or supply-chain security (your specialty + a hot area). Decide based on what month-12 retrospective taught you, not what you predicted in month 1.

**Automate it →** Two CLIs to build in Phase 0: `weekly-review` (Typer; opens tracker + reflection file + reading list every Sunday) and `adr-new "title"` (scaffolds MADR template with next number). Both are 30-line scripts; they remove the weekly setup friction that kills most solo projects.

**Watch out for →**
1. Treating this doc as a contract. It's a spec. Update it quarterly.
2. Adding phases. There are 6. If a new idea arrives, it goes into year 2.
3. Skipping the visibility half. The work without the blog/talk is half the evidence.
4. Optimizing for the wrong audience. Build for the colleague who would use CondaGraph, not for the interviewer who might evaluate you. The first audience produces a better artifact for the second.

**Post-mortem →** End of each phase: 2-paragraph retro to `docs/retrospectives/phase-N.md`. End of year: full retrospective at `docs/retrospectives/year-1.md`. After year 1, those six retros are the most honest data anyone has about your real engineering velocity. Show them in the promotion conversation. Calibrated self-assessment is itself a Staff-level signal.

**Utility improvement →** `conda-helpers/learning/{weekly_review.py, adr_new.py, phase_tracker.py, blog_skeleton.py, retro_template.py}`. Five small CLIs; each <50 lines; collectively the meta-infrastructure for the year.

**Docs →** This masterpiece guide lives at `~/leadership/docs/specs/2026-condagraph-masterpiece.md` and is linked from every phase plan and every reference doc. Update it at each phase boundary. Read it on the first Monday of each month.
