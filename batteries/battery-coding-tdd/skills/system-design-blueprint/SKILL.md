---
type: Skill
name: system-design-blueprint
title: "System Design Blueprint"
description: "Design distributed systems, storage engines, APIs, and modular architectures using tqr_decision_crucible, tqr_engineering_advisor, tqr_cs_se_lexicon, and coding/software-engineering patterns."
status: draft
tags: [tqr, skill, battery-coding-tdd]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# System Design Blueprint Skill

Distributed systems fail at boundaries: network partitions, partial writes, unbounded queues, and leaky domain couplings. Use this skill to produce falsifiable architecture blueprints grounded in first-principles trade-offs, canonical software engineering patterns, and verified reference implementations.

## Quick Execution (CLI, Python SDK, MCP)

- **CLI**:
  ```bash
  tqr advise --topic "transactional outbox and idempotency" --json
  tqr battery run decision-crucible --question "Kafka vs Postgres SKIP LOCKED outbox" --json
  tqr battery run publishing-craft --file architecture_blueprint.md --profile oreilly
  ```
- **Python SDK (`tqr`)**:
  ```python
  from tqr import TQRClient

  client = TQRClient()
  crucible = client.batteries.run(
      "decision-crucible",
      question="Partitioning strategy for multi-tenant event log",
  )
  advisor = client.batteries.run(
      "engineering-advisor",
      topic="hexagonal outbox engine",
  )
  ```
- **MCP Tools**:
  - `tqr_decision_crucible` — stress-test architectural options across failure modes, operational cost, and reversibility.
  - `tqr_engineering_advisor` — pull grounded distributed-systems and API patterns.
  - `tqr_cs_se_lexicon` — lock canonical terminology (e.g., *connascence*, *linearizability*, *backpressure*) in EN/UK.

---

## 6-Phase Architecture Blueprint Workflow

1. **Frame the Load, Consistency, and Failure Envelope**:
   - Quantify read/write ratio, p99 latency budget, durability RPO/RTO, and failure domains before choosing components.
   - Read `domains/coding/software-engineering/01-software-design-philosophy.md` for complexity and coupling boundaries.
2. **Run the Decision Crucible**:
   - Invoke `tqr_decision_crucible` on every non-trivial fork (e.g., push vs. pull queues, synchronous RPC vs. async outbox, single-region ACID vs. partitioned log).
   - Record rejected alternatives and the exact threshold that would trigger a revisit.
3. **Model Domain Boundaries & Connascence**:
   - Apply hexagonal (ports-and-adapters) separation and minimize connascence across module boundaries per `domains/coding/software-engineering/02-solid-connascence-and-domain-modeling.md`.
   - Inspect `domains/coding/examples/hexagonal_outbox_engine/` as the reference layout for domain core, port interfaces, and transactional outbox adapters.
4. **Design Resilience, Backpressure & Storage Mechanics**:
   - Specify bounded queues, idempotency keys, fencing tokens, circuit breakers, and retry budgets using `domains/coding/software-engineering/03-distributed-systems-and-resilience.md`.
   - Define storage engine access paths (append-only WAL, B-tree/LSM trade-offs, index selectivity, compaction impact).
5. **Specify API Contracts & Evolution**:
   - Lock request/response schemas, pagination, error envelopes, versioning, and backward-compatibility rules per `domains/coding/software-engineering/04-api-and-system-architecture-patterns.md`.
6. **Emit the 5-Layer Rationale & Verify**:
   - Document key decisions using Gate 0 Rule 32 (CS/OS fundamentals -> threat/failure mode -> trade-off -> runtime/stdlib -> SDK/edge cases).
   - Audit prose clarity with `tqr battery run publishing-craft --profile oreilly`.

## When NOT to Use

- Do not design distributed consensus, message brokers, or microservices when a single-node modular monolith with SQLite/Postgres satisfies throughput and availability targets.
- Do not skip `tqr_decision_crucible` when proposing irreversible schema or wire-protocol changes.

## Canonical References

- **Software Engineering Corpus**: `domains/coding/software-engineering/README.md`
- **Reference Implementation**: `domains/coding/examples/hexagonal_outbox_engine/`
- **Proposal Rationale Standard**: `okf/standards/proposal-rationale.md`
