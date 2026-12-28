---
type: Reference
title: Compact Tool-Result Envelope and Tool Shortlist
description: Vendor-neutral contract for compact tool results and 1-3 group tool shortlists under 15 KB.
tags: [commands, harness, context, envelope, shortlist]
status: stable
generated: { by: "corp-ai-ml-llm-engineer", at: "2026-12-12T23:00:00Z" }
verified: [{ by: "process:stage2a-tests", at: "2026-12-12T23:00:00Z" }]
stale_after: "2027-06-12"
x-tqr-domains: ["commands", "coding", "automation_line"]
---

# Compact Tool-Result Envelope and Tool Shortlist

## Envelope
Every tool returns one object with five keys:

| Key | Type | Rule |
| :--- | :--- | :--- |
| `ok` | bool | Success flag. |
| `summary` | string | One line, <= 400 characters. |
| `files` | list | Paths of full output on disk. <= 20 entries. |
| `checks` | object | Named check results. |
| `next_step_hint` | string | One action, <= 200 characters. |

Store bulk output on disk. Return the path. Implementation: `tqr.commands.advisor.make_tool_result_envelope`.

## Shortlist
Expose 1-3 tool groups per turn, not the full catalog. Keep the JSON under 15,000 bytes. Implementation: `SmartCommandAdvisor.advise_shortlist` and `build_shortlist`.

## Related
- Context hygiene and offload: `skills/hazy-rtk-context-engine/SKILL.md`.
- Hook budget (<= 8000 characters): `tqr.audit_unhobble.audit_hook_budget`.
