---
type: Reference
title: 'DDIA 2nd Edition: Reading Notes Mapped to the Conda Dependency Graph Service'
description: Why → DDIA is the highest-ROI book in the 12-month plan. The 2nd ed (2026) supersedes the 1st as canonical with three new/revised chapters. Don't read it abstractly — map every cha.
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

# DDIA 2nd Edition: Reading Notes Mapped to the Conda Dependency Graph Service

> **Book:** *Designing Data-Intensive Applications, 2nd Edition* — Martin Kleppmann + Chris Riccomini, O'Reilly 2026 | ISBN 978-1-098-11906-5

**Why →** DDIA is the highest-ROI book in the 12-month plan. The 2nd ed (2026) supersedes the 1st as canonical with three new/revised chapters. Don't read it abstractly — map every chapter to the pet project. The mapping is the learning.

---

## How to read

1. **One chapter per week.** No more.
2. **First pass: no notes.** Just read.
3. **When something clicks: one paragraph in your own words** to `docs/reflections/YYYY-MM-ddia-chN.md`.
4. **Then: apply to the pet project.** Per the mapping below.

---

## Chapter-by-chapter mapping

### Part I: Foundations

#### Ch. 1 — Trade-offs in Data Systems Architecture *(new in 2nd ed)*

**Themes:** What "data system" actually means. Operational vs analytical. Cloud vs self-hosted trade-offs.

**Pet-project apply:** Write the **one-paragraph trade-off summary** for the conda graph service. Why DynamoDB + Lambda vs RDS + ECS vs Neo4j + EKS? Each trade-off goes into an ADR.

---

#### Ch. 2 — Defining Nonfunctional Requirements *(new in 2nd ed)*

**Themes:** Reliability, scalability, maintainability — but now with explicit SLO/SLI vocabulary.

**Pet-project apply:** Define the conda graph service's NFRs:
- **Reliability:** what's the SLO for "graph query returns correct transitive closure"?
- **Scalability:** what's the largest graph (nodes × edges) it must handle?
- **Maintainability:** can a single engineer (you) onboard a new contributor in <1 day?

Result: `pet-project/docs/specs/nfrs.md`.

---

#### Ch. 3 — Data Models and Query Languages

**Themes:** Relational vs document vs graph models. SQL vs MapReduce vs Cypher.

**Pet-project apply:** The conda dep graph is **literally a graph data model**. Compare:
- **DynamoDB adjacency list** (what you'll build)
- **PostgreSQL with recursive CTEs**
- **Neo4j/Memgraph**

Result: ADR `pet-project/docs/adr/0003-graph-storage-choice.md`.

---

#### Ch. 4 — Storage and Retrieval

**Themes:** Log-structured (LSM) vs page-oriented (B-tree). Indexing. Column-oriented stores.

**Pet-project apply:** Why is DynamoDB an LSM-tree store, and what does that mean for your write patterns when ingesting 100k feedstock updates? When does S3 + Parquet beat DynamoDB for the historical query "all graphs at version X"?

---

#### Ch. 5 — Encoding and Evolution

**Themes:** JSON / Avro / Protobuf / Thrift. Schema evolution. Forward and backward compatibility.

**Pet-project apply:** Your SNS messages — what encoding? **Pydantic JSON Schema** for the contract; versioned. When you add a new field, can old consumers still parse? Forward-compat = old code reading new data; backward-compat = new code reading old data. Both required for rolling deploys.

---

### Part II: Distributed Data

#### Ch. 6 — Replication

**Themes:** Single-leader, multi-leader, leaderless. Sync vs async. Read-after-write consistency.

**Pet-project apply:** DynamoDB global tables (multi-leader) — what conflict-resolution semantics do you get? When does it matter for the graph service? (Answer: probably never, but you should know why.)

---

#### Ch. 7 — Partitioning

**Themes:** Partitioning by key range vs hash. Hot keys. Secondary indexes.

**Pet-project apply:** Your DDB partition key — `PK = "PKG#{name}"` or `PK = "PKG#{name}#{version}"`? What's the cardinality? Are there hot partitions when one mega-popular package (e.g., `numpy`) gets all the queries? GSIs for reverse-dep lookups.

Result: ADR `pet-project/docs/adr/0005-ddb-partition-design.md`.

---

#### Ch. 8 — Transactions

**Themes:** ACID semantics. Read committed, snapshot isolation, serializability. Multi-object transactions.

**Pet-project apply:** DynamoDB's `TransactWriteItems` — when do you need it? Writing both the forward edge `(A → B)` and the reverse edge `(B ← A)` atomically. The cost is 2× the write capacity but the alternative (eventual consistency) breaks reverse-dep queries.

---

#### Ch. 9 — The Trouble with Distributed Systems *(revised in 2nd ed)*

**Themes:** Network failures, clock skew, process pauses, knowledge / truth / lies. Byzantine faults.

**Pet-project apply:** This is **chaos day** material. Test:
1. Lambda killed mid-`TransactWriteItems`.
2. SQS message visibility timeout vs Lambda execution time mismatch.
3. SNS delivers same message twice.

Each test becomes a paragraph in `pet-project/docs/chaos-day-1.md`.

---

#### Ch. 10 — Consistency and Consensus

**Themes:** Linearizability, total order broadcast, leader election, distributed transactions, FLP impossibility.

**Pet-project apply:** Your Phase 2 leader-election-via-DynamoDB primitive — what consistency does it actually give you? (Spoiler: not linearizable across regions, but good enough for periodic graph rebuilds.) When does your service need a real consensus protocol (Raft via etcd)? Almost never.

---

### Part III: Derived Data

#### Ch. 11 — Batch Processing

**Themes:** MapReduce, dataflow engines, joins in batch, materialized views.

**Pet-project apply:** Periodic full graph rebuild — batch job pulling all feedstock metadata, running Kahn's topological sort, writing back to DDB. AWS Batch vs Lambda vs Glue?

---

#### Ch. 12 — Stream Processing

**Themes:** Event streams, change data capture, stream-stream joins, stream processing frameworks, fault tolerance.

**Pet-project apply:** DynamoDB Streams → Lambda for change capture. SNS topic for feedstock-changed events. Stream-stream joins (graph delta + CVE feed)? Probably not for the pet project, but think through it.

---

#### Ch. 13 — The Future of Data Systems

**Themes:** Data integration, unbundling databases, end-to-end ownership, ethics.

**Pet-project apply:** Where does the conda graph service fit in the larger data-integration story at Anaconda? Could it become the canonical source of "what depends on what" — and what responsibilities come with that?

---

## Companion reading

- **Kleppmann's Cambridge research direction (2026):** local-first software + formal verification with AI assistance. Speculative but provocative. https://martin.kleppmann.com/2025/12/08/ai-formal-verification.html
- **Pragmatic Engineer interview Feb 2026:** https://newsletter.pragmaticengineer.com/p/designing-data-intensive-applications

---

## Closing sections

**Lesson →** Reading DDIA without applying it is the trap. Every chapter has a paragraph-of-application waiting in the pet project. If you can't find it, you didn't understand the chapter.

**For future →** After year 1, re-read the three new/revised chapters (1, 2, 9). They become more useful as your context grows.

**Automate it →** `conda-helpers/learning/ddia_progress.py` — Typer CLI tracking chapter completion + reflection paragraph existence; nags if reflection is missing.

**Watch out for →**
1. Taking notes on the first read. Don't.
2. Treating each chapter as a self-test. It's a vocabulary builder, not an exam.
3. Skipping the new chapters (1, 2, 9) because "I already read DDIA." 2nd ed changes matter.

**Post-mortem →** At end of Phase 2 (when you'll have finished ~Ch. 9), do a halftime review: which chapters landed, which didn't? The didn't-land ones get re-read in Phase 3.

**Utility improvement →** `conda-helpers/learning/ddia_progress.py` (tracker) and `conda-helpers/learning/reflection_lint.py` (warns when reflection file is too short or missing).

**Docs →** This reading-notes doc lives at `~/leadership/docs/reference/10-ddia-reading-notes.md`.
