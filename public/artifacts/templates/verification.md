---
type: Runbook
title: "Verification — <scope>"
description: Verification gates, receipts schema, and test evidence.
artifact_layer: verification
work_scope: <scope>
generated: { by: "<actor>", at: "<iso8601>" }
---

# Verification — <scope>

## Pre-implementation gates
- [ ] `spec.md` approved
- [ ] `plan.md` approved
- [ ] `tasks.md` approved

## Acceptance checks
| Criterion (Given-When-Then) | Computation / command | Receipt ID |
| :--- | :--- | :--- |
| Given X, when Y, then Z | pytest ... | ev-1 |

## Receipts
```yaml
receipts:
  - id: ev-1
    computation: /harness/computations/<name>.md   # omit for one-off
    claim: "concise claim"
    executed_cmd: ""
    exit_code: 0
    key_lines: []
    where: "local · py3.12 · linux-64"
    by: <actor>
    at: <iso8601>
    verdict: pass                                 # pass | fail | not-run
  - id: ev-2
    claim: "test fails when implementation reverted"
    executed_cmd: ""
    exit_code: 1
    revert_test: true
    verdict: pass
```

## Sign-off
- [ ] All criteria met with receipt IDs
- [ ] Revert-test recorded (merge-bound work)
- [ ] Attester verdicts pass
