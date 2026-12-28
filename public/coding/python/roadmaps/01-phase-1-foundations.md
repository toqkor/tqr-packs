---
type: Reference
title: 'Phase 1 (Months 1–3): Foundations You Touch Daily'
description: Why → You write Python at Senior level, but several foundations are uneven. The cheapest leverage is patching the weakest ones now before they limit downstream phases. Three tracks.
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

# Phase 1 (Months 1–3): Foundations You Touch Daily

> **Period:** Jun–Aug 2026 | **Hours/week:** ~6 | **Pet-project phase:** Local graph engine (Typer + Kahn's algorithm) → start GoF refactor

**Why →** You write Python at Senior level, but several foundations are uneven. The cheapest leverage is patching the weakest ones **now** before they limit downstream phases. Three tracks in parallel; each one welds new knowledge to code you would touch anyway.

---

## Tracks

### Track 1: Design patterns through your existing code

**Why →** GoF read cover-to-cover is dry. GoF found *inside code you wrote* is vivid and sticks.

Open `perseverance-python-buildout` and `aggregate-duct-tape`. Each week identify **one** pattern living in your real code and refactor a small piece to make it explicit and named. Three patterns to start:

1. **Strategy** — anywhere you switch behavior by platform (linux-64, osx-arm64, win-64).
2. **Factory** — anywhere you construct different objects based on input type (SourceType StrEnum branches in `aggregate-duct-tape` PR #23 is a Factory in disguise).
3. **Chain of Responsibility** — pre-commit and CSV validation pipelines are exactly this.

By month 3 you have ~12 refactored patterns and the abstract knowledge is welded to concrete memory.

**Reference:** [13-gof-patterns-in-python.md](../architecture-and-patterns/13-gof-patterns-in-python.md) for the catalog.

**Deliverable:** one refactor PR per week. Commit message format: `refactor(pattern): name the <pattern> in <module>`.

---

### Track 2: Production-grade Python at scale

**Why →** Code that works for one user ≠ code that runs for thousands. Close the three honest-gap areas: structured concurrency, memory profiling, observability.

#### 2a. Structured concurrency beyond `asyncio.gather`

The mental model shift: **tasks should have owners and lifetimes; never orphan tasks leaking around the loop.**

```python
# perseverance-python-buildout/src/fetchers/parallel_meta.py
# Why: TaskGroup gives owners + lifetimes; an exception cancels siblings cleanly
import asyncio

async def fetch_all_metas(feedstocks: list[str]) -> list[dict]:
    async with asyncio.TaskGroup() as tg:
        tasks = [tg.create_task(fetch_meta(f)) for f in feedstocks]
    return [t.result() for t in tasks]  # all done or all cancelled
```

For "take whatever arrived in 3s, proceed" patterns, use **AnyIO** (`move_on_after()` exits cleanly vs raising). AnyIO is what Anthropic/OpenAI/Google Python SDKs use internally.

- Python 3.11+ `asyncio.TaskGroup` docs: https://docs.python.org/3/library/asyncio-task.html
- AnyIO "why" page: https://anyio.readthedocs.io/en/stable/why.html

#### 2b. Memory profiling

Until you can diagnose "why is this process so fat" without guessing.

| Tool | Use for |
|---|---|
| **memray** | Production memory profiling; native + Python; `memray attach PID` |
| **tracemalloc** (stdlib) | Lightweight, production-safe; track top-N allocators |
| **py-spy** | Out-of-process sampling CPU profiler; no instrumentation |

```python
# conda-helpers/profiling/memory_check.py
# Why: snapshot top 10 memory consumers before/after a graph build
import tracemalloc

tracemalloc.start()
build_dependency_graph(feedstocks)
snapshot = tracemalloc.take_snapshot()
for stat in snapshot.statistics("lineno")[:10]:
    print(stat)
```

- memray: https://github.com/bloomberg/memray

#### 2c. Observability — OpenTelemetry Python

Three signals (traces / metrics / logs) as one model. Logs signal is still being stabilized in 2026 but traces and metrics are solid.

```python
# conda-helpers/observability/otel_setup.py
# Why: one provider per process; for Gunicorn/uWSGI register post_fork hook
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter

provider = TracerProvider()
provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))
trace.set_tracer_provider(provider)
tracer = trace.get_tracer("conda-helpers")

with tracer.start_as_current_span("build_graph") as span:
    span.set_attribute("feedstock.count", len(feedstocks))
    build_dependency_graph(feedstocks)
```

- OTel Python docs: https://opentelemetry.io/docs/languages/python/
- OTel Declarative Configuration reached stability April 2026 (single YAML defines pipelines). Watch the Python implementation land.

---

### Track 3: System design fundamentals (DDIA 2nd ed)

**Why →** This is the vocabulary you need for the next 9 months. Without it, every architecture conversation has a translation layer slowing you down.

**Read DDIA 2nd Edition (Kleppmann + Riccomini, 2026)** one chapter per week. Don't take notes the first pass; just read. When a chapter clicks, write one paragraph in your own words to `docs/reflections/`.

Three new/revised chapters in 2nd ed:
1. **Trade-offs in Data Systems Architecture**
2. **Defining Nonfunctional Requirements**
3. **The Trouble with Distributed Systems**

Detailed chapter-by-chapter mapping to your pet project: [10-ddia-reading-notes.md](../systems-and-data/10-ddia-reading-notes.md).

**Phase 1 example exercise:** take the local graph engine of your Dependency Graph Service. Write its design doc in DDIA vocabulary — consistency model (single-process, no replication), partitioning approach (none, single in-memory graph), failure modes (process crash loses state), scaling ceiling (whatever fits in RAM). This trains the muscle more than reading another article.

---

## Pet project deliverables for Phase 1

By end of month 3 you should have:

1. **Local graph engine working** — Typer CLI, Kahn's algorithm for topological sort, reads `meta.yaml`/`recipe.yaml` via `percy`, outputs a build order.
2. **At least 8 GoF refactors merged** into `perseverance-python-buildout` or `aggregate-duct-tape`.
3. **Memory profile baseline** for the graph engine — know the working-set size, allocation hotspots, RSS at peak.
4. **OpenTelemetry instrumentation** on at least one CLI command, exporting to Console (Phase 2 swaps in real backend).
5. **DDIA-vocabulary design doc** for the local graph engine at `pet-project/docs/specs/local-graph-engine.md`.
6. **Three ADRs** — one for each non-trivial decision (graph data structure, traversal algorithm, persistence format).

---

## Python 3.14 / 3.15 features to actually use in Phase 1

Released Oct 2025; full reference in [16-python-3.14-3.15-features.md](../tooling-and-versions/16-python-3.14-3.15-features.md). Use these now:

1. **PEP 649 deferred annotations** — drop `from __future__ import annotations`; Pydantic forward refs cleaner.
2. **PEP 750 t-strings** — safer composition for any shell/SQL command in build scripts.
3. **PEP 784 `compression.zstd`** — drop the third-party zstd dep; conda already uses zstd.
4. **PEP 768 zero-overhead debugger** — `pdb -p PID` attaches to a running graph-build process.

Hold off until ecosystem catches up:
- **Free-threaded (PEP 779)** — officially supported but only ~50% of top native-wheel packages ship FT wheels (May 2026). Test against it now, don't deploy until 80%+.
- **Subinterpreters (PEP 734)** — stdlib but ecosystem-thin. Watch.
- **Experimental JIT** — opt-in, measure before committing.

---

## Reading list (Phase 1)

| Resource | Pages/sessions | Why |
|---|---|---|
| **DDIA 2nd ed** (Kleppmann + Riccomini, O'Reilly 2026) | 1 chapter/week × 12 weeks | The vocabulary; non-negotiable |
| **Refactoring** (Fowler, 2nd ed, 2018) | Skim catalog; deep-read Ch. 1, 6, 9 | Reference, not cover-to-cover |
| **refactoring.guru** | As you encounter each pattern | Free, Python examples |
| **lethain.com** (Larson) | Weekly | Calibration; subscribe to RSS |
| **Pragmatic Engineer** (Orosz) | Weekly | Industry context |

---

## Weekly cadence (Phase 1 specifics)

| Day | Block | Phase 1 activity |
|---|---|---|
| Mon eve | 60 min | One DDIA chapter |
| Tue eve | 90 min | Pet project: graph engine implementation |
| Wed eve | 60 min | One refactor PR: make a GoF pattern explicit |
| Thu eve | 90 min | Pet project: tests, OTel instrumentation |
| Sat AM | 30 min | Reflection paragraph |

---

## Closing sections

**Lesson →** Patching foundations is cheapest when you can do it inside code you'd touch anyway. The Phase 1 mistake is treating these as separate study; the move is to find the foundation problem already living in your repos.

**For future →** Phase 2 assumes you can read any architecture in DDIA vocabulary and instrument any service with OTel. If at end of month 3 those two are not fluent, repeat Phase 1 for 4 more weeks before moving on. There is no value in advancing past a foundation you don't have.

**Automate it →** Build `conda-helpers/learning/weekly_review.py` as a Typer CLI (50 lines). Interface: `weekly-review --phase 1 --start` opens the tracker, reading list, and reflection file in `$EDITOR`. `weekly-review --reflect` appends a timestamped paragraph. Schedule via `launchd` (macOS) or `cron` Sunday 18:00. This removes the weekly setup friction that kills most self-directed plans.

**Watch out for →**
1. Over-reading. One book (DDIA) plus refactoring.guru. Resist the urge to buy 5 more.
2. Skipping reflection because "I didn't learn anything this week." Write the paragraph anyway; "nothing landed this week" is data.
3. Treating GoF as theoretical. The pattern is only learned when it lives in your repo with a named module.

**Post-mortem →** End of Phase 1 (~Aug 31, 2026): write 2-paragraph retro to `docs/retrospectives/phase-1.md`. Compare commitments vs delivery. The first variance is your calibration baseline.

**Utility improvement →** `conda-helpers/learning/weekly_review.py` (Typer + `subprocess` + path conf). Reusable across all four phases by `--phase N` flag. Self-contained, no deps beyond Typer.

**Docs →** This phase plan lives at `~/leadership/docs/plans/phase-1-foundations.md`.
