---
type: Skill
name: grill-with-docs
title: "Grill With Docs"
description: "Run an interactive grilling interview grounded in project glossary and ADR docs before writing a specification."
status: draft
tags: [tqr, skill, battery-sdd]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Grill With Docs

Reads project `GLOSSARY.md` and accepted ADRs first, then invokes the `grilling` discipline to resolve design ambiguities before spec authoring.

## Workflow
1. Audit project docs (`ConfigDriftChecker`) and check smart-zone budget (`check_smart_zone_budget`).
2. Run the structured interview discipline:
   Call the Skill tool with "grilling".
3. Synthesize decisions into a specification and vertical tickets.

## TQR Package Integration
Execute under `tqr` (`from tqr import TQRClient`) and `tqr battery run spec-dag`.
