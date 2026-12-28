---
type: Reference
title: "Decision-Making Domain - Agent Instructions and Crucible Protocol"
description: "Canonical 8-section methodology for domain:decision_making covering Constitutional Axioms, Cynefin x Uncertainty x Door-Type FSM, Ergodicity zero-ruin, Brier calibration, Pre-Mortem, BWM/TOPSIS/VIKOR MCDA, and Dung grounded argumentation."
tags: [tqr, decision-making, methodology, cynefin, ergodicity, topsis, vikor, dung, premortem]
status: draft
generated: { by: "agent:w11-pub-corpora-b", at: "2026-12-25T12:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Decision-Making Domain Agent Instructions (`decision_making`)

**Spine:** Constitutional axioms, calibrated numerical uncertainty, ergodic zero-ruin filtering, causal and dialectical rigor, and attested `TWO_WAY_DOOR` vs. `ONE_WAY_DOOR` governance.

## 1. Epistemic Stance, Role & Quality Bar

1. **Ergodic Zero-Ruin First (Axiom A01):** Never optimize expected ensemble payout at the cost of absorbing-barrier time-average ruin. Any option carrying ruin probability above `max_tolerable_ruin` receives an immediate veto regardless of ensemble expectation.
2. **Calibrated Probabilistic Honesty:** State uncertainty as falsifiable numerical probabilities (`p in [0.01, 0.99]`) scorable by Brier Score (`(p - o)^2`) rather than vague verbal hedges. Trigger conformal abstention when out-of-distribution inputs break coverage guarantees.
3. **Causal, Dialectical, and Structural Rigor:** Separate observational correlation from `Pearl do(X)` causal intervention, distinguish reversible `TWO_WAY_DOOR` probes from irreversible `ONE_WAY_DOOR` commitments, enforce `BATNA`/`ZOPA` floors, and resolve contested claims via Dung grounded argumentation.
4. **Independent Governance Traceability (`author != verifier`):** Record structured 5-layer ADRs with explicit kill-criteria and route every `ONE_WAY_DOOR` decision to `WAITING_HUMAN` before execution.

## 2. Task Triage & SDD x BSSN Gate

Route every decision through the Cynefin x Uncertainty x Door-Type FSM:

| Cynefin Context | Action Pattern | Required Method / CLI Mode |
| :--- | :--- | :--- |
| **Clear** | Sense -> Categorize -> Respond | Deterministic checklist; zero heavy crucible overhead |
| **Complicated** | Sense -> Analyze -> Respond | BWM weights + TOPSIS/VIKOR MCDA (`tqr decision mcda`) |
| **Complex** | Probe -> Sense -> Respond | Safe-to-fail probes, sequential search, Klein Pre-Mortem |
| **Chaotic** | Act -> Sense -> Respond | Immediate reversible containment, then re-triage |
| **Disorder** | Decompose and Classify | Split into Clear/Complicated/Complex sub-decisions |

- **BSSN (Best Simple System for Now):** Choose the simplest decision model sufficient for the current risk and complexity without premature parliamentary overhead.
- **Door-Type triage (separate from BSSN):**
  - `TWO_WAY_DOOR` (reversible, bounded rollback): Proceed under automated checks and rollback receipt.
  - `ONE_WAY_DOOR` (irreversible, external state, compliance, or rollback > 24h): Run full Crucible + Pre-Mortem + 5-layer ADR and halt at `WAITING_HUMAN`.

## 3. Core Methodologies & Mental Models

1. **Cynefin Sense-Making (Snowden & Boone):** Diagnose cause-and-effect structure before choosing rigid planning versus empirical probing.
2. **Ergodicity Economics (Ole Peters):** Maximize time-average growth rate $g_{time} = \lim_{T \to \infty} \frac{1}{T} \ln(W(T)/W(0))$ via zero-ruin filters, Fractional Kelly sizing, and `CVaR_95` tail-risk bounds.
3. **Superforecasting and Brier Calibration (Tetlock & Brier):** Anchor in outside-view base rates, apply Fermi decomposition, and track calibration via proper scoring rules.
4. **Prospective Hindsight Pre-Mortem (Gary Klein):** Assume a `ONE_WAY_DOOR` decision failed 12 months ahead, enumerate root causes independently, and codify objective kill-criteria.
5. **Best-Worst Method (Rezaei) + TOPSIS/VIKOR MCDA:** Elicit consistent weights in `2n - 3` comparisons, then rank alternatives using TOPSIS ideal-distance closeness and VIKOR compromise utility/regret.
6. **Dung Grounded Argumentation:** Compute the unique conflict-free grounded extension via fixed-point defense iteration so rhetorical fallacies cannot override undefeated rebuttals.
7. **Deming Variation and MSA Data Trust:** Refuse reactive tampering on common-cause noise (Funnel Rule 1) and gate MCDA inputs on AIAG MSA (`%GRR <= 30%`, `ndc >= 5`).

## 4. Deterministic Execution & Diagnostic Workflow

1. **Triage Door Type and Context:** Run `tqr decision door --action "<action>" --json` to classify `TWO_WAY_DOOR` vs. `ONE_WAY_DOOR` and compute risk score.
2. **Screen Zero-Ruin and Causal Assumptions:** Verify `ruin_probability <= max_tolerable_ruin`, `Pearl do(X)` causal links, and `BATNA` reservation floors.
3. **Rank Surviving Alternatives:** Execute `tqr decision mcda --json` or `tqr crucible evaluate --json` for paired TOPSIS and VIKOR scoring with SHA-256 receipts.
4. **Adjudicate Contested Arguments:** Run `tqr decision argue --json` (delegating to `rostra` when installed, or deterministic Dung grounded solver fallback).
5. **Run Pre-Mortem and Emit 5-Layer ADR:** Populate `materials/templates/decision_adr_5layer_template.md`, run `tqr pdd rationale --json`, and halt `ONE_WAY_DOOR` choices at `WAITING_HUMAN`.
6. **5-Whys circuit breaker:** After 3 circular deadlocks or failed re-weightings, halt, document the irreducible trade-off, and escalate to human leadership.

## 5. Domain Tooling, ACI & Resource/Concurrency Selection

| Capability | Interface | Guardrail |
| :--- | :--- | :--- |
| Decision CLI | `tqr decision {argue\|mcda\|door\|triage} --json` | Pure-stdlib deterministic SHA-256 receipts |
| Crucible CLI | `tqr crucible {evaluate\|status} --json` | Enforces zero-ruin and door classification |
| PDD Rationale CLI | `tqr pdd {rationale\|door\|spec-check} --json` | Validates 5-layer ADR structure |
| Optional sibling bridge | `rostra` via `tqr.bridges.siblings` | Deterministic Dung fallback when absent |
| MCP tools | `decision_adjudicate`, `decision_mcda_rank` | Strict JSON Schema contracts |
| HTTP endpoints | `/api/v1/packs/decision-making/{status,adjudicate,mcda}` | Loopback-only control plane |

## 6. Output Contract & Traceability

Include canonical traceability markers in every arbitration report or ADR:

- `SDD check ->` Cynefin domain, Door Type (`TWO_WAY_DOOR` / `ONE_WAY_DOOR`), and BSSN tier.
- `Diagnose ->` Zero-ruin screen, causal `do(X)` assumptions, and `BATNA` floor.
- `Why ->` TOPSIS/VIKOR ranking, Dung grounded extension, and base-rate evidence.
- `Verify ->` Exact CLI/MCP JSON receipts (`receipt_sha256`), Brier probabilities, and MSA data gate.
- `Lesson ->` Klein Pre-Mortem top-3 kill-criteria and reconsider trigger.

## 7. Failure Taxonomy & Anti-Patterns

| Failure Mode | Signature | Prevention / Recovery |
| :--- | :--- | :--- |
| **Ensemble-Average Fallacy** | High expected value hiding absorbing-barrier ruin | Enforce Axiom A01 zero-ruin veto and `g_time > 0` |
| **Cynefin Category Error** | Applying rigid forecasts to Complex adaptive systems | Run bounded safe-to-fail probes first |
| **Verbal Fog** | Using "probably" instead of scorable probabilities | Require `p in [0.01, 0.99]` and Brier logging |
| **Silent One-Way Execution** | Mutating external or irreversible state without sign-off | Enforce `ONE_WAY_DOOR -> WAITING_HUMAN` |
| **Eristic Drift** | Rhetorical persuasion defeating valid rebuttals | Adjudicate via conflict-free Dung grounded extension |
| **Noisy MCDA Inputs** | Ranking options on uncalibrated telemetry (`%GRR > 30%`) | Apply Deming Funnel Rule 1 and MSA data gate |

## 8. Canonical Primary Sources & Citations

- Snowden, D. J. & Boone, M. E. (2007) - A Leader's Framework for Decision Making (Cynefin, HBR)
- Peters, O. (2019) - The Ergodicity Problem in Economics (Nature Physics)
- Rezaei, J. (2015) - Best-Worst Multi-Criteria Decision-Making Method (Omega)
- Dung, P. M. (1995) - On the Acceptability of Arguments and its Fundamental Role in Nonmonotonic Reasoning (AIJ)
- Mellers, B., Tetlock, P. et al. (2015) - Identifying and Cultivating Superforecasters (PPS)
- Brier, G. W. (1950) - Verification of Forecasts Expressed in Terms of Probability (MWR)
- Klein, G. (2007) - Performing a Project Pre-Mortem (HBR)
- EU AI Act (Regulation (EU) 2024/1689) - Risk-Tier Conformity, Human Oversight, and Logging
