---
name: jev-effort-router
type: Skill
description: Route tasks and subagents using TypeSafe Jev System-One calibrated judgments, cache-preserving Antigravity CLI (/effort, /model, invoke_subagent, swarm) switches, self-approval tamper screening, anti-reward-hacking /goal verification, and RunLedger cost accounting.
version: 1.0.0
status: stable
tags:
  - tqr
  - jev
  - effort
  - model-routing
  - antigravity
  - run-ledger
  - goal
ccm_layer: core-harness
tqr_version: "2026.11.14"
generated:
  by: agent:antigravity
  at: "2026-11-22T10:08:00Z"
verified:
  - by: human:maintainer
    at: "2026-11-22T10:08:00Z"
stale_after: "2027-05-22"
---

# Skill: Jev System-One Classifier & Antigravity Effort Router (`jev-effort-router`)

Applies calibrated non-generative System-One classification (`tqr.harness.jev_router`) to eliminate top-tier token waste on routine tasks while guarding against RLHF sycophancy, self-modification, and `/goal` reward hacking.

## 4 Jev Pilot Jobs & Antigravity CLI Mapping

1. **Routine Fast-Path & Effort Routing (`JevEffortRouter.route_turn`):**
   - Interactive `agy` CLI mid-conversation: run `/effort` (`low`, `medium`, `high`) or `/model` without resetting conversation history.
   - Subagent delegation: pass `Model="flash_lite"` (routine), `"flash"` (standard), or `"pro"` (high-entropy architecture) in `invoke_subagent` and `run_workflow`.
   - Native Swarm hot-switch: `swarm(action="model", name="...", model="...")` preserves worker history.
   - Headless CLI: `agy --effort low -p "..."` or `defaultEffort` in `settings.json`.
2. **Typed Calibrated Judgments (`JevEngine.verify` / `rank`):** Returns `YES | NO | UNDECIDED` with calibrated probability; abstains as `UNDECIDED` when required context (e.g., target language for `cons`) is missing, and selects strictly from menu options.
3. **Self-Modification & Command Screen (`JevEngine.screen`):** Hard-blocks agent edits to `settings.json`, `hooks.json`, or permission allowlists.
4. **Anti-Reward-Hacking `/goal` Verifier (`verify_goal_completion`):** Adjudicates `MET | NOT_MET | IMPOSSIBLE` strictly from deterministic sensor receipts (`tests_exit_code == 0`, `tests_passed > 0`, latency/metric bounds).

```python
from tqr import JevEffortRouter, JevEngine, RunLedger, TqrClient

client = TqrClient()
decision = client.harness.route_jev("Run pytest unit tests")
ledger = RunLedger(mode="auto_route", router=JevEffortRouter())
ledger.record_turn("Run pytest unit tests", tokens=3000)
```

```bash
python3 tqr harness jev "List files in src/"
python3 tqr battery run jev-router
```

## Gotchas
- Never mutate static system prompts mid-session to adjust reasoning depth — that invalidates the prompt KV cache; change `/effort` per turn or delegate to a right-sized subagent.
- On genuinely hard multi-file coding, route subagent mechanics rather than replacing frontier reasoning with fast-path shortcuts.

## TQR Package Integration
Always use `tqr` (`from tqr import TqrClient, JevEngine, JevEffortRouter, RunLedger`), `ComputeOrchestrator` (`compute-orchestrator` skill for CPU vs MX350 GPU vs AGY Cloud routing), MCP tool `tqr_jev_route`, and `tqr battery run jev-router` alongside `okf/standards/jev-typed-routing-and-effort.md`.
