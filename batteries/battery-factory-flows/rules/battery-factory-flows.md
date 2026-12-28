---
type: Rule
title: Factory Flows OFS and Conveyor Invariants Rule
description: Enforce ofs/v1 manifest schema compliance, quarantine lock exclusion, Bernstein worker disjointness, and deterministic-first scorer order.
trigger: model_decision
globs: "**/factory.yaml, **/workflows/*.yaml, **/pack.toml"
status: draft
tags: [rule, battery, factory, ofs, qloom, conveyor]
generated: { by: "agent:w10-batteries-12-unify", at: "2026-12-25T10:50:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: `battery-factory-flows` OFS and Conveyor Invariants

Apply these invariants whenever you author `factory.yaml` specs or MEOW/QLOOM conveyor flows.

1. **Enforce OFS Header Contract:** Require `apiVersion: ofs/v1`, `kind: SoftwareFactory`, and a valid `metadata.mode` (`single` or `fleet`).
2. **Preserve Quarantine Mutual Exclusion:** Never combine `private_quarantined: true` with `allow_public_release: true`.
3. **Guarantee Bernstein Disjointness:** Partition worker `write_set` directories strictly so concurrent agents never edit overlapping paths.
4. **Order Deterministic Scorers First:** Place every `deterministic` scorer ahead of any `llm-judge` scorer and enforce `requires_deterministic_pass: true`.
5. **Respect the 8000-Character Ceiling:** Keep host skill, rule, and workflow metadata concise because oversized hook outputs trigger truncation.
