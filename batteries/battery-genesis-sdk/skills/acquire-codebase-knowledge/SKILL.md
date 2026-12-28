---
type: Skill
name: acquire-codebase-knowledge
title: "Acquire Codebase Knowledge"
description: "Rapidly map an unfamiliar repository into 7 structured CCM onboarding documents covering architecture, data flow, APIs, tests, and operational invariants."
status: draft
tags: [tqr, skill, battery-genesis-sdk]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Acquire Codebase Knowledge

Produces a concise, empirically verified 7-part onboarding map for unfamiliar repositories using `tqr` and `context-mode` (zero raw file dumps):

1. **Overview & Entry Points:** Runtime, package manager, CLI/server entry points.
2. **Directory & Module Map:** Core packages, boundaries, and ownership.
3. **Data Models & State:** Schemas, persistence, caches, and migrations.
4. **External Integrations & APIs:** HTTP clients, MCP servers, auth boundaries.
5. **Security & Invariants:** Secrets handling, sandboxing, validation gates.
6. **Testing & CI Pipeline:** Unit/integration/fuzz commands and coverage bars.
7. **Operational Runbook:** Common failure modes, logs, and recovery steps.

## TQR Package Integration
Execute under the `tqr` Python package (`from tqr import TQRClient`) and `tqr battery run acquire-codebase-knowledge`.
