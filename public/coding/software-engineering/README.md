---
type: Reference
title: Software Engineering & Architecture Craft
description: Authoritative engineering reference covering design philosophy, SOLID & connascence, distributed resilience, and API architecture.
tags: [software-engineering, architecture, design-philosophy, distributed-systems, api]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T21:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
ccm_layer: L2
tqr_version: "2026.11.29"
---

# Software Engineering & Architecture Craft

Most production outages and multi-quarter rewrites do not stem from missing algorithms; they stem from shallow module boundaries, unrepresented illegal states, unmitigated tail-latency amplification, and breaking wire contracts. This corpus distills first-principles software engineering into runnable Python 3.11+ patterns, decision tables, and explicit anti-patterns.

## Corpus Map

| Guide | Core Focus | Primary Problem Solved |
| :--- | :--- | :--- |
| `01-software-design-philosophy.md` | Ousterhout, Brooks, Kernighan & Pike, Hunt/Thomas, Beck, Feathers | Shallow modules, accidental complexity, untestable legacy seams |
| `02-solid-connascence-and-domain-modeling.md` | SOLID, Connascence ladder, Parse Don't Validate, ADTs | Shotgun surgery, primitive obsession, invalid state transitions |
| `03-distributed-systems-and-resilience.md` | PACELC, Raft/fencing, HLC, Outbox, Saga, Release It! | Split-brain writes, retry storms, cascading timeouts |
| `04-api-and-system-architecture-patterns.md` | RFC 9457, keyset pagination, ETag, idempotency, expand-contract, C4/ADR | Duplicate charges, offset drift, zero-downtime schema lockups |
| `05-engineering-methodologies-and-contracts.md` | Meyer DbC, SWEBOK 15 KAs, TDD/Property/Fuzz/Formal, Tracer Bullets, Strangler Fig, ADR/RFC | Implicit contract bugs, big-bang rewrite failure, unrecorded architecture |

## Companion Corpus

* **Idiomatic Python Mastery:** `python/idiomatic-mastery/_index.md`
* **Operational Skill:** `skills/software-architecture-craft/SKILL.md`
* **Domain Router:** `domains/coding/ccm/README.md`
