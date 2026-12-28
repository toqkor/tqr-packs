---
type: Skill
name: agent-harness-sdlc
title: "Agent Harness Sdlc"
description: "Audit and orchestrate the 5 Agent Engineering Layers, Google Day-1 Vibe-to-Agentic SDLC Spectrum, Output+Trajectory QA, Domino 8-Step Ralph Loop, OpenAI Performance Factory, and DOU-63369 Multi-Repo/Migration/Semantic-Worktree Box."
status: draft
tags: [tqr, skill, battery-sdd]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Skill: 5-Layer Agent Harness, AI-Driven SDLC & Performance Factory (`agent-harness-sdlc`)

Operationalizes `Agent = Model (10%) + Harness (90%)` across TQR's 5-layer harness, Day-1 SDLC stakes classification, Domino 8-step Ralph loop, OpenAI Performance Factory, and DOU-63369 parallel worktree/migration guards.

## Core Procedures

1. **Audit 5 Layers & Stakes Tier (`AgentLayersAuditor`, `SDLCSpectrumEngine`):**
   - Classify task stakes (`VIBE_CODING` vs `STRUCTURED_AI_ASSISTED` vs `AGENTIC_ENGINEERING`) and interaction mode (`CONDUCTOR` vs `ORCHESTRATOR`).
   - Enforce **Output Eval + Trajectory Eval** (`evaluate_dual_qa`): tests MUST execute *after* the final file edit.
2. **Parallel Worktrees, Multi-Repo & Migration Guards (`tqr.harness.pipeline_box`):**
   - Allocate isolated stand ports (`MultiRepoTaskSpec`), run `audit_migration_safety(..., require_tenant_scope=True)` on SQL changes, and run `detect_semantic_worktree_conflicts(branch_a, branch_b)` across parallel agent diffs before merging.
3. **8-Step Ralph Loop & Performance Factory:**
   - Track stories through `RalphPractitionerPlaybook` (`Author != Validator` cross-model validation + `quipu-` seal).
   - Route latency/throughput regressions through `PerformanceFactory.investigate_and_review()`, rejecting hypotheses that fail the skeptic reviewer's rival-falsification gate.

```python
from tqr import (
    AgentLayersAuditor,
    PerformanceFactory,
    RalphPractitionerPlaybook,
    SDLCSpectrumEngine,
    TQRClient,
    detect_semantic_worktree_conflicts,
)

audit = TQRClient().harness.audit_layers(".")
qa = SDLCSpectrumEngine().evaluate_dual_qa(
    output_compiled=True, tests_passed=True, trajectory_steps=["read_file", "edit_file", "pytest"]
)
```

```bash
tqr harness layers .
tqr harness sdlc "Payment settlement flow" --prod
tqr battery run agent-layers
```

## Gotchas
- Clean `git merge` across worktrees does **not** prevent runtime crashes when Agent A changes a function signature in `a.py` and Agent B calls the old signature in `b.py` — always run `detect_semantic_worktree_conflicts`.
- Never Stop at the first plausible performance hypothesis; require trace evidence and explicit falsification of rival causes.

## TQR Package Integration
Always execute via `tqr` (`from tqr import TQRClient, AgentLayersAuditor, SDLCSpectrumEngine, PerformanceFactory`), MCP tool `tqr_harness_audit`, and `tqr battery run agent-layers`.
