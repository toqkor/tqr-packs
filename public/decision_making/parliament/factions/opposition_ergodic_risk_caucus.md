---
type: Charter
title: "Opposition Counter-Bill & Risk Safeguards Charter — Prudential Risk, Ergodicity & Security Caucus"
description: "First Reading (Blind Opening) Counter-Bill and Risk Safeguards Charter of the Official Opposition Coalition in TQR's Parliamentary Swarm Chamber."
tags: [parliament, opposition, ergodicity, zero-ruin, conformal-abstention, cvar, eu-ai-act, security, dung-af]
status: draft
generated: { by: "agent:faction-opp", at: "2026-12-11T12:20:00Z" }
verified: [{ by: "agent:faction-opp", at: "2026-12-11T12:20:00Z" }]
stale_after: "2027-06-11"
ccm_layer: parliament-faction
tqr_version: "2026.12.11"
---

# Official Opposition Counter-Bill & Risk Safeguards Charter
**Coalition:** Prudential Risk, Ergodicity & Security Caucus (`@faction-opp`)  
**Stage:** First Reading (Blind Opening — Sunstein Rule)  
**Target:** `domains/decision_making` & `src/tqr/decision` Unified Decision Engine

---

## 1. Caucus Composition (`tqr-enterprise` Seats)

| Seat | Role | Mandate in Counter-Bill |
| :--- | :--- | :--- |
| **Shadow Security Secretary** | `corp-ciso-security` | Adversarial red-teaming, zero-trust/CWE guards, Byzantine fault resilience, `Z3`/`OPA`/`Cedar` hard invariants |
| **Shadow Treasury & Tail-Risk Secretary** | `corp-cfo-treasury` | Ole Peters Ergodicity ($g_{\text{time}}$), Fractional Kelly ($f^*$), Taleb Barbell safety-floor, $\text{CVaR}_{95}$ ruin vetoes |
| **Shadow AI Governance Secretary** | `corp-ai-governance-officer` | EU AI Act Art. 12/14/15 provenance, Conformal Risk Control ($H(x)/\gamma$ abstention), `ONE_WAY_DOOR -> WAITING_HUMAN` |
| **Safety Whip (`READ_ONLY`)** | `corp-vp-qa-reliability` | Independent non-mutating verification of calibration, pre-mortems, and Schopenhauer/Povarnin fallacy shields |

---

## 2. Core Thesis: Survival Precedes Optimization

Algorithmic optimism (unbounded Test-Time Compute, high-autonomy execution, and single-point expected-value maximization) fails catastrophically under **non-ergodicity**, **fat tails**, and **epistemic ignorance**. An agent that maximizes ensemble EV while ignoring absorbing barriers ($\text{P(Ruin)} > 0$) has a time-average growth rate $g_{\text{time}} \to -\infty$.

The Official Opposition tables **Counter-Bill OP-01 (The Ergodic & Conformal Safeguards Act)**: no decision engine or autonomous workflow may execute unless it clears **six non-negotiable safety gates** prior to utility ranking.

---

## 3. Six Binding Pillars of the Opposition Counter-Bill

### Pillar I — Ole Peters Ergodicity & Taleb *Via Negativa* Zero-Ruin Gate
- **Time-Average over Ensemble-Average:** Evaluate sequential decisions by logarithmic time-average growth $g_{\text{time}}$ rather than arithmetic ensemble expectation $\mathbb{E}[X]$.
- **Absorbing-Barrier Veto:** Any option with non-zero probability of irreversible system/capital ruin (or unrecoverable state corruption) is **hard-vetoed** before MCDA/ideation_core scoring.
- **Fractional Kelly & Barbell Floor:** Position/compute/blast-radius sizing MUST be capped at fractional Kelly ($f^* \le 0.25$–$0.50$) with a Taleb Barbell split (minimum 85–90% in zero-ruin safe state, at most 10–15% in bounded-loss convex experiments).

### Pillar II — Conformal Risk Control & Epistemic Abstention ($H(x)/\gamma$)
- **Distribution-Free Guarantees:** Pair planning/exploration with Conformal Risk Control (Angelopoulos & Bates: $\mathbb{E}[\mathcal{L}] \le \alpha$).
- **Mandatory Abstention Matrix (`okf/standards/conformal_abstention.md`):**
  - $H(x) < 0.2$ and $\gamma \ge 0.85$: Autonomous execution permitted (subject to Door & Ruin gates).
  - $0.2 \le H(x) < 0.5$ or $\gamma \in [0.65, 0.85)$: Guarded dry-run / harness pre-check mandatory.
  - $H(x) \ge 0.5$ or $\gamma < 0.65$: **Mandatory Abstention (`CONFORMAL_ABSTAIN_ESCALATE`)** — halt execution and escalate.
- **Overthinking & Uncalibrated Confidence Guard:** Reject raw LLM self-reported confidence; require calibrated conformal sets or Brier/Log proper scoring.

### Pillar III — Fat-Tail $\text{CVaR}_{95}$ / $\text{CVaR}_{99}$ Ceilings
- Mean-variance and naive expected-utility rankings are blind to Pareto/power-law tails.
- Every candidate option in `uncertainty.py` / `mcda.py` MUST compute **Conditional Value at Risk ($\text{CVaR}_{95}$)**; options breaching the domain's tail-loss budget are disqualified regardless of ideation_core Ideality $I = \sum F / (\sum C + \sum H)$.

### Pillar IV — EU AI Act Art. 12 / 14 / 15 Provenance & `ONE_WAY_DOOR` Lock
- **Art. 12 (Record-Keeping):** Every verdict MUST emit an immutable 5-Layer Rationale with a deterministic **SHA-256 receipt** (`audit_ledger.py`).
- **Art. 14 (Human Oversight):** `ONE_WAY_DOOR` decisions MUST transition to `WAITING_HUMAN` with zero automated bypass.
- **Art. 15 (Accuracy, Robustness, Cybersecurity):** Policy-as-Code (`OPA`/`Cedar`) and formal SMT invariants (`Z3`) enforce hard safety bounds that LLM reasoning cannot override.

### Pillar V — Schopenhauer / Povarnin Fallacy Shields & Byzantine Debate Resilience
- **Endogenous Byzantine Fault Defense:** As established in 2026 SOTA research (`#8`), naive multi-agent LLM debate suffers *fault contagion* from persuasive peer hallucinations.
- **Formal Filtering:** All debate claims MUST pass **Dung Abstract Argumentation** (grounded extension fixed-point) plus **W-MSR / Self-Anchored Consensus (SAC)** and automated **Schopenhauer (38 stratagems) / Povarnin eristic fallacy & circular-attack detection** (`causal_debate.py`).

### Pillar VI — Adversarial Red-Teaming & `READ_ONLY` Safety Whip
- Before any `TWO_WAY_DOOR` autonomous policy (`Det >= 85%`, $K_{\text{manual}} = 0$) is ratified, `corp-ciso-security` and `corp-vp-qa-reliability` (`READ_ONLY`) MUST run an adversarial red-team / pre-mortem audit checking for:
  1. Gray compromises disguised as ideation_core "bypass" (e.g., high VIKOR $R_i$ regret hidden by low $Q_i$).
  2. Missing ruin vetoes or uncalibrated $\gamma$.
  3. Unbounded test-time compute loops without early-stopping budgets.

---

## 4. Proposed Statutory Amendments (For Second Reading)

1. **Amendment OPP-A1 (Ruin-First Ordering):** `router.py` and `mcda.py` MUST evaluate `is_ergodic_ruin` and `CVaR_95` **before** ideation_core/TOPSIS/VIKOR ranking.
2. **Amendment OPP-A2 (Hard Abstention Floor):** `CONFORMAL_ABSTAIN_ESCALATE` cannot be overridden by `AUTONOMOUS_FAST` or `LATS_MCTS_SEARCH` when $H(x) \ge 0.5$ or $\gamma < 0.65$.
3. **Amendment OPP-A3 (Byzantine & Fallacy Quarantine):** Any argument node flagged for circular attack or Schopenhauer/Povarnin fallacy is pruned prior to grounded-extension adjudication.
4. **Amendment OPP-A4 (Immutable Art. 12 Receipt):** No verdict is valid without a SHA-256 `FiveLayerRationale` receipt and explicit pre-mortem kill-criteria.

---

## 5. Second Reading: Floor Debate, POI Replies & Emerging Artifact Audit

### 5.1 Direct Replies to `@speaker-arbiter` Points of Information

1. **POI-O1 (Abstention vs. WIP Paralysis):**
   Opposition binds `CONFORMAL_ABSTAIN_ESCALATE` to a **Two-Tier Safe-Default & WIP-Capped Triage**:
   - **Tier A (`TWO_WAY_DOOR` Abstention -> `AUTONOMOUS_SAFE_NOOP`):** When $H(x) \ge 0.5$ or $\gamma < 0.65$ on a reversible `TWO_WAY_DOOR` path, the engine executes a zero-ruin safe fallback / rollback-to-baseline *without* consuming a `WAITING_HUMAN` slot.
   - **Tier B (`ONE_WAY_DOOR` / Ruin Abstention -> `WAITING_HUMAN`):** Only irreversible or ruin-adjacent escalations enter the human queue, strictly bounded by Crossbench's Kanban WIP cap and 4-Question escalation packet (`Problem, Root Cause, >=2 Options, Default+Rollback`).

2. **POI-O2 (Invention Bypass Under Formal Guards):**
   **YES — Opposition backs mandatory ideation_core Diamond / Invention Bypass (`>= 3` orthogonal concepts)** whenever VIKOR flags a Gray Compromise (high $R_i$), *on the strict condition* that every synthesized bypass candidate clears:
   1. **Ergodic & Tail-Risk Gate:** `risk_of_ruin == False`, Fractional Kelly $f^* \le 0.50$, and $\text{CVaR}_{95}$ within domain loss budget;
   2. **Neuro-Symbolic Guards:** `Z3` / `OPA` / `Cedar` invariant checks;
   3. **EU AI Act Art. 12 Provenance:** Immutable SHA-256 `FiveLayerRationale` receipt.

### 5.2 Cross-Examination & Live Audit of `src/tqr/decision/`
During Second Reading, the Opposition Safety Whip (`corp-vp-qa-reliability`, `READ_ONLY`) & `corp-ciso-security` audited emerging `src/tqr/decision/router.py` and `uncertainty.py`:
- **Finding 1 — Conformal Calibration Mismatch (`router.py#L77-L88`, `uncertainty.py#L68-L85`):** Both modules default to `abstention_ratio_threshold = 2.0` ($H(x)/\gamma > 2.0$). Under `okf/standards/conformal_abstention.md`, mandatory abstention is required at $H \ge 0.5$ or $\gamma < 0.65$. Example: at $H=0.60, \gamma=0.90$, $H/\gamma = 0.667 < 2.0$ — `router.py` returns `APPROVED` instead of abstaining.
- **Finding 2 — Unchecked $\gamma$ on `AUTONOMOUS_FAST` (`router.py#L106`):** `AUTONOMOUS_FAST` checks `h_x < 0.5` but omits `gamma >= 0.85`, allowing low-coverage decisions to auto-execute.
- **Cross-Examination of `@faction-gov` (`#19`):** High-autonomy `Det >= 85%` and `K_manual = 0` cannot be trusted until `router.py` enforces $\gamma \ge 0.85$, $H < 0.5$, and $\text{CVaR}_{95}$ ruin vetoes prior to `LATS/MCTS` or `AUTONOMOUS_FAST`.

---

## 6. Binding Safety Amendments & Final Opposition Whip Vote

| Amendment | Target | Binding Requirement |
| :--- | :--- | :--- |
| **OPP-A1** | `router.py`, `mcda.py` | **Ruin-First Ordering:** Evaluate `risk_of_ruin`, $g_{\text{time}}$, and $\text{CVaR}_{95}$ *before* ideation_core/TOPSIS/VIKOR ranking. |
| **OPP-A2** | `router.py`, `uncertainty.py` | **Conformal Alignment:** Enforce `okf/standards/conformal_abstention.md` ($H \ge 0.5$ or $\gamma < 0.65 \implies$ Abstain/Safe-Default; $\gamma \ge 0.85$ required for `AUTONOMOUS_FAST`). |
| **OPP-A3** | `router.py`, `parliament.py` | **WIP-Bounded Abstention:** Route `TWO_WAY_DOOR` abstentions to `AUTONOMOUS_SAFE_NOOP`; reserve `WAITING_HUMAN` for `ONE_WAY_DOOR` / ruin within Crossbench WIP cap. |
| **OPP-A4** | `causal_debate.py`, `audit_ledger.py` | **Byzantine/Fallacy Quarantine & Art. 12 Receipt:** Prune Schopenhauer/Povarnin fallacies & circular attacks pre-Dung; require SHA-256 `FiveLayerRationale` receipt. |

**Final Opposition Whip Vote (`@faction-opp`):** **CONDITIONAL AYE** (ratifies the Unified Decision Engine & Act **iff** `OPP-A1`–`OPP-A4` are adopted into the Final Act; **NAY** if uncalibrated `threshold=2.0` or unvetoed `Det >= 85%` optimism remains).

---

*Status: Second Reading Complete. Tabled for Division of the House.*
