---
name: attention-budget-hitl
description: "DOU #63607 logprob/entropy attention-budget cascade router, L0-L2 progressive schema disclosure, scoped semantic cache, and pause/resume HITL."
version: "2026.11.27"
ccm_layer: harness
tqr_framework: "tqr"
tags:
  - tqr
  - attention-budget
  - hitl
  - cascade-routing
---

# Attention-Budget Cascade & Clarification HITL (`attention-budget-hitl`)

Escalates to deep reasoning only under token uncertainty (`logprobs` entropy/margin or heuristic fallback) within a hard session budget, protecting confident fast-model answers.

## Usage

```python
from tqr import TqrClient

client = TqrClient()
route = client.harness.route_attention_hitl(action="cascade_route", query="What is 2+2?")
```

```bash
tqr battery run attention-hitl --args '{"action": "cascade_route", "query": "What is 2+2?"}'
tqr harness attention --action cascade_route --query "What is 2+2?" --json
```
