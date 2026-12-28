# Usage and Examples

This guide demonstrates practical Python, JSON-RPC 2.0 MCP, and FastAPI recipes for `decision_making`.

Running small, concrete examples validates inputs before integrating automated governance gates into release pipelines.

## Recipe 1: Adjudicate an Argument Graph in Python

```python
from tqr_domain_decision_making.plugin import (
    classify_door_reversibility,
    solve_dung_grounded,
)

adjudication = solve_dung_grounded(
    arguments=["keep_modular", "merge_monolith", "audit_proof"],
    attacks=[
        ("merge_monolith", "keep_modular"),
        ("audit_proof", "merge_monolith"),
    ],
)
door = classify_door_reversibility(
    "Switch wire protocol major version",
    reversible=False,
    rollback_hours=48.0,
    blast_radius="public",
)
print(adjudication["accepted"], door["door_type"])
```

`audit_proof` defeats `merge_monolith`, so `keep_modular` enters `accepted`, while `door["door_type"]` resolves to `ONE_WAY_DOOR`.

## Recipe 2: Rank Options with TOPSIS and VIKOR

```python
from tqr_domain_decision_making.plugin import score_mcda_topsis_vikor

result = score_mcda_topsis_vikor(
    alternatives=["sqlite_wal", "flat_json", "remote_cluster"],
    criteria=[
        {"name": "durability", "weight": 0.5, "direction": "benefit"},
        {"name": "ops_overhead", "weight": 0.3, "direction": "cost"},
        {"name": "latency_ms", "weight": 0.2, "direction": "cost"},
    ],
    matrix=[
        [9.0, 2.0, 4.0],
        [5.0, 1.0, 2.0],
        [9.5, 9.0, 35.0],
    ],
)
print(result["recommended_alternative"], result["vikor_best_alternative"])
```

If TOPSIS and VIKOR disagree on the top rank, inspect `vikor_r` (worst single-criterion regret) to spot brittle options.

## Recipe 3: Call HTTP Endpoints Under OS Workbench

Send JSON requests against `<bind_host>:8010/api/v1/packs/decision-making`:

```json
{
  "arguments": ["option_a", "risk_b", "mitigation_c"],
  "attacks": [["risk_b", "option_a"], ["mitigation_c", "risk_b"]],
  "action": "Enable read-only telemetry export",
  "reversible": true,
  "rollback_hours": 0.5,
  "blast_radius": "local"
}
```

Inspect [examples/01_quickstart_demo.py](../examples/01_quickstart_demo.py) for an executable script covering every solver.
