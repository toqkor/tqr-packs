---
type: Reference
title: 'Senior Dev Playbook: Python, Systems, Security & AI Engineering (18-Track Corpus)'
description: Unified 18-track Diátaxis Python engineering playbook covering fundamentals, security, systems design, Rust interop, AI engineering, and CondaGraph capstone.
tags:
- tqr
- coding
- python
- playbook
- reference
status: stable
generated:
  by: process:tqr-import-pipeline
  at: '2026-11-14T21:20:00Z'
verified:
- by: human:maintainer
  at: '2026-11-14T21:20:00Z'
stale_after: '2027-05-14'
ccm_layer: L2
tqr_version: 2026.11.13
---

# Senior Dev Playbook

A Diátaxis-style **reference + explanation** playbook for intermediate-to-senior Python developers. Each entry is an atomic concept you can consult in isolation, cross-linked to related ideas across four domains.

## Domains

| Domain | Entries | Focus |
|---|---|---|
| [Python Development](./python-development/_index.md) | 5 | Idioms, data model, typing, concurrency, tooling |
| [Software Engineering](./software-engineering/_index.md) | 5 | SOLID, design patterns, architecture, DDD |
| [Security Engineering](./security-engineering/_index.md) | 5 | OWASP Top 10, CWE, supply chain, hardening |
| [Refactoring & Code Quality](./refactoring-code-quality/_index.md) | 5 | Smells, refactorings, complexity, legacy work |

## Expanded 17-Track Corpus (`2026.11.14`)

| Subtopic Track | Index | Coverage |
| :--- | :--- | :--- |
| **Python Development** | [python-development/_index.md](./python-development/_index.md) | Core idioms, async, dataclasses/Pydantic, gradual typing |
| **Software Engineering** | [software-engineering/_index.md](./software-engineering/_index.md) | SOLID, Hexagonal, Repository, Strategy, DI |
| **Security Engineering** | [security-engineering/_index.md](./security-engineering/_index.md) | OWASP, CWE, Tier 4 AppSec, PEP 740 Supply Chain (8 guides) |
| **Refactoring & Quality** | [refactoring-code-quality/_index.md](./refactoring-code-quality/_index.md) | Characterization tests, complexity, AST refactoring |
| **Roadmaps (2026)** | [roadmaps/_index.md](./roadmaps/_index.md) | Modern & Must-Have Python Roadmaps, Phases 1–4 |
| **Fundamentals (Tier 0–1)** | [fundamentals/_index.md](./fundamentals/_index.md) | Execution model, Tier 0/0.1/0.2/1 deep Python |
| **Async & Web** | [async-and-web/_index.md](./async-and-web/_index.md) | Production FastAPI + Pydantic v2 architecture |
| **Testing & Verification** | [testing-and-verification/_index.md](./testing-and-verification/_index.md) | Testing pyramid, Tier 3 verification & debugging |
| **Performance** | [performance/_index.md](./performance/_index.md) | Profiling, memory optimization, fast paths |
| **Systems & Data** | [systems-and-data/_index.md](./systems-and-data/_index.md) | DDIA notes, AWS primitives, DB patterns, Local-First CRDTs |
| **Architecture & Patterns** | [architecture-and-patterns/_index.md](./architecture-and-patterns/_index.md) | Pythonic GoF patterns, ADR templates |
| **Tooling & Versions** | [tooling-and-versions/_index.md](./tooling-and-versions/_index.md) | Python 3.14–3.15 features, uv/ruff/mypy, CI/CD |
| **Rust Interop** | [rust-interop/_index.md](./rust-interop/_index.md) | PyO3, maturin, native moat builds |
| **AI Engineering** | [ai-engineering/_index.md](./ai-engineering/_index.md) | Tier 6 AI literacy, AI engineering playbook, formal verification |
| **Packaging** | [packaging/_index.md](./packaging/_index.md) | Python/Conda Package Builder Competencies |
| **Staff & leadership Ref** | [staff-and-leadership/_index.md](./staff-and-leadership/_index.md) | Staff Engineer technical resources |
| **Masterpiece Project** | [masterpiece-project/_index.md](./masterpiece-project/_index.md) | CondaGraph Phases 1–6 complete engineering walkthrough |
| **Reference Notes** | [reference-notes/_index.md](./reference-notes/_index.md) | Consolidated 2026 Python research synthesis |
| **Idiomatic Mastery** | [idiomatic-mastery/_index.md](./idiomatic-mastery/_index.md) | Descriptors, `__init_subclass__`, `match`/`case`, `TaskGroup`, Sans-I/O, NumPy/Polars idioms |

## Entry schema

Every entry follows this exact shape:

1. **YAML front-matter** — `id`, `title`, `domain`, `tags`, `difficulty`, `bloom_levels`, `related`, `standards_refs`
2. **TL;DR** — 3-sentence fast-scan summary
3. **Problem / Symptom / Diagnosis** — why this concept exists
4. **ELI10** — plain-language explanation (Feynman check)
5. **Metaphor / Analogy** — one concrete real-world comparison
6. **Why / When / How** — the reference triad, including "when NOT to use"
7. **Anti-pattern vs. Pattern** — side-by-side Python 3.11+ code
8. **Trade-offs & Alternatives** — decision table
9. **Common Pitfalls** — explicit failure modes
10. **Verification / Testing** — how to prove it works (pytest sketch)
11. **Prevention / Mitigation / Remediation** — numbered steps
12. **Tools & Automation** — ruff, mypy, bandit, etc.
13. **Standards & References** — PEPs, CWE, OWASP, NIST, books
14. **Related Concepts** — cross-links (Zettelkasten-style)
15. **Checklist** — copy into PRs or threat models
16. **Senior move** — tacit expert insight

## Conventions

- **Admonitions** — GitHub alerts (`> [!NOTE]`, `> [!WARNING]`, `> [!TIP]`) for MkDocs/Obsidian/Docusaurus portability
- **Code blocks** — language-tagged, first line is a `# filename:` comment
- **Cross-links** — Obsidian-style `[[topic-id]]` and portable `[title](./topic-id.md)`
- **Citations** — only verified PEP / CWE / CVE / OWASP / NIST identifiers; `(verify)` on anything uncertain

## How to use

1. **Browse by domain** — start with a domain `_index.md` for the full topic list.
2. **Search by standard** — looking up CWE-89 or PEP 343? Use your editor's file search across front-matter.
3. **PR reviews** — copy a "Checklist" section into your PR template.
4. **Threat modeling** — the security entries' checklists double as STRIDE prompts.
5. **Onboarding** — work through one domain's `_index.md` reading order with a new hire.

## Rendering

- **MkDocs Material** — `mkdocs.yml` is included; run `mkdocs serve`.
- **Obsidian** — open this folder as a vault; `related` creates the graph view.
- **Docusaurus** — YAML front-matter and relative links work as-is.

## Extending

To add a topic, invoke the master prompt from the companion research report with:
- `DOMAIN` = one of the four above
- `TOPIC` = a single atomic concept (if it feels like two, split it)

Place the output in the matching domain folder and add a row to that domain's `_index.md`.
