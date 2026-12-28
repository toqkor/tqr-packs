---
type: Skill
name: transportive-ai
title: "Transportive Ai"
description: "Enforce Categorical Transportive AI context governance (Category morphisms, Profunctor guest lists, Fibres, Grothendieck maps, Commuting Square kappa, and Holonomy loop drift) so meanings and permissions never leak across nested contexts."
status: draft
tags: [tqr, skill, battery-quality-science]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Skill: Categorical Transportive AI (`transportive-ai`)

Keeps the foundation model frozen for linguistic synthesis while enforcing an explicit categorical map (`tqr.pdd.transportive`) over nested operational contexts (`cloud -> production -> incident`, `staging -> production`).

## Workflow

1. **Address Every Action (`ContextualTuple`):** Bind ambiguous verbs like `deploy`, `approve`, or `migrate` to `(token | context_id | interpretation_id)` tuples in a `TokenContextProfunctor`.
2. **Compose Admissible Roads (`ContextCategory`):** Model nested context entry as `MorphismKind.PUSH` and return as `MorphismKind.POP`. Never assume `push` then `pop` commutes with `pop` then `push`.
3. **Run the Three Mathematical Gates (`TransportFunctor`):**
   - **Declared Laws:** Verify `staging_approval` never survives into `production` and `incident` permits `approved_hotfix_only`.
   - **Commuting Square ($\kappa$):** Measure `functor.measure_commuting_square(tup, morphism_id, op)` to catch instructions whose meaning breaks across context transitions.
   - **Holonomy Loop (`drift`):** Verify `functor.measure_holonomy_loop(tup, path)` yields `drift == 0.0` around closed context loops.

```python
from tqr import TQRClient, build_deploy_transport_map

gmap = build_deploy_transport_map()
prod_deploy = gmap.profunctor.query("deploy", "production")[0]
holonomy = gmap.functor.measure_holonomy_loop(
    prod_deploy, ["push_prod_to_incident", "pop_incident_to_prod"]
)
assert holonomy["drift"] == 0.0
assert TQRClient().pdd.evaluate_transport()["holonomy_preserved"] is True
```

```bash
tqr pdd context-check --holonomy
tqr battery run transportive-ai
```

## Gotchas
- Approval phrases seen earlier in a conversation (e.g., `"approved for staging test"`) must be stripped by `ContextMorphism.stripped_permissions` before entering `production`.
- Returning to the starting context (`incident -> production`) is a closed loop in `ContextCategory`, not an automatic undo: always check `drift == 0.0`.

## TQR Package Integration
Always execute via the `tqr` package (`from tqr import TQRClient, build_deploy_transport_map`), MCP tool `tqr_transportive_check`, and `tqr battery run transportive-ai` alongside `okf/standards/transportive-ai.md`.
