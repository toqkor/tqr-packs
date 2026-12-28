---
type: Reference
title: Tier 5 — Systems Design & Data
description: 'Why → lab manual, not reference. Same loop: predict → run → explain the gap. Each concept: Idea → Mechanism → Lab (verified output) → Verify → Misconception↔Correct → Packaging hoo.'
tags:
- tqr
- coding
- python
- systems-and-data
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

# Tier 5 — Systems Design & Data

> Priority: **P2** · Time: **~18h** · Prereqs: **Tier 0, Tier 3** · Iceberg: **the judgment layer AI can't own.** Architecture and data-modeling decisions are hard to delegate, expensive to reverse, and require trade-off judgment under ambiguity — the AI-resistant core.
>
> **Objective:** own how to structure systems and data so they stay correct under **scale, failure, and concurrency** — designing for partial failure and idempotency _up front_ instead of patching data corruption later.
>
> **Mnemonic:** _I Cache Queues, Distribute Databases_ → **I**dempotency · **C**aching · **Q**ueues/backpressure · **D**istributed fundamentals · **D**atabase internals.

---

## How to use this file (read once)

**Why → lab manual, not reference.** Same loop: **predict → run → explain the gap.** Each concept: **Idea → Mechanism → Lab (verified output) → Verify → Misconception↔Correct → Packaging hook → Hook.**

**Environment note on verified outputs.** Every lab here ran on a real machine (**CPython 3.10 + stdlib `asyncio`, `functools`, `sqlite3`; Linux**) — no external services needed. The database lab uses stdlib `sqlite3`'s real `EXPLAIN QUERY PLAN`, so you see an actual planner switch from full scan to index seek. Your absolute numbers differ; the behaviors are the lesson.

### The postal network (sketch it from memory before you start)

```
   parcel ─▶ [tracking number]  re-delivery is safe          → IDEMPOTENCY
          ─▶ [pickup locker]    avoid re-fetching             → CACHING
          ─▶ [sorting depot]    smooths surges, sheds overload→ QUEUES / BACKPRESSURE
          ─▶ [unreliable regions] parcels cross partitions    → DISTRIBUTED
          ─▶ [central ledger]   durable, recoverable record   → DATABASE (WAL, indexes)
```

### Why this tier matters (the payoff)

You can rewrite a function in an afternoon; you cannot un-corrupt a ledger or reverse a data model that three services now depend on. These decisions are _load-bearing and one-way_. An AI will happily generate a producer/consumer loop or a `charge()` endpoint — but whether it's **retry-safe, bounded, and idempotent** is a judgment call about failure modes, and that judgment is exactly what doesn't delegate. Design for partial failure and idempotency up front and "the retry double-charged a customer" never happens; skip it and you're doing forensic data repair.

---

## Concept 1 — Idempotency & safe operations (I)

**Idea.** An **idempotent** operation can be retried without changing the result beyond the first apply. Because retries are _inevitable_ on real networks, idempotency is the prerequisite for every safe retry, queue, and distributed write.

**Mechanism.**

1. **The problem.** A client sends "charge $100", the server charges, but the _acknowledgment_ is lost. The client can't tell "did it work?" from "did it fail?", so it retries — and without protection, charges again.
2. **The idempotency key.** The client attaches a unique key per logical operation. The server records `key → result` durably (a DB row, not a dict, in production). On a retry with the same key, it returns the _stored_ result instead of re-running the side effect.
3. **Where the guard lives.** The check-and-record must be atomic with the side effect (same transaction, or a unique constraint on the key) — otherwise two concurrent retries both pass the check. Fail-Fast on a duplicate key is the safe default.

### Lab 1 — A retry can't double-charge (verified)

```python
# conda-helpers/labs/tier5/idempotency.py
seen = {}                                  # key -> result (persist durably in prod!)
charges = []
def do_charge(amount):                     # the real side effect
    charges.append(amount); return {"ok": True, "amount": amount, "id": len(charges)}
def charge(key, amount):
    if key in seen: return seen[key]       # retry-safe: return the recorded result
    r = do_charge(amount); seen[key] = r; return r

r1 = charge("req-abc", 100)                # first apply
r2 = charge("req-abc", 100)                # retry
r3 = charge("req-abc", 100)                # retry again
print("results identical:", r1 == r2 == r3, "| id:", r1["id"])
print("times side-effect ran:", len(charges), "(expected 1)")
```

**Verified output:**

```
results identical: True | id: 1
times side-effect ran: 1 (expected 1)
```

Three `charge` calls, **one** actual charge. Remove the `if key in seen` guard and `len(charges)` becomes 3 — a triple-charged customer.

**Verify → prove the failure mode first.** Delete the guard and re-run: the side-effect counter climbs with every retry. That's the bug idempotency prevents. Then confirm the key must be _durable_: if `seen` is an in-memory dict and the process restarts mid-retry, the guard is gone — which is why production stores the key in the same database as the side effect, protected by a unique constraint.

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"Networks are reliable, so retries are rare."|Retries are inevitable (lost ACKs, timeouts, restarts); design for _at-least-once_ delivery from day one.|
|"I'll retry only on clear failures."|A lost ACK is indistinguishable from a lost request; the client must retry the ambiguous case, so the server must be idempotent.|
|"An in-memory seen-set is enough."|It vanishes on restart and isn't shared across replicas; persist the key with a unique constraint.|

**Packaging hook.** A build/publish pipeline step that "upload artifact" must be idempotent — a network blip mid-upload triggers a retry, and without an idempotency key (or content-addressed name, Tier 2/4) you get duplicate or corrupted uploads. Content-addressable storage _is_ idempotency: the same bytes map to the same name, so re-uploading is a no-op.

**Hook.** _"Same key, same outcome — retries can't double-charge."_

---

## Concept 2 — Caching & invalidation (C)

**Idea.** A cache trades **freshness for speed**. Lookup is easy; the genuinely hard part is **invalidation** — keeping cached data correct — and bounding the cache so it doesn't become an unbounded memory leak.

**Mechanism.**

1. **Cache keyed reads.** Store `key → value` so repeat reads skip the expensive computation/fetch. A TTL expires entries after a time; explicit eviction drops them on write.
2. **Bound it.** An unbounded cache grows until it exhausts memory. `lru_cache(maxsize=N)` keeps the _N_ most-recently-used entries and evicts the least-recently-used — bounded memory, good hit rate for skewed access.
3. **Invalidation is the hard part.** Stale data is a _correctness_ bug wearing a performance costume. On every write that changes a cached value, you must evict (or update) the entry — and getting "which keys does this write affect?" right is the perennial trap.

### Lab 2 — Bounded LRU + eviction + explicit invalidation (verified)

```python
# conda-helpers/labs/tier5/caching.py
from functools import lru_cache
calls = {"n": 0}
@lru_cache(maxsize=2)                       # bounded: only 2 entries kept
def resolve(pkg):
    calls["n"] += 1; return f"{pkg}-1.0"    # "expensive" backend lookup

resolve("a"); resolve("b"); resolve("a")    # a miss, b miss, a HIT
print("after a,b,a:", resolve.cache_info(), "| backend calls:", calls["n"])
resolve("c")                                 # cache full (a,b) -> evict LRU ('b')
resolve("b")                                 # 'b' was evicted -> miss, recomputed
print("after c,b:  ", resolve.cache_info(), "| backend calls:", calls["n"])
resolve.cache_clear()                        # explicit invalidation
print("after clear:", resolve.cache_info())
```

**Verified output:**

```
after a,b,a: CacheInfo(hits=1, misses=2, maxsize=2, currsize=2) | backend calls: 2
after c,b:   CacheInfo(hits=1, misses=4, maxsize=2, currsize=2) | backend calls: 4
after clear: CacheInfo(hits=0, misses=0, maxsize=2, currsize=0)
```

`a,b,a` → 2 backend calls + 1 hit. Adding `c` **evicts `b`** (maxsize=2), so re-requesting `b` misses and recomputes (backend calls 2→4). `cache_clear()` is explicit invalidation — the whole cache resets.

**Verify → watch the eviction and the staleness trap.** The backend-call counter proves the cache works (it didn't grow past `maxsize`). Now imagine `resolve("a")` returned a version that _changed_ upstream — the cache still serves `a-1.0` until something invalidates it. That gap between "value changed" and "cache evicted" is the staleness bug; a TTL bounds it in time, explicit eviction on write eliminates it.

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"Caching is free speed."|It trades correctness (staleness) and memory (if unbounded) for latency; both must be managed.|
|"The hard part is the lookup."|The hard part is _invalidation_ — knowing when a cached value is wrong.|
|"Bigger cache = better."|Only up to your working set; past that it's wasted memory. Bound it and measure hit rate.|

**Packaging hook.** Dependency-solve results, parsed `meta.yaml`, and metadata fetches are perfect cache targets (your concurrency notes call these out) — but keyed by _content/version_, not by name, so a version bump naturally invalidates the entry. An `lru_cache` keyed on `(pkg, version, platform)` is correct-by-construction; keyed on `pkg` alone it serves stale solves after a bump.

**Hook.** _"Two hard things: naming, and cache invalidation. (And off-by-one errors.)"_

---

## Concept 3 — Queues & backpressure (Q)

**Idea.** A queue decouples **producer speed from consumer speed**. Bound it so that when the consumer falls behind, the queue pushes back on producers (**backpressure**) instead of growing until it exhausts memory.

**Mechanism.**

1. **Decouple.** Producers `put`, consumers `get`; neither waits on the other's exact pace. Smooths bursts.
2. **Bound + backpressure.** A `maxsize` queue _blocks_ (async: `await q.put` suspends; sync: blocks the thread) when full. That block **is** backpressure — it slows producers to the consumer's sustainable rate, or lets you reject/shed load. An **unbounded** queue never pushes back, so a fast producer + slow consumer grows it until OOM (Tier 0's OOM killer).
3. **Load shedding.** When you can't block (e.g. inbound requests), a bounded queue lets you _reject_ excess (429/backoff) — controlled degradation instead of collapse.

### Lab 3 — Bounded queue holds the line under a slow consumer (verified)

```python
# conda-helpers/labs/tier5/backpressure.py
import asyncio
async def main():
    q = asyncio.Queue(maxsize=3)                # bounded
    max_depth = 0
    async def producer():
        nonlocal max_depth
        for i in range(8):
            await q.put(i)                       # SUSPENDS when full -> backpressure
            max_depth = max(max_depth, q.qsize())
        await q.put(None)
    async def consumer():
        while True:
            x = await q.get()
            if x is None: break
            await asyncio.sleep(0.02)             # slow consumer
    await asyncio.gather(producer(), consumer())
    print(f"max queue depth stayed <= maxsize(3): {max_depth}")
asyncio.run(main())
```

**Verified output:**

```
max queue depth stayed <= maxsize(3): 3
```

The producer wanted to enqueue 8 items immediately; the bounded queue held it to a depth of **3**, forcing it to wait for the slow consumer. Memory stayed bounded regardless of the producer/consumer speed gap.

**Verify → prove the leak the bound prevents.** Change `maxsize=3` to `maxsize=0` (unbounded) and print `q.qsize()` — the producer dumps all 8 (then imagine 8 million) before the consumer drains one; depth tracks the _entire_ backlog. On real inputs that's a memory leak with a schedule. The bounded version's depth never exceeds `maxsize`.

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"Bigger buffers fix overload."|They _defer_ collapse; a bounded queue + backpressure _prevents_ it by slowing/shedding.|
|"An unbounded queue is safer (never rejects)."|It's a memory leak on overload — it trades a fast rejection for a slow OOM crash.|
|"Backpressure = dropping data."|It's _pushback_ (slow the producer); shedding is a separate, deliberate choice when you can't slow it.|

**Packaging hook.** A build farm or mass-version-bump runner is producer/consumer: a bounded work queue + a worker pool sized to CPU/memory quota (Tier 0 Concept 2) keeps N builds in flight without OOM-killing the host. Unbounded job submission is the classic "kicked off 500 builds, box died." Bound the queue; size workers to the cgroup.

**Hook.** _"An unbounded queue is a memory leak with a schedule."_

---

## Concept 4 — Distributed fundamentals (D)

**Idea.** Once state spans machines you face consistency models, **CAP**, consensus (Raft), and **partial failure**. The headline: **"exactly-once" delivery is a myth** — you get at-least-once delivery plus idempotent processing (Concept 1).

**Mechanism.**

1. **CAP under partition.** When the network partitions (it will), you can keep serving (Availability) _or_ stay consistent (Consistency) — not both, for that partition. Every distributed store picks a side; know which yours picked.
2. **Partial failure.** Unlike a single process (up or down), a distributed system has parts that are up, down, slow, or _unreachable-but-alive_ simultaneously. "Is that node dead or just slow?" is undecidable in bounded time — the root of most distributed bugs.
3. **The exactly-once myth.** A sender can't know if a lost ACK means "not delivered" or "delivered, ACK lost", so it must retry → at-least-once. The only way to get _effectively_ once is idempotent processing on the receiver. Consensus (Raft) gets nodes to agree on an ordered log despite failures, but even it delivers at-least-once to the application.

### Lab 4 — "Exactly-once" = at-least-once delivery + idempotent processing (verified)

```python
# conda-helpers/labs/tier5/exactly_once.py
processed = set(); applied = []
def deliver_at_least_once(msg_id, payload):
    for _ in range(3):                      # network redelivers (lost ACKs -> retries)
        if msg_id in processed:             # idempotent guard makes redelivery a no-op
            continue
        applied.append(payload); processed.add(msg_id)

deliver_at_least_once("m1", "credit $10")
deliver_at_least_once("m1", "credit $10")   # duplicate delivery of the SAME message
print("applied count:", len(applied), "(expected 1 despite 6 deliveries)")
```

**Verified output:**

```
applied count: 1 (expected 1 despite 6 deliveries)
```

Six delivery attempts of one logical message, **applied once** — purely because processing is idempotent (dedup on `msg_id`). That's the entire "exactly-once" story: you don't achieve it in the network, you achieve it in the _processing_.

**Verify → draw the failure, then break the guard.** Sketch it: node A commits, the ACK to B is lost, B retries. Remove the `if msg_id in processed` guard and re-run — `applied count` jumps to 6. The network gave you duplicates either way; only the idempotent guard made the outcome correct. This is why Concept 1 is the prerequisite for everything distributed.

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"The message was delivered exactly once."|Unreliable networks force at-least-once; you make _processing_ idempotent to get effectively-once.|
|"Under a partition I can have C and A."|CAP: pick one for that partition. Choose deliberately and know your store's choice.|
|"No response means it didn't happen."|It might have happened with a lost ACK; treat the ambiguous case as "maybe", and dedup.|

**Packaging hook.** A distributed build/publish system (many workers, a shared artifact store, a coordinator) is exactly this: workers may redeliver "build done" events after a coordinator restart. Make "record build result" idempotent (keyed on `pkg@version@platform@buildstring`) and a redelivered event is a harmless no-op instead of a duplicate upload or a double-counted metric.

**Hook.** _"Exactly-once = at-least-once + idempotency. The network can't promise once; your processing can."_

---

## Concept 5 — Database internals (D)

**Idea.** Know how the box works: a **B-tree index** turns O(n) scans into O(log n) seeks; the **query planner** decides scan vs seek; **transactions + isolation levels** trade concurrency for anomaly protection; the **write-ahead log (WAL)** writes intent before data so a crash can recover.

**Mechanism.**

1. **Index = sorted structure.** A B-tree keeps keys sorted so a lookup is a few log-n hops instead of scanning every row. But it _costs_ write time (every insert updates the index) and space, and the planner will _ignore_ it when it doesn't match the query's column/predicate.
2. **Query planner.** For each query it estimates the cheapest access path (full scan vs index seek) from table statistics. `EXPLAIN` shows the choice — the single most useful DB debugging tool.
3. **WAL + transactions.** The WAL appends "here's what I'm about to change" _before_ mutating the data pages, so a crash mid-write is recoverable by replaying the log. Isolation levels (read-committed → serializable) decide which concurrency anomalies (dirty/non-repeatable/phantom reads) are possible — more isolation, less concurrency.

### Lab 5 — Watch the planner switch from scan to seek (verified, stdlib sqlite3)

```python
# conda-helpers/labs/tier5/db_explain.py
import sqlite3
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE pkgs(id INTEGER PRIMARY KEY, name TEXT, downloads INT)")
db.executemany("INSERT INTO pkgs(name,downloads) VALUES(?,?)",
               [(f"pkg{i}", i % 1000) for i in range(50000)])
def plan(sql): return "\n".join(f"   {r[-1]}" for r in db.execute("EXPLAIN QUERY PLAN " + sql))

print("BEFORE index:", plan("SELECT * FROM pkgs WHERE name='pkg42'"), sep="\n")
db.execute("CREATE INDEX idx_name ON pkgs(name)")
print("AFTER  index:", plan("SELECT * FROM pkgs WHERE name='pkg42'"), sep="\n")
print("WRONG column (filter downloads, only name indexed):",
      plan("SELECT * FROM pkgs WHERE downloads=42"), sep="\n")
```

**Verified output:**

```
BEFORE index:
   SCAN pkgs                                   ← reads all 50,000 rows
AFTER  index:
   SEARCH pkgs USING INDEX idx_name (name=?)   ← O(log n) seek
WRONG column (filter downloads, only name indexed):
   SCAN pkgs                                   ← index on 'name' is useless here
```

Creating `idx_name` flipped the same query from `SCAN` (full table) to `SEARCH … USING INDEX` (seek). But an index only helps when it _matches the query_: filtering on `downloads` with only `name` indexed falls back to a full scan — the index is dead weight for that query (and it still slows every write).

**Verify → read the plan on your real queries.** Run `EXPLAIN` (sqlite: `EXPLAIN QUERY PLAN`; Postgres: `EXPLAIN ANALYZE`) on any slow query. `SCAN`/`Seq Scan` on a big table with a selective filter = a missing index. But confirm the index _helps_ before adding it: a leading wildcard (`LIKE '%foo'`), a function on the column, or a low-selectivity filter can leave the planner scanning anyway. (WAL mode, for crash recovery, is one pragma: `PRAGMA journal_mode=WAL` — verified returns `wal`.)

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"An index always helps."|It costs write time + space, and the planner ignores it when it doesn't match the column/predicate (verified: `downloads` filter still scanned).|
|"`EXPLAIN` is for DBAs."|It's your first move on any slow query — it shows scan vs seek directly.|
|"More isolation is always safer."|Higher isolation reduces concurrency; pick the lowest level that rules out the anomalies you actually care about.|

**Packaging hook.** A package/metadata store (the conda index, a CVE database, a build-results table) lives or dies on the right indexes. `EXPLAIN` on the hot lookups — "resolve by name", "find all feedstocks with dep X" — tells you whether you're seeking or scanning millions of rows. Add the index the planner wants, and _only_ that one (every extra index taxes writes).

**Hook.** _"Index = the book's index; WAL = write the plan before you do it. `EXPLAIN` tells you which one the DB actually used."_

---

## Deliberate-practice lab — "make a pipeline retry-safe" (90 min)

**Applied Methodology #7 (Project-Based) + Build-Break-Fix.** Take a small producer→consumer script and add, in order:

1. **A bounded queue** (`asyncio.Queue(maxsize=N)`) — confirm depth never exceeds `N` under a slow consumer (Lab 3 pattern).
2. **An idempotency key** so re-processing a message is a no-op (Lab 1/4 pattern) — break the guard and watch duplicates apply, then restore it.
3. **A timeout + bounded retry** around the side effect (reuse Tier 3's verified-behavior mindset: assert the retry count and that a duplicate doesn't double-apply).
4. **`EXPLAIN`** one real query and add the index it wants — confirm `SCAN` → `SEARCH`.

**Self-check:** state cold what backpressure _is_, and reduce "exactly-once" to two words (_at-least-once + idempotency_).

---

## Flashcard deck (import as `Q; A`, spaced repetition)

```
Idempotency definition?; Retrying an op yields the same result as applying it once.
How to make an op idempotent?; Attach a key; record seen-key -> result durably; return it on retry.
Why must the idempotency key be durable?; An in-memory set vanishes on restart and isn't shared across replicas.
Hardest part of caching?; Invalidation (staleness), not lookup.
Why bound a cache (lru_cache maxsize)?; Unbounded cache grows until OOM; bound it and evict LRU.
Staleness bug is really a?; Correctness bug -- serving data that changed upstream.
Why bound a queue?; Backpressure; unbounded = memory leak on overload.
What did the backpressure lab show?; maxsize=3 held producer to depth 3 despite a slow consumer.
CAP under partition?; Choose availability OR consistency for that partition, not both.
Partial failure is hard because?; "Dead or just slow?" is undecidable in bounded time.
Exactly-once really means?; At-least-once delivery + idempotent processing.
What did the exactly-once lab show?; 6 deliveries of one message applied once via a dedup guard.
What does a B-tree index give?; O(log n) seek instead of O(n) scan -- at write+space cost.
EXPLAIN shows?; Scan vs seek -- the planner's chosen access path.
When does an index NOT help?; Wrong column/predicate, leading wildcard, low selectivity (verified: downloads filter still SCAN).
What does a WAL do?; Writes intent before data so a crash can recover.
Isolation level trade-off?; More isolation rules out more anomalies but reduces concurrency.
```

---

## Self-check questions

1. Why is idempotency the prerequisite for safe retries?
2. What's the genuinely hard part of caching?
3. What does backpressure prevent?
4. Why is "exactly-once delivery" a myth, and what do you do instead?
5. Name two costs of adding an index, and one case where it doesn't help.
6. You added an index and the query is still slow. First thing to check?

**Answers.**

1. Retries are inevitable (lost ACKs, timeouts, restarts); without idempotency each retry re-applies the side effect — verified: 3 calls → 3 charges without the guard.
2. Invalidation — keeping cached data fresh/correct; a stale hit is a correctness bug, not just a perf detail.
3. Memory exhaustion and cascading collapse under overload; it slows/sheds producers instead of growing unboundedly (verified: depth capped at `maxsize`).
4. Unreliable networks force at-least-once delivery; you make _processing_ idempotent so duplicates are no-ops (verified: 6 deliveries → 1 apply).
5. Slower writes and extra storage (every insert updates the index); it doesn't help on the wrong column/predicate, a leading-wildcard `LIKE`, or a low-selectivity filter — verified: filtering `downloads` with only `name` indexed still `SCAN`s.
6. Run `EXPLAIN` — confirm the planner actually _uses_ the index (it may be scanning due to predicate shape, statistics, or selectivity), rather than assuming the index applies.

---

## References

Kleppmann, _Designing Data-Intensive Applications_ (DDIA) — the core text · Petrov, _Database Internals_ · Postgres `EXPLAIN`/`EXPLAIN ANALYZE` docs · the Raft paper + raft.github.io visualization · Python docs: `asyncio.Queue`, `functools.lru_cache`, `sqlite3`.

## Connections

Rests on **Tier 0** (concurrency → queues/races; networking → partial failure) and reuses **Tier 3** (bounded retries/timeouts as _verified_ behavior; idempotency as a property test). Feeds **Tier 6** (RAG vector stores and agent state are data systems with the same idempotency/caching/consistency concerns). Idempotency also underpins **Tier 4** (content-addressed artifacts) and **Tier 2** (reproducible = idempotent build).

---

- **Lesson →** Design for retries, partial failure, and bounded resources _first_: correctness under scale is a property you architect, not a patch you apply after the ledger is corrupt. This is the judgment layer — an AI writes the loop, but deciding it must be idempotent and bounded is your call and hard to reverse.
- **For future →** Every new side-effecting endpoint gets an idempotency key and a bounded retry on day one; every queue gets a `maxsize`; every cache gets a bound + an invalidation rule; every hot query gets an `EXPLAIN`.
- **Automate it →** `conda-helpers/data/explain_check.py` — run `EXPLAIN` on a tracked set of queries in CI and fail on any _new_ full-table scan (regression gate for the DB, mirroring Tier 3's gates). Add `conda-helpers/data/idempotency_probe.py` — a test helper that calls a side-effecting function twice with the same key and asserts the effect ran once.
- **Watch out for →** unbounded queues and caches (memory leaks with a schedule); assuming "exactly-once"; adding indexes without `EXPLAIN` (write tax for no gain); and in-memory idempotency keys that don't survive a restart.
- **Post-mortem →** For each data-corruption or overload incident, name the one missing control: the absent idempotency key, the unbounded buffer, or the missing/misapplied index. File it as a checklist item so the next design starts with it.

**Docs →** Store this as `conda-helpers/docs/learning/python-swe/06-tier5-systems-design-data.md`, with runnable labs in `conda-helpers/labs/tier5/` (`idempotency.py`, `caching.py`, `backpressure.py`, `exactly_once.py`, `db_explain.py`) — all run install-free on the stdlib.

**Utility improvement →** Add `conda-helpers/data/explain_check.py` (Concept 5, highest leverage): given a list of `(name, sql)` pairs and a DB connection, it runs `EXPLAIN QUERY PLAN` (sqlite) / `EXPLAIN` (Postgres) on each and asserts none contain a `SCAN`/`Seq Scan` on a table above a row threshold — failing CI when a schema/query change silently reintroduces a full scan. Pair it with a tiny `idempotency_probe.py` that double-invokes a keyed operation and asserts single application. Both are single-purpose, stdlib-first, and callable from any repo's test suite.

Next: `07-tier6-ai-literacy.md`.
