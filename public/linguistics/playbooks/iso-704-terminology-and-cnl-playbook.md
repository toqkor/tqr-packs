---
type: Reference
title: "Playbook - ISO 704 Terminology and CNL Specification Authoring"
description: "Operational playbook for designing collision-free ISO 704 glossaries and writing ASD-STE100 technical specifications."
tags: [tqr, linguistics, playbook, iso-704, iso-1087, cnl, ste100]
status: draft
generated: { by: "agent:w11-pub-corpora-b", at: "2026-12-25T12:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Playbook: ISO 704 Terminology and CNL Specification Authoring

## Phase 1 - Concept System Design (`ISO 1087:2019` and `ISO 704:2022`)

1. Assign each domain concept a stable ID, a superordinate genus, and explicit distinguishing differentia.
2. Separate `preferred`, `admitted`, and `deprecated` terms; reject any synonym that introduces ambiguity across specs.
3. Verify zero homonym collisions before locking glossary entries.

## Phase 2 - Controlled Specification Authoring (`ASD-STE100`)

1. Write procedural steps in active imperative voice with `<= 20` words and one action per sentence.
2. Restrict modal keywords strictly to `MUST`, `SHALL`, `SHOULD`, and `MAY` (`RFC 2119` / `RFC 8174`).
3. Validate every revision with `tqr orthography cnl --strict --json` and `tqr convergence verify --json`.
