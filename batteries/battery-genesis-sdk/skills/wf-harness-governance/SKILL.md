---
type: Skill
name: wf-harness-governance
title: "Wf Harness Governance"
description: "Core harness and governance audit workflow inspecting hooks_and_sync, okf_bundle, or evals_canary scopes with bounded drift reconciliation, dialectical risk gating, and QUIPU witness sealing."
status: draft
tags: [tqr, skill, battery-genesis-sdk]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Workflow: `core_harness_governance`

## Metadata & Executive Owner
- **Workflow ID:** `core_harness_governance`
- **Plugin:** `tqr-wf-core` (`optional: false`)
- **Domain / Overlap Group:** `evals_governance` / `governance`
- **Executive Owner:** `corp-cto-architect`
- **Entry Stage:** `intake` -> **Exit Stage:** `done` (`exit_status: "completed"`)

## Shared vs Independent Bricks

| Category | ID / Stage | Purpose |
| :--- | :--- | :--- |
| **Shared Brick** | `stage0_intake` (`intake`) | Normalizes target & audit scope (`stage0_validated=True`). |
| **Shared Brick** | `dialectical_risk_gate` (`risk_gate`) | Validates `TWO_WAY_DOOR` vs `ONE_WAY_DOOR` governance impact (`risk_checked=True`). |
| **Shared Brick** | `quipu_witness_seal` (`witness_seal`) | Records deterministic SHA-256 governance receipt (`sealed=True`). |
| **Independent Step** | `route_audit_scope` | 3-way branch dispatcher on `audit_scope`. |
| **Independent Step** | `audit_hooks_and_sync` | Inspects hook lifecycle budgets, parity matrices, and sync drift. |
| **Independent Step** | `audit_okf_bundle` | Verifies OKF merkle manifest, PBOM integrity, and standards links. |
| **Independent Step** | `audit_evals_canary` | Evaluates canary regression benchmarks and harness telemetry scorecards. |
| **Independent Loop** | `drift_convergence` | Reconciles detected governance drift items up to `max_iterations=2`. |

## Invariants, Branches & Bounded Convergence

### Entry & Exit Invariants
- **Entry (`inv_valid_door_type`):** `door_type == None or door_type in ('TWO_WAY_DOOR', 'ONE_WAY_DOOR')` (`on_fail: halt_human_gate`).
- **Exit (`inv_stage0_validated`):** `stage0_validated == True` (`on_fail: fail_invariant`).
- **Exit (`inv_risk_checked`):** `risk_checked == True` (`on_fail: halt_human_gate`).
- **Exit (`inv_witness_sealed`):** `sealed == True` (`on_fail: fail_invariant`).

### `if / elif / else` Branch (`route_audit_scope`)
```text
if audit_scope == 'hooks_and_sync' -> audit_hooks_and_sync
elif audit_scope == 'okf_bundle'   -> audit_okf_bundle
else                               -> audit_evals_canary
```
All three branches merge into `drift_convergence` -> `risk_gate` -> `witness_seal`.

### Bounded `while` Convergence Loop (`drift_convergence`)
- **Exit Predicate:** `drift_count == 0`
- **Bounds:** `max_iterations = 2`, `circuit_breaker_strikes = 2`
- **Step Action:** `reconcile_governance_drift` (`while drift_count > 0 and iteration < max_iterations`) until `drift_count == 0` or the 2-iteration cap is reached.

## Execution Interfaces

### 1. TQR CLI (`--dry-run --json`)
```bash
tqr workflow validate core_harness_governance --json
tqr workflow run core_harness_governance --dry-run --json \
  --args '{"audit_scope":"okf_bundle","target":"workspace","drift_count":1,"door_type":"TWO_WAY_DOOR"}'
```

### 2. Antigravity `run_workflow` Script
- **Script Path:** `workflows/core_harness_governance/agy_runner.py`
- **Entrypoint:** `async def run_core_harness_governance(workflow_args: dict[str, Any]) -> dict[str, Any]` (invoked via `asyncio.run(main())` reading global `args`).
- **Execution Flow:**
  1. `phase("stage0_intake")` + `if/elif/else` scope audit (`_AUDIT_FINDINGS_SCHEMA`, `model="flash"`).
  2. `phase("parallel_verification")` via `await parallel(targets, ...)` verifying each target (`_CHECK_SCHEMA`).
  3. `phase("drift_convergence")` bounded `while drift_count > 0 and iteration < 2` loop.
  4. `phase("dialectical_risk_gate")` and `phase("quipu_witness_seal")` returning structured audit verdict.

## domain Prototypes Arsenal Bindings

Bound Track-3 domain prototypes (`#1..#63`) for this workflow:

| # | Prototype | Stage(s) | CLI Invocation |
| :-: | :--- | :--- | :--- |
| 2 | `flake-chaos-gate` | `audit_evals_canary` | `flake-chaos-gate audit tests --json` |
| 8 | `pkm-myelin-gc` | `audit_okf_bundle` | `pkm-myelin-gc sweep ./vault --json` |
| 11 | `stigmergy-immunoreactive-guard` | `audit_hooks_and_sync` | `stigmergy-immunoreactive-guard scan . --json` |
| 16 | `thymus-api-immune-waf` | `audit_evals_canary` | `thymus-api-immune-waf inspect payload.json --self-profile self.json --json` |
| 19 | `aurelius-stoic-gate` | `intake` | `aurelius-stoic-gate triage events.json --json` |
| 23 | `curator-bm25-sieve` | `audit_okf_bundle` | `curator-bm25-sieve filter candidates.json --golden golden.json --json` |
| 25 | `agent-ready-completion-gate` | `audit_harness` | `agent-ready-completion-gate audit . --json` |
| 28 | `code-stratigraph-tectonics` | `audit_tech_debt` | `code-stratigraph-tectonics analyze . --json` |
| 29 | `codeorphan-deadcode-apoptosis` | `prune_deadcode` | `codeorphan-deadcode-apoptosis scan src --json` |
| 31 | `pyrisk-evopip-kantian-audit` | `license_audit` | `pyrisk-evopip-kantian-audit audit pyproject.toml --json` |
| 33 | `thermo-wavelet-chronos-cache` | `context_compact` | `thermo-wavelet-chronos-cache compress series.json --json` |
| 34 | `kredo-constitution-veto-gate` | `constitution_gate` | `kredo-constitution-veto-gate check charter.json --json` |
| 35 | `epistemic-redteam-anomaly-sentry` | `redteam_audit` | `epistemic-redteam-anomaly-sentry scan src --json` |
| 42 | `echo-inverse-luhmann-shoshin` | `okf_blindspots` | `echo-inverse-luhmann-shoshin scan vault.json --json` |
| 51 | `kintsugi-chaos-neznaiko-resilience` | `shell_safety` | `kintsugi-chaos-neznaiko-resilience lint-shell script.sh --json` |
| 53 | `mycelium-desirepath-gestalt-graph` | `desire_paths` | `mycelium-desirepath-gestalt-graph mine history.json --json` |
| 58 | `neural-intent-dere-codec` | `intent_bind` | `neural-intent-dere-codec encode directive.txt --json` |
| 60 | `spotcom-tacit-skill-marketplace` | `skill_lint` | `spotcom-tacit-skill-marketplace lint-skill SKILL.md --json` |
| 61 | `dehabit-scarcity-focus-firewall` | `pkm_sync` | `dehabit-scarcity-focus-firewall sync vault_a vault_b --json` |
| 63 | `symbiotic-clinical-protocol-qa` | `protocol_qa` | `symbiotic-clinical-protocol-qa verify bundle.json --json` |
