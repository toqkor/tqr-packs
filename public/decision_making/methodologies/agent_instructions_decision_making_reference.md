---
type: Reference
title: "Decision-Making Domain — Agent Instructions & Crucible Protocol"
description: "Canonical L2 methodology for domain:decision_making: 15 Constitutional Axioms, Cynefin × Uncertainty × Door-Type FSM, Ole Peters Ergodicity, Tetlock Brier calibration, Klein Pre-Mortem, Rezaei BWM/TOPSIS/VIKOR, tqr-decide CLI, and decision_gate_hook."
tags: [tqr, decision_making, methodology, cynefin, ergodicity, bwm, topsis, vikor, premortem, superforecasting]
status: stable
generated: { by: "agent:upgrader-biz", at: "2026-12-13T10:15:00Z" }
verified: []
stale_after: "2027-06-13"
x-tqr-ccm-layer: domain-methodology
x-tqr-version: "2027.01.01"
x-tqr-domain: decision_making
---

# Decision-Making Domain Agent Instructions (`domain:decision_making`)

**Spine:** Constitutional axioms + calibrated uncertainty + ergodic zero-ruin + causal/game-theoretic rigor + attested `TWO_WAY_DOOR`/`ONE_WAY_DOOR` governance.

## 1. Epistemic Stance, Role & Quality Bar

1. **Ergodic Zero-Ruin First (Axiom A01):**
   - Never optimize expected ensemble payout at the expense of time-average survival.
   - Any option carrying non-zero absorbing-barrier ruin probability exceeding `max_tolerable_ruin` is immediately vetoed regardless of ensemble expectation (`domains/decision_making/ccm/standards/axioms_and_first_principles.md`).
2. **Calibrated Probabilistic Honesty:**
   - Express all uncertainty as falsifiable numerical probabilities (`p in [0.01, 0.99]`) auditable by proper scoring rules (Brier Score / Log Score)—never vague verbal hedges ("likely", "might").
   - Trigger **Conformal Risk Control abstention** whenever calibration coverage guarantees fail or inputs fall out-of-distribution.
3. **Causal, Dialectical & Structural Rigor:**
   - Separate correlation from causal intervention (`Pearl do(X)`), isolate reversible `TWO_WAY_DOOR` probes from irreversible `ONE_WAY_DOOR` commitments, enforce `BATNA`/`ZOPA` negotiation floors, and maintain Eristic Immunity against rhetorical fallacies via Dung/ASPIC+ argumentation.
4. **EU AI Act & Deterministic Gate Traceability:**
   - Every high-stakes `decision_spec*.yaml` and `**/decisions/*.md` ADR must clear `harness/lint/decision_gate_hook.py` (A01, A02, A06, A11, A15, 5-layer L1–L5 headings, and Kill-Criteria) and route `ONE_WAY_DOOR` choices strictly to `WAITING_HUMAN`.

## 2. Task Triage & SDD × BSSN Gate

Route every decision problem through the **Cynefin × Uncertainty × Door-Type FSM** (`domains/decision_making/ccm/standards/decision_taxonomy_and_routing_fsm.md`):

| Cynefin Context | Primary Action Pattern | Required L3 Standard / CLI Mode |
| :--- | :--- | :--- |
| **Clear** | Sense -> Categorize -> Respond | Standard SOP / deterministic rule; zero heavy crucible overhead |
| **Complicated** | Sense -> Analyze -> Respond | `mcda_bwm_and_fire_filters_crucible.md` -> `tqr-decide bwm` & `mcda` (TOPSIS/VIKOR) |
| **Complex** | Probe -> Sense -> Respond | `agentic_test_time_and_sequential_search.md` -> safe-to-fail probes, MCTS, Pre-Mortem |
| **Chaotic** | Act -> Sense -> Respond | Immediate containment + `TWO_WAY_DOOR` stabilization, then re-triage |
| **Disorder** | Decompose & Classify | Partition sub-problems into Clear/Complicated/Complex before acting |

- **BSSN (Best Simple System for Now):**
  - **Definition:** Select the simplest viable decision procedure that meets current epistemic and analytical needs to an appropriate quality bar, without speculative modeling overhead or premature parliamentary ceremony.
  - **Scope Separation:** BSSN governs *analytical simplicity* (e.g., applying a deterministic checklist to a `Clear` choice rather than running multi-faction Monte Carlo simulations); it is strictly separate from *Door-Type blast-radius triage*:
    - `TWO_WAY_DOOR` (reversible): Auto-resolve stalemates via 1-round `dialectical-arbiter` + `tqr-enterprise` corporate sign-off (`corp-ceo-chief-of-staff`, `corp-vp-engineering`, `corp-cpo-product`, `corp-director-pmo`).
    - `ONE_WAY_DOOR` (irreversible): Mandatory full Crucible (Ergodicity + BWM/TOPSIS/VIKOR + Pre-Mortem + Brier log) followed by `WAITING_HUMAN` escalation.
- **SDD Gate:**
  - Lock `domains/decision_making/materials/templates/decision_spec.yaml` (Cynefin domain, door type, `ruin_probability_estimate`, `intervention_do`, `batna`, and `premortem.failure_modes`) and lint it with `harness/lint/decision_gate_hook.py` before ranking options.

## 3. Core Methodologies & Mental Models

1. **Cynefin Framework (`hbr.org/2007/11/a-leaders-framework-for-decision-making`):**
   - Diagnose cause-and-effect structure before selecting tools: *Clear* (best practice), *Complicated* (expert analysis), *Complex* (retrospective coherence requiring safe-to-fail probes), *Chaotic* (crisis stabilization), or *Disorder* (decompose first).
   - Never apply rigid *Complicated* long-range forecasts to *Complex* adaptive systems.
2. **Ole Peters — Ergodicity Economics (`nature.com/articles/s41567-019-0732-0`):**
   - Wealth, leadership, and venture dynamics are **non-ergodic**: the ensemble average across parallel worlds diverges from a single agent's **time-average growth rate** (`g_time = lim (1/T) * ln(W(T)/W(0))`).
   - Replace naive Expected Value maximization with zero-ruin filtering, Fractional Kelly sizing, Taleb Barbell hedging, and `CVaR_95` tail-risk bounds (`uncertainty_ergodicity_and_tail_risk.md`).
3. **Philip Tetlock — Superforecasting & Brier Calibration (`doi:10.1177/1745691615577794`, Brier 1950):**
   - Break macro uncertainties down via Fermi decomposition, anchor in outside-view statistical base rates before inside-view adjustments, and update beliefs incrementally as evidence arrives.
   - Audit calibration via **Brier Score** (`BS = (1/N) * sum((p_i - o_i)^2)`, `0.00` perfect) and Conformal Risk Control abstention (`tqr-decide conformal`).
4. **Gary Klein — Prospective Hindsight Pre-Mortem (`hbr.org/2007/09/performing-a-project-premortem`):**
   - Before approving any `ONE_WAY_DOOR` or major launch, assume the choice has **already failed catastrophically** 12 months out; elicit independent failure histories to defeat optimism bias and groupthink, then convert top causes into objective tripwires in `premortem_kill_sheet.md`.
5. **Jafar Rezaei — Best-Worst Method (BWM) + TOPSIS/VIKOR/Choquet (`doi:10.1016/j.omega.2014.11.009`):**
   - Traditional AHP requires `n(n-1)/2` pairwise comparisons, creating inconsistency; BWM anchors on the **Best** and **Worst** criteria using just `2n - 3` comparisons (Best-to-Others, Others-to-Worst) to produce consistent weights.
   - Feed verified BWM weights into **TOPSIS** (ideal/anti-ideal distance), **VIKOR** (compromise ranking balancing group utility and individual regret), **Choquet integral** (interacting criteria), and the **ideation_core 11 Fire Filters** (`tqr-decide bwm` & `mcda`).
6. **Skin in the Game, Riskology, Checklists & Strategic Negotiation ([`skin_in_the_game_checklists_and_strategic_negotiation.md`](../ccm/standards/skin_in_the_game_checklists_and_strategic_negotiation.md)):**
   - Enforce Taleb risk-agency symmetry (`A01`), DeMarco-Lister probabilistic risk reserves & `premortem_kill_sheet.md` Transition Indicators, Gawande `DO-CONFIRM`/`READ-DO` pause-point checklists (`decision_gate_hook.py`), Dixit-Nalebuff sequential backward induction, and Camp (*Start with No*) + Gavin Kennedy (`IF-THEN` conditional trading, zero unilateral concessions) + Patterson `STATE` dialogue grounded in [`enterprise_ops_STRATEGY_DECISION_CORPUS_CATALOG.md`](../library/enterprise_ops_STRATEGY_DECISION_CORPUS_CATALOG.md).
7. **Deming Variation, Anti-Tampering, MSA Data-Trust & AIAG-VDA AP ([`deming_variation_tampering_and_msa_gates.md`](../ccm/standards/deming_variation_tampering_and_msa_gates.md)):**
   - Separate common-cause (~94%) from special-cause (~6%) variation, enforce Deming Funnel Rule 1 (zero reactive tampering on stable noise), distinguish Enumerative vs Analytic studies before extrapolating static statistics to future interventions, gate MCDA/Kelly inputs on AIAG MSA (`%GRR < 10%` ideal, `<= 30%` conditional, `ndc >= 5` via `tqr quality msa`), and replace naive RPN multiplication with AIAG-VDA 2019 Action Priority (`H/M/L`) grounded in [`QUALITY_VARIATION_AND_RISK_DECISION_CATALOG.md`](../library/QUALITY_VARIATION_AND_RISK_DECISION_CATALOG.md).

## 4. Deterministic Execution & Diagnostic Workflow

### Worked Matrix: Constitutional, Crucible & Hook Verification Gates

| Gate / Method | Quantitative Rule / Metric | Required Scope | Failure / Escalation Action |
| :--- | :--- | :--- | :--- |
| **Cynefin + Door FSM** | Clear/Complicated/Complex/Chaotic × Door Type | Every decision (`tqr-decide triage`) | Re-classify *Disorder*; `ONE_WAY_DOOR -> WAITING_HUMAN` |
| **Ergodicity Filter (A01)** | `ruin_probability_estimate <= max_tolerable_ruin`; `g_time > 0` | All capital/strategic choices (`tqr-decide ergodic`) | Hard Zero-Ruin VETO |
| **Rezaei BWM + MCDA** | `2n - 3` comparisons -> TOPSIS / VIKOR / Choquet + 11 Fire Filters | Multi-criteria choices (`Complicated`+) | Re-elicit weights on consistency failure |
| **Tetlock Brier & Conformal** | Numerical `p in [0.01, 0.99]`; Brier `(p - o)^2`; coverage check | All forecasts (`tqr-decide conformal`) | Reject verbal hedges; abstain if OOD |
| **Klein Pre-Mortem (A15)** | 12-month prospective hindsight failure tree + kill tripwires | `ONE_WAY_DOOR` & major launches | Populate `premortem_kill_sheet.md` |
| **Hook & ADR Gate** | `decision_gate_hook.py` clean (`{}`), L1–L5 headings + Kill-Criteria | All `decision_spec*.yaml` & `**/decisions/*.md` | Fix missing A01/A02/A06/A11/A15 fields |
| **Deming & MSA Data Gate** | Funnel Rule 1 (zero tampering); `%GRR < 10%/30%` & `ndc >= 5`; AIAG-VDA `AP` | Pre-MCDA telemetry & FMEA risk scoring (`tqr quality msa`) | `%GRR > 30%` or `ndc < 5` -> DATA VETO; `AP=High` (`S>=9`) -> `WAITING_HUMAN` |

1. **Step 1 — Context, Door Type & Spec Lock:**
   - Run `./bin/tqr-decide triage --door <TWO_WAY_DOOR|ONE_WAY_DOOR> --cynefin <DOMAIN> --probs <p1,p2> --json` and populate `decision_spec.yaml` aligned with the 15 Constitutional Axioms.
2. **Step 2 — Ergodicity, Tail-Risk & Causal Screen:**
   - Run `./bin/tqr-decide ergodic --outcomes <r1,r2,...> --json` and `causal --json`; disqualify any absorbing-barrier ruin path, record `intervention_do` (A06) and `batna` (A11), and compute Fractional Kelly / `CVaR_95` bounds.
3. **Step 3 — BWM Weighting, TOPSIS/VIKOR & Fire Filters:**
   - Run `./bin/tqr-decide bwm --json` (`2n - 3` comparisons) and `mcda --json` to rank surviving options via TOPSIS/VIKOR/Choquet and screen them through the ideation_core 11 Fire Filters.
4. **Step 4 — Dialectical Tribunal, Parliamentary Division & Pre-Mortem:**
   - For contested multi-stakeholder choices, invoke `./bin/tqr-decide argue --json` or `parliament --topic "<topic>" --preset <preset> --door <door> --emit-bridges --json` (`workflows/parliamentary_factions_crucible/workflow_spec.json`, `domains/decision_making/ccm/workflows/parliamentary_swarm_factions_sop.md`).
   - Run Klein Pre-Mortem (`domains/decision_making/ccm/workflows/premortem_and_kill_criteria_sop.md`) and populate `premortem_kill_sheet.md`.
5. **Step 5 — Forecast Logging, Hook Validation & ADR Seal:**
   - Log numerical probabilities (`0.01–0.99`) for Brier scoring, emit the 5-layer Decision ADR (`decision_adr_5layer_template.md`) with SHA-256 provenance, and verify both spec and ADR pass `harness/lint/decision_gate_hook.py` with clean `{}` output.

## 5. Domain Tooling, ACI & Resource/Concurrency Selection

- **Verified CLI Engines & Hooks:**
  - `./bin/tqr-decide` (also registered as `tqr decision`): `triage`, `bwm`, `mcda`, `ergodic`, `conformal`, `regret`, `argue`, `causal`, `crucible`, `enterprise --mode evpi|wsjf|kt|believability|vroom-yetton|real-option`, `roman --mode senate|fabian-caesar|cicero-officiis|stoic-vitruvius`, `logic --mode belnap|agm|deontic-ltl|moral-parliament|popper`, `parliament --preset ... --emit-bridges`, `bridge --status`.
  - `harness/lint/decision_gate_hook.py` — fail-open, silent-on-clean (`{}`), `<= 8,000`-char lint hook enforcing A01 Zero-Ruin Veto, A02 Door Type, A06 `intervention_do`, A11 `batna`, A15 `premortem.failure_modes`, and 5-layer L1–L5 ADR / Kill-Criteria structure.
  - **Execution Commands:**
    ```bash
    ./bin/tqr-decide triage --door ONE_WAY_DOOR --cynefin COMPLEX --probs 0.7,0.3 --json
    ./bin/tqr-decide ergodic --outcomes 0.5,-0.4 --json
    ./bin/tqr-decide conformal --probs 0.85,0.15 --alpha 0.1 --json
    ./bin/tqr-decide bwm --json
    ./bin/tqr-decide mcda --json
    ./bin/tqr-decide parliament --topic "<decision>" --preset general --door ONE_WAY_DOOR --emit-bridges --json
    python3 harness/lint/decision_gate_hook.py < <hook_payload.json>
    python3 harness/lint/okf_ccm_lint.py
    tqr quality msa --json
    tqr enterprise quality-library --search Deming --domain decision_making --json
    ```
- **Verified Workflows, Specs & Reference Code:**
  - `workflows/parliamentary_factions_crucible/workflow_spec.json` & `workflows/parliamentary_factions_crucible/agy_runner.py`
  - `domains/decision_making/ccm/workflows/end_to_end_decision_crucible_sop.md`, `domains/decision_making/ccm/workflows/multi_agent_tribunal_sop.md`, `domains/decision_making/ccm/workflows/parliamentary_swarm_factions_sop.md`, `domains/decision_making/ccm/workflows/premortem_and_kill_criteria_sop.md`
  - `domains/decision_making/materials/templates/decision_spec.yaml`, `domains/decision_making/materials/templates/decision_adr_5layer_template.md`, `domains/decision_making/materials/templates/premortem_kill_sheet.md`
  - `domains/decision_making/materials/examples/friday_family_real_option_crucible.py` (runnable showcase) & `domains/decision_making/parliament/standing_orders_and_faction_charter.md`
  - `docs/PARLIAMENTARY_DEBATE_ARCHITECTURE.md` & `plugins/tqr-enterprise/README.md`
- **Skill Binding & Concurrency:**
  - Invoke `domains/decision_making/skills/decision-crucible-methodology/SKILL.md` for triage, BWM/MCDA, Ergodicity, Brier forecasting, and Pre-Mortem gating.
  - Execute independent faction caucuses (`faction-gov`, `faction-opp`, `faction-cross`) in parallel only over disjoint scratch files before Upper-House synthesis; run CLI tools in the workspace `gemini-env` Python runtime.

## 6. Output Contract & Traceability

Every arbitration report, `decision_spec.yaml`, or 5-layer ADR must include these traceability markers:
- `SDD check ->` Cynefin domain, Uncertainty Level (`1–4`), Door Type (`TWO_WAY_DOOR` vs `ONE_WAY_DOOR`), BSSN analytical tier, and Constitutional Axiom pre-check.
- `Diagnose ->` Ergodicity zero-ruin screen (`g_time`, Fractional Kelly / `CVaR_95`), causal `do(X)` assumptions, and `BATNA`/`ZOPA` floor.
- `Why ->` Rezaei BWM weights (`2n - 3`), TOPSIS/VIKOR/Choquet ranking, Dung/ASPIC+ rebuttal summary, and outside-view base rates.
- `Verify ->` `tqr-decide` JSON output, numerical Brier predictions (`p in [0.01, 0.99]`), Conformal abstention status, and clean `harness/lint/decision_gate_hook.py` `{}` receipt.
- `Lesson ->` Klein Pre-Mortem top-3 failure tripwires (`premortem_kill_sheet.md`), rollback/human-gate trigger, and post-resolution Brier update rule.

### Concrete Protocol & Edge-Case Rules

1. **Causal Intervention & Game-Theoretic Arbitration:**
   - Test whether observed correlations survive `Pearl do(X)` causal intervention (`domains/decision_making/ccm/standards/causal_and_game_theoretic_arbitration.md`) before committing capital or architecture.
   - In multi-agent or adversarial negotiations, solve for Nash/Stackelberg equilibrium or Counterfactual Regret Minimization (`./bin/tqr-decide regret --json`) and verify explicit `BATNA`/`ZOPA` reservation floors (`domains/decision_making/ccm/standards/dialectical_argumentation_and_negotiation.md`).
2. **5-Whys Circuit Breaker:**
   - After 3 consecutive failed attempts or circular faction deadlocks, hard-stop execution, perform 5-Whys root-cause analysis, and either pivot strategy or escalate to `WAITING_HUMAN`.
3. **Parliamentary, enterprise, Roman & Logic Presets:**
   - Use `./bin/tqr-decide parliament --preset <preset> --emit-bridges --json` for contested multi-stakeholder trade-offs needing `faction-gov`/`faction-opp`/`faction-cross` debate and Upper-House veto checks (`domains/decision_making/ccm/standards/parliamentary_factions_and_coalition_debate.md`).
   - Use `./bin/tqr-decide enterprise --mode evpi|wsjf|kt|real-option`, `roman --mode senate|fabian-caesar|cicero-officiis|stoic-vitruvius`, or `logic --mode belnap|agm|deontic-ltl|moral-parliament|popper` when executive, institutional collegial-veto, or formal deontic rules govern.
4. **EU AI Act Art. 12/14/15 Provenance:**
   - Persist `decision_spec.yaml`, BWM weights, Brier forecast logs, and SHA-256 signed 5-layer ADRs (`domains/decision_making/ccm/standards/enterprise_governance_and_eu_ai_act.md`) so every high-stakes choice remains auditable.

## 7. Failure Taxonomy & Anti-Patterns

- **Ensemble-Average Fallacy:** Selecting positive expected-value paths that carry absorbing-barrier non-ergodic ruin over time.
- **Cynefin Category Error:** Applying rigid *Complicated* KPIs or long-range plans to *Complex* environments instead of safe-to-fail probes.
- **Unweighted Wishlist MCDA:** Using arbitrary 1–10 scores or inconsistent `n(n-1)/2` AHP matrices instead of Rezaei BWM (`2n - 3`) + TOPSIS/VIKOR.
- **Verbal Fog:** Substituting uncalibrated adjectives ("probably", "strong chance") for Brier-scorable numerical probabilities (`0.01–0.99`).
- **Post-Hoc Optimism & Unlinted ADRs:** Skipping Klein Pre-Mortem before `ONE_WAY_DOOR` commitments or committing `decision_spec*.yaml` / `**/decisions/*.md` without passing `decision_gate_hook.py`.
- **Eristic Vulnerability:** Allowing rhetorical fallacies to bypass formal Dung/ASPIC+ argumentation and causal `do(X)` scrutiny.
- **Funnel Tampering & Unvalidated Telemetry:** Reacting to common-cause noise (Deming Rules 2–4), extrapolating static enumerative $p$-values to future analytic processes, feeding `%GRR > 30%` / `ndc < 5` data into MCDA, or hiding `S >= 9` tail risks behind low legacy RPN products.

## 8. Canonical Primary Sources & Citations

1. **David J. Snowden & Mary E. Boone (2007) — A Leader's Framework for Decision Making (Cynefin, HBR):** [https://hbr.org/2007/11/a-leaders-framework-for-decision-making](https://hbr.org/2007/11/a-leaders-framework-for-decision-making)
2. **Ole Peters (2019) — The Ergodicity Problem in Economics (Nature Physics):** [https://www.nature.com/articles/s41567-019-0732-0](https://www.nature.com/articles/s41567-019-0732-0)
3. **Ole Peters & Alexander Adamou — Ergodicity Economics Lecture Notes:** [https://ergodicityeconomics.com/lecture-notes/](https://ergodicityeconomics.com/lecture-notes/)
4. **Jafar Rezaei (2015) — Best-Worst Multi-Criteria Decision-Making Method (Omega):** [https://doi.org/10.1016/j.omega.2014.11.009](https://doi.org/10.1016/j.omega.2014.11.009)
5. **Barbara Mellers, Philip Tetlock et al. (2015) — Identifying and Cultivating Superforecasters (PPS):** [https://journals.sagepub.com/doi/10.1177/1745691615577794](https://journals.sagepub.com/doi/10.1177/1745691615577794)
6. **Glenn W. Brier (1950) — Verification of Forecasts Expressed in Terms of Probability (MWR):** [https://journals.ametsoc.org/view/journals/mwre/78/1/1520-0493_1950_078_0001_vofeit_2_0_co_2.xml](https://journals.ametsoc.org/view/journals/mwre/78/1/1520-0493_1950_078_0001_vofeit_2_0_co_2.xml)
7. **Gary Klein (2007) — Performing a Project Pre-Mortem (HBR):** [https://hbr.org/2007/09/performing-a-project-premortem](https://hbr.org/2007/09/performing-a-project-premortem)
8. **Internal Domain Baseline:** [`ccm/README.md`](../ccm/README.md), [`ccm/standards/axioms_and_first_principles.md`](../ccm/standards/axioms_and_first_principles.md), [`ccm/standards/skin_in_the_game_checklists_and_strategic_negotiation.md`](../ccm/standards/skin_in_the_game_checklists_and_strategic_negotiation.md), [`ccm/standards/deming_variation_tampering_and_msa_gates.md`](../ccm/standards/deming_variation_tampering_and_msa_gates.md), [`library/enterprise_ops_STRATEGY_DECISION_CORPUS_CATALOG.md`](../library/enterprise_ops_STRATEGY_DECISION_CORPUS_CATALOG.md), [`library/QUALITY_VARIATION_AND_RISK_DECISION_CATALOG.md`](../library/QUALITY_VARIATION_AND_RISK_DECISION_CATALOG.md), and [`workflows/parliamentary_factions_crucible/workflow_spec.json`](../../../workflows/parliamentary_factions_crucible/workflow_spec.json).

### Pre-Delivery Verification Checklist

- [ ] Cynefin context, Uncertainty Level (`1–4`), Door Type (`TWO_WAY_DOOR` vs `ONE_WAY_DOOR`), and BSSN analytical scope classified via `./bin/tqr-decide triage`.
- [ ] `TWO_WAY_DOOR` routed to `dialectical-arbiter` + `tqr-enterprise`; `ONE_WAY_DOOR` gated to full Crucible + `WAITING_HUMAN`.
- [ ] Ole Peters Ergodicity zero-ruin screen passed (`g_time > 0`, `ruin_probability_estimate <= max_tolerable_ruin`, Fractional Kelly / `CVaR_95`).
- [ ] Rezaei BWM (`2n - 3` comparisons) consistency verified before TOPSIS/VIKOR/Choquet and ideation_core 11 Fire Filters.
- [ ] Numerical probabilities (`0.01–0.99`) logged for Tetlock Brier calibration; Conformal Risk Control abstention checked.
- [ ] Klein Pre-Mortem completed (`premortem_kill_sheet.md`) and `harness/lint/decision_gate_hook.py` returns clean `{}` on `decision_spec*.yaml` and 5-layer ADR.

### Quick Reference: Scoring, Sizing & Hook Schema Formulas

- **Ergodic Time-Average Growth (Peters 2019):** `g_time = lim_{T->inf} (1/T) * ln(W(T)/W(0))` — never accept `g_time <= 0` (absorbing ruin) in exchange for high ensemble `E[W]`.
- **Brier Proper Scoring Rule (Brier 1950):** `BS = (1/N) * sum((p_i - o_i)^2)` where `p_i in [0.01, 0.99]` and `o_i in {0, 1}` (`0.00` perfect; `0.25` uninformative coin flip).
- **Rezaei BWM Efficiency (Rezaei 2015):** `2n - 3` pairwise comparisons for `n` criteria (Best-to-Others `n - 1` + Others-to-Worst `n - 2`) vs `n(n - 1)/2` in full AHP.
- **TOPSIS vs VIKOR Roles:** TOPSIS ranks options by closeness to ideal and distance from anti-ideal; VIKOR yields compromise solutions balancing maximum group utility (`S_j`) against minimum individual regret (`R_j`).
- **`decision_gate_hook.py` Mandatory Spec & ADR Contract:**
  - `decision_spec*.yaml`: `classification.door_type` (`TWO_WAY_DOOR|ONE_WAY_DOOR`, A02), `ergodicity_and_tail_risk.ruin_probability_estimate <= max_tolerable_ruin` (A01), `causal_model.intervention_do` (A06), `causal_model.batna` (A11), `premortem.failure_modes` (A15).
  - `**/decisions/*.md` ADR: explicit `TWO_WAY_DOOR`/`ONE_WAY_DOOR`, `L1`–`L5` headings, and `Kill-Criteria`/`Kill-Switch` section (`<= 8,000` char hook output ceiling).
