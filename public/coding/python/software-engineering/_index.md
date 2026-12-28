---
type: Reference
id: software-engineering-index
title: "Software Engineering"
domain: "Software Engineering"
tags: [solid, design-patterns, architecture, ddd, clean-code]
generated: { by: "process:tqr-consolidation", at: "2026-09-06T08:48:00Z" }
---

# Software Engineering

Principles, patterns, and architectures — language-agnostic but demonstrated in Python.

## Entries

| ID | Title | Difficulty | Canonical source |
|---|---|---|---|
| [single-responsibility](./single-responsibility.md) | Single Responsibility Principle (SRP) | intermediate | Martin, *Clean Architecture* |
| [dependency-injection](./dependency-injection.md) | Dependency injection in Python | intermediate | Fowler, IoC |
| [hexagonal-architecture](./hexagonal-architecture.md) | Hexagonal (Ports & Adapters) architecture | advanced | Cockburn; Percival & Gregory |
| [repository-pattern](./repository-pattern.md) | Repository pattern | advanced | Fowler, *PoEAA*; DDD |
| [strategy-pattern](./strategy-pattern.md) | Strategy pattern (Pythonic) | intermediate | GoF |

## Suggested reading order

1. `single-responsibility` — the foundational design constraint
2. `dependency-injection` — the mechanism that makes SRP testable
3. `strategy-pattern` — a concrete application of DI + SRP
4. `repository-pattern` — abstracting persistence
5. `hexagonal-architecture` — the whole picture

## Canonical sources

- *Architecture Patterns with Python* — Percival & Gregory (free at cosmicpython.com)
- *Clean Architecture* — Robert C. Martin
- *Design Patterns* — Gamma, Helm, Johnson, Vlissides (the GoF)
- *Patterns of Enterprise Application Architecture* — Martin Fowler
- [*The Twelve-Factor App*](https://12factor.net/)
