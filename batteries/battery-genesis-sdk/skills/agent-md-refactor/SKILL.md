---
type: Skill
name: agent-md-refactor
title: "Agent Md Refactor"
description: "Refactor bloated AGENTS.md, GEMINI.md, or domain instruction files into progressive disclosure hierarchies, resolving contradictions and context bloat."
status: draft
tags: [tqr, skill, battery-genesis-sdk]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Agent MD Refactor

Refactor bloated agent instruction files (`AGENTS.md`, `GEMINI.md`, rules, and domain prompts) to follow **progressive disclosure principles** — keeping essentials at root and organizing the rest into linked, categorized JIT references and skills.

---

## 🎯 When to Use

- When `AGENTS.md` or `GEMINI.md` exceeds 100 lines or 2,000 tokens.
- When instruction files contain contradictory guidelines, obsolete paths, or redundant rules.
- When organizing complex domain guidelines into lean L0-L4 cascade layers.

---

## 🛠️ Refactoring Workflow

### Phase 1: Detect Contradictions
Scan the target instruction files for conflicting rules:
- Incompatible tool preferences or command styles.
- Conflicting style guidelines or file path conventions.
- Flag each contradiction with quotes from Instruction A and Instruction B, asking the user to resolve before proceeding.

### Phase 2: Identify the Essentials (L0 Root)
Extract ONLY instructions that apply to 100% of tasks across the entire repository:
- Core framework invariants (e.g. TQR Gate 0, Cascade Rule, Response Contract).
- Primary registered domain routing table.
- Universal safety rules.
*Move all language-specific, domain-specific, or tool-specific instructions out of the root.*

### Phase 3: Modularize into JIT Layers (L1-L3)
Group specialized instructions into appropriate destinations:
- Domain routers: `.ai/<domain>/ccm/README.md`
- Workflows & procedures: `.ai/skills/<skill-name>/SKILL.md`
- Reference documents & schemas: `.ai/references/<topic>.md`
- Scoped rules: `.ai/rules/<topic>.md` with frontmatter `globs: [...]`

### Phase 4: Prune & Validate
- Delete dead instructions, duplicates, and conversational filler.
- Check conformance with OKF metadata frontmatter.
- Verify token budget (< 2,000 tokens for L0).

---

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and must always use the `tqr` Python package (`import tqr`, `from tqr import TQRClient`, or `tqr.batteries`) and the unified CLI (`tqr battery run agent-md-refactor`) for all subroutines, verification checks, and state transitions. Never bypass the `tqr` runtime or Gate 0 security invariants.
