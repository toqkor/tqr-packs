---
type: Rule
title: "EARS Traceability and BSSN SDD Gating Rule"
description: "Require ISO-29148 EARS acceptance criteria, 5-ON/4-OFF SDD gating, and bugfix SHALL CONTINUE TO invariants before implementation."
trigger: model_decision
globs: "**/specs/**/*.md, **/spec.md, **/plan.md, **/tasks.md"
status: draft
tags: [rule, battery, sdd, ears, bssn]
generated: { by: "agent:w12-agents-skills-mcp", at: "2026-12-25T13:00:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: EARS Traceability and BSSN SDD Gating Rule (`battery-sdd`)

Require ISO-29148 EARS acceptance criteria, 5-ON/4-OFF SDD gating, and bugfix SHALL CONTINUE TO invariants before implementation.

1. **Gate Non-Trivial Changes via 5-ON/4-OFF:** Require approved `spec.md`, `plan.md`, and `tasks.md` whenever scope crosses multiple files, alters public contracts, or touches security boundaries.
2. **Write Testable EARS Statements:** Express behavioral clauses using Ubiquitous (`SHALL`), Event-Driven (`WHEN ... SHALL`), State-Driven (`WHILE ... SHALL`), or Unwanted-Behavior (`IF ... THEN SHALL`) forms.
3. **Preserve Bugfix Regression Locks:** Include explicit `SHALL CONTINUE TO` preservation clauses in every bugfix specification.
4. **Maintain Bidirectional Traceability:** Link each acceptance criterion identifier to at least one automated verification test before closing the task.
