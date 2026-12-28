---
type: Reference
title: 'Senior Dev Playbook: Python, Software Engineering, Security, Refactoring'
description: A Diátaxis-style reference + explanation playbook for intermediate-to-senior Python developers. Each entry is an atomic concept you can consult in isolation, cross-linked to relate.
tags:
- tqr
- coding
- python
- roadmaps
- playbook
- software-engineering
- security
- refactoring
- reference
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
id: playbook-index
---

# Senior Dev Playbook

A Diátaxis-style **reference + explanation** playbook for intermediate-to-senior Python developers. Each entry is an atomic concept you can consult in isolation, cross-linked to related ideas across four domains.

## Domains

| Domain | Entries | Focus |
|---|---|---|
| [Python Development](../ai-engineering/_index.md) | 5 | Idioms, data model, typing, concurrency, tooling |
| [Software Engineering](../ai-engineering/_index.md) | 5 | SOLID, design patterns, architecture, DDD |
| [Security Engineering](../ai-engineering/_index.md) | 5 | OWASP Top 10, CWE, supply chain, hardening |
| [Refactoring & Code Quality](../ai-engineering/_index.md) | 5 | Smells, refactorings, complexity, legacy work |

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
