---
type: Skill
name: parallel-agent-orchestration
title: "Parallel Agent Orchestration"
description: "Enforce Agent Orchestration Map, two-level parallelism, capability tiers, Bernstein file disjointness, and host mappings across AI coding agents."
status: draft
tags: [tqr, skill, battery-multi-agent]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Parallel Agent Orchestration

Use this skill for multi-step work on any AI agent host.
Follow these six vendor-agnostic laws in strict order.

## Law 1: Agent Orchestration Map

Build an Agent Orchestration Map before you start multi-agent work.
For Type I/II playbooks, prefer a single generalist map (`author` + `READ_ONLY` `verifier`).
When multi-agent dispatch is justified, list each stage, agent role, capability tier, and disjoint write path.
Name one verification gate for each stage.
Present the map concisely before you spawn workers.

## Law 2: Two-Level Parallelism and Capability Tiers

Run independent tasks concurrently in parallel waves.
Split large tasks into independent intra-task shards.
Pass the immutable root specification directly to each shard.
Normalize shard outputs idempotently to prevent drift and token bloat.
Cap subagent nesting at two levels (`root -> lead -> shard`).
Stop depth-two workers from spawning child agents.
Assign each worker to one vendor-agnostic capability tier:

- `local-edge`: Run bounded local checks and small transforms within strict context limits.
- `fast-worker`: Run parallel discovery scouts and independent implementation shards.
- `frontier-reasoning`: Run architecture, planning, synthesis, and complex debugging.
- `cross-family-verifier`: Run independent adversarial review using a distinct model family.

## Law 3: Role Boundaries, Generalist Default, and Handoff Tax

For Type I and Type II playbooks, default to **one generalist agent + one independent `READ_ONLY` verifier** (`author != verifier`).
Run `Discovery`, `Plan`, and `Execute` inside a single coherent generalist context without forced multi-role virtual-employee handoffs.
Never assign an author role to verify its own output (`author != verifier`).
Split work across additional agents only when structurally justified by one of:

1. **Parallel Disjoint Writes (`parallel_disjoint_slice`):** Concurrent workers modifying strictly disjoint `write_set` paths (`W_i cap W_j = empty`) or isolated workspaces.
2. **Permission, Data, or Black-Box Boundaries (`permission_boundary`):** Distinct `permission_scope`, credential isolation, or holdout boundaries.
3. **Independent Verification (`independent_verification`):** Cold `READ_ONLY` or holdout QA verification (`author != verifier`).

Reject `unjustified_role_silo` (`CONWAY_VIRTUAL_EMPLOYEE_HANDOFF`) chains where non-parallel writers hand off sequentially within the same `permission_scope`, and audit handoff tax with `battery_multi_agent_check(handoff_steps=...)` or `team-fleet audit-topology`.

## Law 4: Bernstein File Disjointness

Enforce strict write disjointness across concurrent agents (`W_i cap W_j = empty`).
Assign each parallel writer a disjoint file set or an isolated workspace.
Never run two concurrent writers on the same file or state slice.
Run read-only verification agents only after parallel write waves finish.

## Law 5: Ambiguity, Security, and Budget Gate

Clarify ambiguous requirements with the user before implementation.
Ask the user before any destructive, irreversible, or external action.
Never leak secrets, tokens, bot credentials, or personal data.
Reject `shell=True`, unapproved copyleft dependencies, and unpinned downloads.
Keep every hook output at or below 8,000 characters.

## Law 6: Vendor-Agnostic Host Mapping

Apply the same orchestration laws on every host runtime.

| Host Runtime | Parallel Dispatch Mechanism | Static Rule or Hook Entry |
| :--- | :--- | :--- |
| **Antigravity CLI** | `invoke_subagent`, `Workspace="share"` | `hooks.json` (`SessionStart`, `PreInvocation`) |
| **Claude Code** | `Agent` tool, parallel subagent calls | `.claude/settings.json` (`SessionStart`, `UserPromptSubmit`) |
| **Codex** | `.codex/config.toml` multi-agent threads | `AGENTS.md` |
| **Cursor** | Background or parallel Composer agents | `.cursor/rules/tqr.mdc` |
| **Generic MCP / CLI** | `ConcurrencyGate`, `render_orchestration_rule_block()` | `CONVENTIONS.md` / `.windsurfrules` |

## Execution Checklist

1. Check requirement clarity and safety constraints first.
2. Publish the Agent Orchestration Map with `W_i cap W_j = empty`.
3. Launch parallel `fast-worker` discovery shards (`depth <= 2`).
4. Run disjoint write shards in parallel waves.
5. Run `cross-family-verifier` checks after write waves finish.

## Hook Integration

Run `tqr-hook hook orchestration-session` at session start.
Run `tqr-hook hook orchestration-preinvocation` once per session on first prompt.
Use `render_orchestration_rule_block()` for hookless host rule exports.
