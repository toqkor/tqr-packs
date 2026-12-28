---
type: Skill
name: agent-owasp-compliance
title: "Agent Owasp Compliance"
description: "Audit AI agent codebases and TQR deployments against the OWASP Agentic Security Initiative (ASI) Top 10 (2026) risks."
status: draft
tags: [tqr, skill, battery-gate0-security]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Agent OWASP ASI Top 10 Compliance

Evaluates AI agent systems against all 10 **OWASP Agentic Security Initiative (ASI) 2026** controls (`ASI-01`..`ASI-10`) using `tqr.security.owasp_asi`.

## Execution Protocol

1. Run the deterministic mapper in Python (`gemini-env`):
   ```python
   from tqr.security.owasp_asi import audit_owasp_asi
   report = audit_owasp_asi()
   ```
2. Combine with `tqr_security_gate` for static/AST 36-invariant scanning.
3. Report per-control status (`covered`, `partial`, `missing`) and remediate any gaps before production deployment.
