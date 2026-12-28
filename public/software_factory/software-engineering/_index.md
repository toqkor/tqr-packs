---
type: Reference
title: Software Engineering Index
description: L2 JIT index for software design philosophy, domain modeling, distributed resilience, and API architecture.
tags: [software-engineering, index, ccm, architecture]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T21:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
ccm_layer: L2
tqr_version: "2026.11.29"
---

# Software Engineering — L2 JIT Index

Use this index to jump directly to the architectural pattern or engineering discipline required for the current task.

| Topic / Symptom | Target Document | Key Concepts |
| :--- | :--- | :--- |
| Module bloat, pass-through wrappers, legacy testability | `01-software-design-philosophy.md` | Deep modules, information hiding, defining errors out of existence, Brooks complexity, orthogonality, tracer bullets, Law of Demeter, Tidy First, Feathers seams |
| Fragile inheritance, implicit coupling, unvalidated dicts | `02-solid-connascence-and-domain-modeling.md` | OCP, LSP variance, ISP, DIP, Connascence refactoring ladder, Parse Don't Validate, Algebraic Domain Modeling |
| Retry storms, split-brain locks, dual-write bugs | `03-distributed-systems-and-resilience.md` | PACELC, Raft & fencing tokens, HLC/Lamport clocks, Transactional Outbox + CDC, Saga orchestration vs choreography, consistent hashing, circuit breakers, bulkheads, full-jitter backoff, load shedding, GCRA, tail-latency amplification |
| Breaking APIs, duplicate POSTs, slow `OFFSET` queries | `04-api-and-system-architecture-patterns.md` | RFC 9110/9457 Problem Details, cursor/keyset pagination, ETag `If-Match`, idempotency keys, expand-and-contract migrations, C4 + ADR |
| Implicit contracts, big-bang rewrites, missing verification rigor | `05-engineering-methodologies-and-contracts.md` | Design by Contract (pre/post/invariants), SWEBOK 15 KAs, TDD/Property/Fuzz/Formal matrix, Tracer Bullets vs Prototypes, Strangler Fig, ADR/RFC lifecycle |
