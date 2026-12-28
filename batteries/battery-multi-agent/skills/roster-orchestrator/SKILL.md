---
type: Skill
name: roster-orchestrator
title: "Roster Orchestrator"
description: "Multi-domain subagent roster orchestration playbook enforcing flash-first scout routing, Bernstein-disjoint execution waves, depth <= 2 nested subagents, TQRClient telemetry/gates, and roster-engine MCP coordination."
status: draft
tags: [tqr, skill, battery-multi-agent]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Roster Orchestrator Playbook

## Purpose
Coordinate the 16-agent TQR roster across research, coding, verification, UI review, quality, science, eloquence, OKF, software-factory, and decision-making domains with bounded root context, deterministic wave scheduling, and zero-leakage governance.

## Core Invariants
1. **Stage-0 Readiness Gate:** Before launching execution waves, verify all required CLI binaries, `scratch/` batch scripts, schemas, and URLs via `roster_check_readiness` (or `PreStageReadinessGate.verify_manifest`).
2. **Flash-First Scout Downshift:** Any reconnaissance touching `> 3` files MUST delegate to `scout-researcher` or `research` with `Model="flash"` (never `inherit`). Cap root conductor direct reads at `<= 4` files (`ConductorBloatBreaker`, `ScoutFactSheet <= 2000` chars).
3. **Bernstein-Disjoint Parallel Waves:** Group independent read/write targets into disjoint waves via `roster_plan_waves` (`mode="tasks"` or `"packages"`, `max_depth=2`, `max_parallel_per_wave <= 4`) so no two concurrent writers touch the same file or state slice.
4. **Nested Subagent Depth Cap (`depth <= 2`):** Root orchestrator (`depth 0`) spawns domain leads (`depth 1`), which may spawn focused `flash` scouts or verifiers (`depth 2`). Depth-2 workers MUST NOT spawn further subagents.
5. **Two-Way-Door Arbitration:** Resolve `TWO_WAY_DOOR` review stalemates (`code-skeptic` vs. patcher) in 1 round via `dialectical-arbiter` (`roster_arbitrate`); escalate `ONE_WAY_DOOR` risks to human review.

## TQR SDK & Roster Engine MCP Integration
Always anchor orchestration checks through the `tqr` Python SDK and `roster-engine` MCP server:

```python
from tqr import TQRClient

client = TQRClient()
health = client.doctor()
advice = client.engineering_advisor(
    query="Validate Stage-0 readiness and Bernstein wave isolation before spawn"
)
```

### `roster-engine` MCP Tool Flow
1. **Discover & Group:** `roster_list(kind="all")` and `roster_group(scheme=...)` to inspect available agents, skills, rules, and targets.
2. **Route & Compose:** `roster_route(prompt=..., top_k=5)` or `roster_compose_squad(preset=..., max_cost_tier=...)` to select the minimal squad.
3. **Pre-Flight Readiness:** `roster_check_readiness(binaries=..., scripts=..., schemas=..., urls=...)`.
4. **Plan Waves:** `roster_plan_waves(mode="tasks", tasks=[...], max_depth=2, max_parallel_per_wave=4)`.
5. **Guard Evaluation:** `roster_guard_hook(guard="pretooluse" | "scout_model" | "fact_sheet" | "bloat_breaker" | "quota", ...)` to enforce model downshift and root read ceilings.
6. **Arbitrate:** `roster_arbitrate(proposal=..., objections=[...], door_type="two_way_door", round_num=1, max_rounds=1)`.

## Standard 4-Stage Execution Loop
1. **Stage 0 — Quartermaster & Health:** Run `TQRClient().doctor()`, check quota/readiness (`prestage-quartermaster`), prepare `scratch/` scripts.
2. **Stage 1 — Parallel Flash Recon:** Fan out `scout-researcher` (`Model="flash"`) across disjoint directories; require YAML `ScoutFactSheet <= 2000` chars.
3. **Stage 2 — Disjoint Execution Waves:** Dispatch `junior-patcher`, `tdd-tester`, or domain specialists (`domain-encyclopedist`, `okf-triad-curator`, `domain-inventor`, `eloquence-rhetor`, `venture-strategist`, `wealth-governor`) in Bernstein-disjoint waves.
4. **Stage 3 — Adversarial & Visual Verification:** Run `code-skeptic`, `security-sentinel`, and `visual-ui-reviewer` (for UI changes); arbitrate any `TWO_WAY_DOOR` disagreement with `dialectical-arbiter`; escalate unresolved `ONE_WAY_DOOR` blocks via `apex-champion`.

## Subagent Return Contract
Every spawned subagent MUST return concise structured YAML (`status`, `role`, `jit_route`, `findings`, `files_touched`, `verification`, `next_actions`) without raw file or log dumps.

## Parliamentary Faction Wave Topology
For multi-faction Westminster debates (`faction-gov`, `faction-opp`, `faction-cross`, `speaker-arbiter`), schedule Bernstein-disjoint caucus waves (`W_i ∩ W_j = ∅`, `<= 8,000` char wire) via `roster_plan_waves` and `skills/parliamentary-debate/SKILL.md` (`tqr decision parliament --emit-bridges --json`).
