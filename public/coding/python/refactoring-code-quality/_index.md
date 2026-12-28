---
type: Reference
id: refactoring-code-quality-index
title: "Refactoring & Code Quality"
domain: "Refactoring & Code Quality"
tags: [refactoring, code-smells, complexity, legacy-code, fowler]
generated: { by: "process:tqr-consolidation", at: "2026-09-06T08:48:00Z" }
---

# Refactoring & Code Quality

Behavior-preserving change. Smells, refactorings, complexity metrics, and how to work safely with code that has no tests.

## Entries

| ID | Title | Difficulty | Canonical source |
|---|---|---|---|
| [extract-function](./extract-function.md) | Extract Function | intermediate | Fowler, *Refactoring* 2e Ch. 6 |
| [long-method-smell](./long-method-smell.md) | Long Method (smell) | intermediate | Refactoring.Guru — Bloaters |
| [replace-conditional-with-polymorphism](./replace-conditional-with-polymorphism.md) | Replace Conditional with Polymorphism | advanced | Fowler 2e Ch. 10 |
| [cognitive-complexity](./cognitive-complexity.md) | Cognitive complexity (vs cyclomatic) | intermediate | SonarSource white paper |
| [characterization-tests](./characterization-tests.md) | Characterization tests for legacy code | advanced | Feathers, *Working Effectively with Legacy Code* |

## Suggested reading order

1. `cognitive-complexity` — measure before you change
2. `long-method-smell` — the most common starting symptom
3. `extract-function` — the workhorse refactoring
4. `replace-conditional-with-polymorphism` — when conditionals dominate
5. `characterization-tests` — how to refactor without tests

## Canonical sources

- *Refactoring: Improving the Design of Existing Code* 2e — Martin Fowler (2018)
- *Working Effectively with Legacy Code* — Michael Feathers (2004)
- [Refactoring.Guru catalog](https://refactoring.guru/refactoring/catalog) — smells & refactorings
- [SonarSource — Cognitive Complexity](https://www.sonarsource.com/resources/cognitive-complexity/)
- *Clean Code* — Robert C. Martin
