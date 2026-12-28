---
type: Skill
name: evidence-review
title: "Evidence Review"
description: "5-step result-driven AI code review: DONE.md finish contract, change-driven risk tiers, Proof-Before-Diff, 2-axis fresh review, and 3-round rethink ratchet."
status: draft
tags: [tqr, skill, battery-sdd]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Evidence Review (5-Step Playbook)

1. **Write `DONE.md` First:** Define falsifiable checks, a zero-config baseline check, and `Scope:` using `DoneContract`.
2. **Pick Risk Tier:** Classify by the change (`LOW=0`, `MEDIUM=1`, `HIGH=2` humans) via `classify_change_risk()`, escalating dynamically if a fix touches data writers or auth/billing.
3. **Proof Before Diff:** Require executed command + output (`ProofBeforeDiffGate`); reject `"It compiles"`.
4. **Second Opinion (2-Axis):** Run fresh-context `Standards` vs `Spec` review (`evaluate_two_axis_review`), never merging the axes.
5. **Learn, Then Stop:** Promote escaped findings into new `DONE.md` checks (`Step5ReviewRatchet`); halt and rethink after 3 rounds.

## TQR Package Integration
Execute under the `tqr` Python package (`from tqr import TQRClient`) and `tqr battery run evidence-review`.
