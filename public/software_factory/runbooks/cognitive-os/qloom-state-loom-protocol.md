---
type: Runbook
title: "RB-COG-10: QLOOM/1.0 State Loom & Handoff Protocol"
description: "Operational runbook for authoring, verifying, projecting (L0-L4), and chaining QLOOM/1.0 packets across agents, hooks, and /swarm workspaces."
tags: [okf, ccm, cognitive-os, qloom, quipu, handoff, concurrency, security]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-14T22:25:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-14T22:25:00Z" }
stale_after: "2027-05-14"
ccm_layer: runbooks
domain: coding
subdomain: cognitive-os
tqr_version: "2026.11.13"
---

# RB-COG-10: QLOOM/1.0 State Loom & Handoff Protocol

## Purpose
Establish deterministic, verifiable context handoffs between sessions, subagents, and `/swarm` workers using `QLOOM/1.0` (`.qloom`) instead of lossy freeform summaries.

## When to Use (`QLOOM` vs `QUIPU` vs `convergence_engine` vs Markdown)
- **`QLOOM` (`L2`)**: Task handoffs to `invoke_subagent` or `/swarm` workers needing `@charter`, clean `T0`/`T1` relations, `@weave`, and `@contracts`.
- **`QLOOM` (`L0`)**: Compact coordinator status pings or hook-carried state (`<= 8000` chars) preserving `parent="quipu-..."` lineage.
- **`QLOOM` (`L4` / `L3`)**: Full cross-session epic checkpoints (`L4` keeps ExpeL `superseded` history; `L3` keeps active state + `@vault`).
- **`QUIPU/1.0` (`.quipu`, `tqr.quipu`)**: General structured data, configs, and tabular payloads requiring comments, Top-Cord arithmetic parity (`^count`/`^sum`), `~Z`/`~S`, and `@T0..@T3` provenance; bridgeable into `QLOOM` via `tqr.triad` (`quipu_to_qloom_lattice`).
- **`convergence_engine/4.0` (`.convergence_engine`, `tqr.convergence_engine`)**: Dense symbolic signal compression attached optionally to `QLOOM` `@pulse.convergence_engine` (`attach_convergence_engine_to_qloom`).
- **`quipu` (`create_quipu_attestation` / `ToolFilamentThread`)**: Fast SHA-256 stamp for a single artifact or intra-turn tool-window tracking without building 6 planes.
- **Plain Markdown**: Human-facing answers and summaries (never emit raw `.qloom` wire directly to end users unless requested).

## Standard Operating Procedure

### 1. Emit or Compile a Canonical Packet
1. Build a `QloomDocument` AST or author `.qloom` wire with `~= QLOOM/1.0`, the six typed planes (`@charter`, `@lattice`, `@weave`, `@contracts`, `@vault`, `@pulse`), and trailing `=~` seal.
2. Never place untrusted web fetches, raw logs, or user HTML directly inside `@charter`, `@contracts`, or `T0`/`T1` rows. Store hashes and URIs in `@vault` (`tier=T2|T3`) so `LAW_04_TAINT_LATTICE` blocks accidental promotion.
3. For every `node` in `@weave`:
   - Assign `spin=Z` (read-only) with `W={}` or `spin=S` (mutation) with explicit file paths in `R={...}` and `W={...}`.
   - Use `mode=share` only when all concurrent `pending`/`active` nodes are disjoint or ordered via `deps=[...]`. Use `mode=branch` if paths overlap.
4. For every clause in `@contracts`, declare `witness_argv` as a safe `list[str]` command without shell interpreters or metacharacters (`LAW_03_SAFE_ARGV`).

### 2. Verify All 8 Static Laws Before Dispatch
Run the local verifier via CLI or Python SDK:
- **CLI:**
  ```text
  tqr qloom verify --file state.qloom --json
  ```
- **Python SDK (`gemini-env`):**
  ```python
  from tqr import TqrClient

  client = TqrClient()
  report = client.qloom.verify(wire_text)
  assert report["verdict"] == "VERIFIED", report["findings"]
  ```
- Fix any `findings` until `findings_count == 0` (`LAW_01`–`LAW_08` green) and wire size remains under `8,000` chars (`MAX_HOOK_OUTPUT_CHARS`, `DOU-62577`).

### 3. Project Onto Target CCM Disclosure Tier (`L0` – `L4`)
Before sending state across a subagent or hook boundary, project downward to minimize token consumption while preserving Quipu parent provenance (`parent="quipu-<12hex>"`):
- `L0` (coordinator status ping): `bin/tqr qloom project --file state.qloom --tier L0`
- `L2` (isolated worker task brief with DAG + PDD contracts, excluding `@vault` and `superseded` claims): `--tier L2`
- `L4` (full audit archive): `--tier L4`

### 4. Combine `ToolFilamentThread`, `quipu`, and `QLOOM` in Python
```python
from tqr import TqrClient, ToolFilamentThread, dump_qloom
from tqr.qloom.verifier import sample_qloom

thread = ToolFilamentThread(sequence=[("search", "SANDBOX_COMPUTE"), ("patch", "MUTATION_PREPARE")])
_, filament_signal = thread.step(1)

client = TqrClient()
receipt = client.batteries.invoke("quipu", {"payload": "auth.py", "signer": "worker-1"})
doc = sample_qloom()
doc.pulse.filament = filament_signal
wire_l4 = dump_qloom(doc, recompute_seal=True)
report = client.qloom.verify(wire_l4)
assert report["verdict"] == "VERIFIED" and receipt["knot_id"].startswith("quipu-")
```

## Troubleshooting Quick Reference
| Failure Code | Cause | Remediation |
| :--- | :--- | :--- |
| `LAW_01_KNOT_SEAL` | Body edited without re-sealing | Run `bin/tqr qloom compile --file state.qloom` to refresh `=~` |
| `LAW_04_TAINT_LATTICE` | `T0`/`T1`, clause, or focus points to `T2`/`T3` or `@vault` | Upgrade source through verified evidence or remove pointer |
| `LAW_05_SPIN_AND_BERNSTEIN` | `Z` node writes files, `mode=inherit` writes, or `mode=share` race | Add `deps=[...]` edge, switch to `S` spin, or set `mode=branch` |
| `LAW_07_STE_AND_CEILING` | Passive voice/fluff or wire > `8000` chars | Simplify prose or project packet down to `L0`/`L1`/`L2` |

## References
- Practical & Quipu Synergy Guide: `docs/QLOOM_QUIPU_GUIDE.md`
- Triad Architecture Guide: `docs/TRIAD_ARCHITECTURE_GUIDE.md`
- Standard: `qloom_state_dialect.md`
- Runtime Skills: `skills/qloom/SKILL.md` · `skills/quipu/SKILL.md` · `skills/convergence_engine/SKILL.md`
- Formal Spec: `docs/QLOOM_SPECIFICATION.md`
