---
type: Architecture
title: "Formal Model Checking, Loop Engineering, Guides-vs-Sensors & Unbundled PR Control"
description: "L3 synthesis of 6 engineering-rigor mechanisms into tqr.factory v2027 (AC-13..AC-18): multi-actor formal verification, clean-context loop engineering, 4-rung mistake ratchet, fail-closed unbundled PR control, per-change Deploy SRE, and Proof-of-Engineering."
tags: [software_factory, architecture, formal_checking, loop_engineering, sensors, pr_control, deploy_sre, shapiro_ladder, proof_of_engineering, tqr]
status: draft
generated: { by: "agent:docs-holdout-arch", at: "2026-12-18T00:15:00Z" }
verified: []
stale_after: "2027-06-18"
x-tqr-ccm-layer: L3
x-tqr-domain: software_factory
---

# Formal Loops, Sensors & Unbundled PR Control (`tqr.factory` v2027)

**Core Thesis:** Scaling AI coding throughput without compounding comprehension debt requires closing six verification gaps across formal concurrency, iterative loop hygiene, deterministic mistake ratcheting, fail-closed PR control, per-change deploy telemetry, and cryptographic Proof-of-Engineering (`AC-13..AC-18`, Spec `§3.4..§3.6`).

---

## 1. Formal Model Checking (`AC-13` — `Find -> Replay -> Fix -> Deliberate Break`)

Single-actor unit tests leave concurrent interleavings, TOCTOU lock races, and speculative queue rebases unchecked.
- **Multi-Actor Requirement (`min_actors >= 2`):** Every concurrent state machine or lock protocol model MUST simulate at least two interleaved actors (`tqr factory formal-check --demo-race --json`).
- **Four-Step Closed Loop:**
  1. **Find:** Bounded state exploration uncovers an invariant-violating interleaving trace.
  2. **Replay:** Deterministic trace replay reproduces the counterexample against the runtime code.
  3. **Fix:** Engineers patch the race or transition guard without relaxing invariant assertions.
  4. **Deliberate Break:** The patch is fault-injected or reverted in a negative check to confirm the model and regression check actually catch the defect before closing.
- **Staleness Guard:** Model specifications bind to target file SHA-256 digests and mtimes; any unverified source drift marks the formal check stale and fails closed.

---

## 2. Loop Engineering (`AC-14` — Clean Contexts, `LIVING_MEMORY.md` & `3/3` Rubrics)

Long-running agent loops suffer context rot above `128k` tokens and noisy heuristic drift across retries (`tqr factory loop-doctor`).
- **`LIVING_MEMORY.md`:** Cross-epoch failure lessons, invariants, and discovered constraints live in a curated external file (`LIVING_MEMORY.md`) rather than accumulating inside chat transcripts.
- **Clean Subagent Contexts:** Every loop epoch spawns a fresh subagent window bounded below the `GDM-MRCRv2` inflection point.
- **`<= 250`-Word Output Discipline:** Subagent handoff summaries stay at or below `250` words so downstream evaluators read signal rather than verbose prose.
- **3-Tier Binary Rubric (`3/3` Multi-Trial):** Agentic targets promote only after passing all three binary tiers (Deterministic Sensors, Behavioral Holdouts, Spec Alignment) in `3/3` independent consecutive trials.

---

## 3. Guides vs Sensors & 4-Rung Mistake Ratchet (`AC-15`)

Prose instructions decay silently; deterministic sensors fail loudly before merge.
- **4-Rung Mistake Ratchet Precedence:**
  1. **Rung 1 — Type / Lint / Test:** Compiler, static analyzer (`mypy --strict`, `ruff`), or deterministic unit/property test.
  2. **Rung 2 — Hook / CI:** Pre-tool/pre-commit lifecycle hook, `okf_ccm_lint`, or CI gate outside the builder's write set.
  3. **Rung 3 — `AGENTS.md`:** Concise repository routing guide when no deterministic sensor is feasible.
  4. **Rung 4 — Prompt:** Ephemeral task prompt (lowest durability; never relied upon for recurring invariants).
- **`AGENTS.md <= 100` Lines Budget:** Keeping `AGENTS.md` at or under `100` lines prevents guide bloat and forces recurring defects up the ratchet into Rungs 1–2.

---

## 4. Unbundled PR Control & Fail-Closed `GateRunStatus` (`AC-16`)

Bundled CI checks obscure which gate actually ran and allow rate-limited or skipped checks to slip through (`tqr factory pr-control --demo --json`).
- **Fail-Closed `GateRunStatus`:** Only `PASSED` authorizes merge. `NOT_RUN`, `RATE_LIMITED`, `TIMEOUT`, `SKIPPED`, and `ERROR` all evaluate as blocking failures.
- **2-Factor Sensitive-Path Gate:** Modifications touching `auth`, `security`, `db`, `migrations`, `secrets`, `.factory`, `specs`, or `tests` require both (a) green deterministic sensors and (b) explicit independent human/verifier approval (`WAITING_HUMAN`).
- **Bounded Stacked Promotion (`<= 5` Changes):** Batch or stacked PR promotions cap at `<= 5` changes per batch so Andon `NNFC` isolation and root-cause bisection stay deterministic.

---

## 5. Per-Change Deploy SRE, PerfHarness, Sevbot & Shapiro L0–L5 (`AC-17`)

Post-merge observability closes the loop between PR acceptance and production reliability (`tqr factory deploy-sre`).
- **Per-Change Telemetry Attribution:** `PerChangeDeploySRE` and `PerfHarness` bind latency, error-budget, and resource deltas to exact `(change_id, feature_flag)` pairs.
- **Safe-by-Default `Sevbot` (`auto_execute=False`):** Automated triage synthesizes incident hypotheses, rollback plans, and flag-kill recommendations without autonomous production mutations (`WAITING_HUMAN` gate).
- **Shapiro `L0–L5` Autonomy Ladder:** Tracks production lines from `L0` (Spicy Autocomplete), `L1` (Coding Intern), `L2` (Junior Dev), `L3` (Dev as Manager), `L4` (Dev as PM), to `L5` (Dark Factory), gating upward progression on verified holdouts, `3/3` rubrics, and clean deploy SRE telemetry.

---

## 6. Proof-of-Engineering & Air-Gapped Tier-1 Holdout Vault (`AC-18`)

As AI-generated resumes and unverified PR volume flood engineering pipelines, credible teams distinguish signal through cryptographic verification artifacts.
- **Verification Systems Engineer Provenance:** Every promoted slice pairs signed `EvidenceBundle` SHA-256 digests (`UTRE` + `SROS` + `OpenLineage` + external `HoldoutOracle` verdict + explicit unverified scope) with immutable `QUIPU/2.0` witness receipts proving `author != verifier` separation.
- **Air-Gapped Tier-1 Holdout Vault (`~/.local/share/tqr/holdout_vault/`):** Hardened `700`/`600` external oracle store pinning `TestLockManifest` SHA-256 digests (`locks/{email_delivery_sdk,smtp_service,editorial_corpus}_test_lock.json`) and exposing ONLY opaque scenario IDs (`MJ-H1..H4`, `MG-H1..H5`, `editorial_corpus-H1..H4`) plus pass/fail booleans so builder agents cannot game or inspect assertion internals.
