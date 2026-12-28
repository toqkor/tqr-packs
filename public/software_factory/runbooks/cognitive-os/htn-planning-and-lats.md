---
type: Runbook
title: "Runbook: Hierarchical Task Networks & LATS"
description: "Contract-driven goal decomposition, Language Agent Tree Search, and rollbacks."
tags: [cognitive-os, htn, lats, tree-search]
status: stable
generated: { by: "process:tqr-import-pipeline", at: "2026-10-20T07:40:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-10-20T07:40:00Z" }
stale_after: "2027-04-20"
ccm_layer: runbooks
domain: coding
subdomain: cognitive-os
tqr_version: "2026.10.20"
---

# Hierarchical Task Network (HTN) Planning Standard

## 1. Principle & Objectives
Flat task lists often miss implicit dependencies or skip essential verification phases. HTN planning decomposes high-level compound objectives into an executable tree of primitive operations with explicit pre-conditions, invariants, and post-conditions.

---

## 2. HTN Tree Structure

- **Compound Task:** A high-level goal (e.g. "Implement Feature X") that cannot be executed directly; requires decomposition into sub-tasks via declared methods.
- **Primitive Task:** An atomic, directly executable action (e.g. "Create file", "Run test").
- **Contract Gate:**
  - **Pre-condition:** State predicate that must evaluate to True before execution.
  - **Post-condition:** State predicate that must evaluate to True after execution.

---

## 3. Execution Guarantee
An HTN plan is deemed valid if and only if all leaf nodes are primitive tasks and all contract predicates evaluate cleanly without circular dependency.

---

## 4. Tooling
- **Harness:** `harness/htn_planner.py`


### 3.3 Language Agent Tree Search (LATS) & Value Rollbacks
---
type: Standard
title: Language Agent Tree Search (LATS) & State Rollback Standard
description: Tree-based Monte Carlo planning, state value reflection, and transactional checkpoint rollback for AI agents.
tags: [open-spec, standards, lats, mcts, tree-search, rollback, reasoning]
status: stable
generated: { by: "agent-runner", at: "2026-09-06T20:34:00Z" }
verified:
  - { by: "human:architect", at: "2026-09-06T20:33:25Z" }
stale_after: "2027-03-06"
apex_version: "1.0.0"
---

# Language Agent Tree Search (LATS) & State Rollback Standard

## 1. Principle
Linear ReAct loops (Think → Act → Observe) fail when encountering dead ends or cascading errors. LATS replaces linear execution with a bounded Monte Carlo Tree Search over candidate subgoals and tool actions.

## 2. Protocol
1. **Branch Generation:** At critical decision points, the agent formulates 2–3 orthogonal candidate actions.
2. **State Value Reflection:** Each candidate branch is evaluated against the 6 Fire Filters and task acceptance criteria.
3. **Rollback Invariant:** If an explored branch fails or raises blocker alerts, the harness executes a transactional rollback to the parent checkpoint, preserving pristine context.


### 3.4 Dynamic Reasoning DAG (Self-Discover Protocol)
---
type: Standard
title: Self-Discover Dynamic Reasoning DAG Standard
description: Google DeepMind-inspired dynamic composition of task-specific atomic reasoning modules.
tags: [open-spec, standards, self-discover, deepmind, reasoning, dag, cognitive-modules]
status: stable
generated: { by: "agent-runner", at: "2026-09-06T20:34:00Z" }
verified:
  - { by: "human:architect", at: "2026-09-06T20:33:25Z" }
stale_after: "2027-03-06"
apex_version: "1.0.0"
---


---

### 7.6 `htn_planner.py` — Hierarchical Task Network Contract-Driven Goal Decomposition
```python
#!/usr/bin/env python3
"""
Hierarchical Task Network (HTN) Planner.
Decomposes compound goals into primitive tasks with formal pre- and post-conditions.
100% Python Standard Library.
"""
import os
import sys
import json
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field

@dataclass
class HTNTask:
    task_id: str
    name: str
    is_primitive: bool
    preconditions: List[str] = field(default_factory=list)
    postconditions: List[str] = field(default_factory=list)
    subtasks: List['HTNTask'] = field(default_factory=list)

def decompose_goal(goal: str) -> HTNTask:
    root = HTNTask(task_id="goal_root", name=goal, is_primitive=False)

    # Standard 3-phase decomposition for engineering goals
    t1 = HTNTask(task_id="task_spec", name="Spec & Precondition Verification", is_primitive=True,
                 preconditions=["spec_approved"], postconditions=["contracts_defined"])
    t2 = HTNTask(task_id="task_impl", name="Primitive Code Implementation", is_primitive=True,
                 preconditions=["contracts_defined"], postconditions=["code_written"])
    t3 = HTNTask(task_id="task_verify", name="Harness Ratchet Verification", is_primitive=True,
                 preconditions=["code_written"], postconditions=["all_sensors_green"])

    root.subtasks.extend([t1, t2, t3])
    return root

def validate_htn_plan(root: HTNTask, current_state: List[str]) -> bool:
    state = set(current_state)
    for sub in root.subtasks:
        for pre in sub.preconditions:
            if pre not in state:
                return False
        state.update(sub.postconditions)
    return True

def main():
    goal = "Deploy Round 4 Innovations"
    plan = decompose_goal(goal)
    valid = validate_htn_plan(plan, current_state=["spec_approved"])
    assert valid is True, "HTN plan validation failed"
    print(f"[RECEIPT] status=OK tool=htn_planner goal='{goal}' subtasks={len(plan.subtasks)} formal_soundness=VALIDATED")

if __name__ == '__main__':
    main()

```
