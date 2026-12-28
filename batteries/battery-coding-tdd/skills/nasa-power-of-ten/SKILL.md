---
type: Skill
name: nasa-power-of-ten
title: "Nasa Power Of Ten"
description: "Audit Python code against NASA JPL Power-of-10 / 12-Rule AST invariants and scope REA reverse-engineering targets safely."
status: draft
tags: [tqr, skill, battery-coding-tdd]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# NASA Power-of-10 / 12-Rule AST Gate

Enforces flight-software structural discipline on AI-generated Python code.

## Workflow
1. Run `audit_nasa_power_of_ten(source)` to catch nesting `> 3`, recursion, unbounded `while True`, unclosed `open()` outside `with`, functions `> 60` lines, swallowed exceptions, mutable module globals, and hidden I/O in `get_*` helpers.
2. Gate reverse-engineering targets with `evaluate_rea_target_scope()`.

## TQR Package Integration
Execute under `tqr` (`from tqr import TQRClient`) and `tqr battery run nasa-power-of-ten`.
