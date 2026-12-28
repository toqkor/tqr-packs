---
type: Ledger
title: "Handoff — <scope>"
description: Progress tracking, handoff tags, and Scorecard v2.
artifact_layer: handoff
work_scope: <scope>
memory_class: episodic
generated: { by: "<actor>", at: "<iso8601>" }
---

# Handoff — <scope>

| Item | Tag | Receipt / error | Next step |
| :--- | :--- | :--- | :--- |
| Task 1 | RESOLVED | ev-1 | None |

## JIT reads next session
- /<domain>/ccm/standards/...

## Scorecard
```yaml
scorecard:
  task_class: <string>
  reads: []
  verify_ran: "Y"
  receipt_ref: verification.md#ev-1
  attested: pass
  turns_to_done: 1
  rework: 0
  sdd_gate: passed
  by: <actor>
  harness_version: "2026.09.05"
  okf_version: "0.2"
```
