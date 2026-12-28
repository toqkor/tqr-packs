---
type: Skill
name: agent-teams
title: "Agent Teams"
description: "Coordinate autonomous agent teams with Shared Task List DAG locking, Peer-to-Peer Mailbox + Founder messaging, TeammateIdle/TaskCompleted quality gates, and 3 execution modes."
status: draft
tags: [tqr, skill, battery-multi-agent]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# `/agent-teams` — Autonomous Team Coordination Playbook

## Purpose
Orchestrate persistent, peer-connected agent teams on complex multi-file work where strict DAG ordering, conflict-free file ownership, and deterministic quality gates are required. All actions use native `agy` tools (`read_file`, `edit_file`, `write_file`, `run_command`, `send_message`, `invoke_subagent`, `manage_subagents`, `call_mcp_tool`).

## 1. Shared Task List DAG Locking
Every team shares a single dependency-aware task graph (`pending` -> `in_progress` -> `completed` | `blocked`):
- **DAG Dependencies (`blockedBy` / `blocks`):** Downstream integration or QA tasks stay locked until all upstream `blockedBy` task IDs reach `completed`.
- **Atomic Lease Locking:** A teammate claims an unblocked task with an explicit owner lock and a Bernstein-disjoint `write_set` (`W_i ∩ W_j = ∅`). Two teammates NEVER lock tasks with overlapping file paths concurrently.
- **Unblock Cascade:** Completing a prerequisite task automatically releases dependent DAG nodes for idle peers to claim.

## 2. Peer-to-Peer Mailbox + Direct Founder Messaging
- **Peer-to-Peer Mailbox (`send_message`):** Teammates message peers directly (e.g., schema producer notifying frontend consumer of a finalized DTO, or builder requesting a `READ_ONLY` pre-check) without bottlenecking every turn through the lead orchestrator.
- **Direct Founder Messaging (`send_message`):** Any teammate or lead can escalate directly to the Founder channel on `ONE_WAY_DOOR` decisions, irreversible data/API risks, ambiguous product intent, or unresolvable resource deadlocks.
- **Zero-Polling Rule:** After sending an async message or spawning subagents via `invoke_subagent`, yield cleanly; the reactive mailbox wakes the recipient when replies arrive.

## 3. `TeammateIdle` & `TaskCompleted` Quality Gates
Two mandatory lifecycle gates prevent silent drop-offs and unverified completions:
- **`TeammateIdle` Gate:** Fires before a teammate transitions to idle. Verifies:
  1. No orphaned `in_progress` task locks remain held by the agent.
  2. Any modified `worktree` is clean or explicitly committed/handed off.
  3. A structured YAML status update was emitted via `send_message`.
- **`TaskCompleted` Gate:** Fires before a task flips to `completed`. Verifies:
  1. Empirical check command ran after the final edit (`run_command` exit `0`, zero skipped assertions).
  2. Independent verifier (`author != verifier`, e.g., `corp-vp-qa-reliability` or skeptic) attested `GO` when required by task policy.
  3. Gate-0 scan (`tqr_gate0_inspect` via `call_mcp_tool`) passed with zero trigger literals.

## 4. Three Execution Modes
Choose the execution runtime matching task durability and host surface:

| Mode | Entrypoint | Best For | Mechanics |
| :--- | :--- | :--- | :--- |
| **1. CLI Team Orchestrator** | `tqr team` | Local repo waves, CI-bound multi-agent runs, deterministic DAG leasing | Spawns headless teammates with Shared Task List locking, `TeammateIdle`/`TaskCompleted` hooks, and worktree isolation |
| **2. Workflow Graph Mode** | `run_workflow` (`agent_team_orchestrator`) | Repeatable state-machine pipelines with typed checkpoints | Executes the `agent_team_orchestrator` workflow graph with explicit stage transitions, retry budgets, and artifact persistence |
| **3. Live Swarm Channels** | `agy /swarm` channels | Interactive Antigravity sessions needing real-time steering | Runs live `agy` subagents (`invoke_subagent` / `manage_subagents`) connected over `send_message` peer channels + Founder thread |

## Standard Team Launch Checklist
1. Define the task DAG with explicit `blockedBy` edges and disjoint `write_set` arrays.
2. Select execution mode (`tqr team`, `run_workflow` `agent_team_orchestrator`, or `agy /swarm` channels).
3. Spawn teammates (`depth <= 2`) with explicit `tools`, `isolation`, and `maxTurns`.
4. Enforce `TeammateIdle` and `TaskCompleted` gates before closing the team wave.

## domain Prototypes Arsenal Bindings

Bound Track-3 domain prototypes (`#1..#63`) for this workflow:

| # | Prototype | Stage(s) | CLI Invocation |
| :-: | :--- | :--- | :--- |
| 1 | `toc-flow-profiler` | `decompose_dag` | `toc-flow-profiler analyze . --json` |
| 9 | `cogload-chronos-htop` | `decompose_dag` | `cogload-chronos-htop snapshot tasks.json --json` |
| 10 | `habitops-diff` | `verify_gates` | `habitops-diff diff desired.json actual.json --json` |
| 11 | `stigmergy-immunoreactive-guard` | `verify_gates` | `stigmergy-immunoreactive-guard scan . --json` |
| 15 | `meeting-entropy-pulse` | `decompose_dag` | `meeting-entropy-pulse evaluate meeting.json --json` |
| 19 | `aurelius-stoic-gate` | `verify_gates` | `aurelius-stoic-gate triage events.json --json` |
| 24 | `agent-handoff-cascade` | `wave_dispatch, handoff_reconcile` | `agent-handoff-cascade pack --budget 8000 --json` |
| 26 | `lats-bft-consensus-engine` | `consensus_quorum` | `lats-bft-consensus-engine quorum votes.json --json` |
| 34 | `kredo-constitution-veto-gate` | `veto_check` | `kredo-constitution-veto-gate check charter.json --json` |
| 38 | `strategos-sun-tzu-lencioni` | `team_health` | `strategos-sun-tzu-lencioni evaluate team.json --json` |
| 46 | `mirror-emotions-eq-weather` | `team_climate` | `mirror-emotions-eq-weather forecast log.json --json` |
| 49 | `miller-guillotine-paradox-focus` | `wip_gate` | `miller-guillotine-paradox-focus prune backlog.json --json` |
| 53 | `mycelium-desirepath-gestalt-graph` | `graph_route` | `mycelium-desirepath-gestalt-graph mine history.json --json` |
| 58 | `neural-intent-dere-codec` | `directive_encode` | `neural-intent-dere-codec encode directive.txt --json` |
