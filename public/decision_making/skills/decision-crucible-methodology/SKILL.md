---
type: Skill
name: decision-crucible-methodology
title: "Decision Crucible Methodology"
description: "Structure high-stakes decisions using Cynefin triage, Door-Type FSM (TWO_WAY_DOOR vs ONE_WAY_DOOR), Ole Peters Ergodicity zero-ruin, Tetlock Brier calibration, Klein Pre-Mortem, Rezaei BWM/TOPSIS/VIKOR, and deterministic Dung grounded argumentation."
status: stable
tags: [tqr, skill, decision-making]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: ["human:maintainer"]
stale_after: "2027-06-28"
---

# Decision Crucible Methodology (`decision-crucible-methodology`)

Executable L2 skill for structured arbitration, multi-criteria weighting (BWM/TOPSIS/VIKOR), ergodic zero-ruin screening, Brier forecasting, and Klein Pre-Mortem kill-sheets in `domain:decision_making`. Canonical rules live in `domains/decision_making/methodologies/agent_instructions_decision_making.md`.

## TQR Concept Contract

```yaml
routing:
  when: [high-stakes-arbitration, one-way-door-review, bwm-mcda-ranking, premortem-design, parliamentary-debate]
  reads:
    - ../../ccm/README.md
    - ../../methodologies/agent_instructions_decision_making.md
    - ../../ccm/standards/decision_taxonomy_and_routing_fsm.md
    - ../../ccm/standards/axioms_and_first_principles.md
  never_load:
    - tests/fixtures/
  tools: [read_file, write_file, edit_file, run_command]
  computations: ["tqr decision-making --json", "tqr doctor --json"]
  artifact: decision_making
  eval_cases: [gp-01, gp-02, gp-05]
```

## Do NOT trigger when:

- Implementing straightforward `Clear` coding tasks or packaging fixes (use `domain:coding`).
- Running ETF DCA sizing, NBU FX scrapes, or UA domain tax calculations (use `domain:domain`).
- Performing domain Iceberg audits or LinkedIn OPSEC checks (use `domain:domain`).
- Executing routine micro-venture niche discovery or FinOps checks without an unresolved trade-off (use `domain:domain`).

## 1. Cynefin × Door-Type FSM & BSSN Separation

1. **Cynefin Triage (`https://hbr.org/2007/11/a-leaders-framework-for-decision-making`):**
   - **Clear:** Sense-Categorize-Respond (apply SOP; BSSN prohibits heavy crucible ceremony).
   - **Complicated:** Sense-Analyze-Respond (BWM + TOPSIS/VIKOR + EVPI).
   - **Complex:** Probe-Sense-Respond (safe-to-fail experiments, MCTS, Pre-Mortem).
   - **Chaotic:** Act-Sense-Respond (immediate containment, then re-triage); **Disorder:** decompose first.
2. **Door-Type Blast-Radius Gate (separate from BSSN simplicity):**
   - `TWO_WAY_DOOR`: Auto-resolve stalemates via 1-round `dialectical-arbiter` + `tqr-enterprise` sign-off.
   - `ONE_WAY_DOOR`: Mandatory full Crucible + `WAITING_HUMAN` gate.

## 2. Ergodicity, BWM/TOPSIS/VIKOR, Brier & Pre-Mortem

1. **Ergodic Zero-Ruin (`https://www.nature.com/articles/s41567-019-0732-0`):** Veto any absorbing-barrier ruin path (`ruin_probability_estimate > max_tolerable_ruin`); size bets via time-average growth, Fractional Kelly, Taleb Barbell, and `CVaR_95` (`https://ergodicityeconomics.com/lecture-notes/`).
2. **Rezaei BWM -> TOPSIS/VIKOR (`https://doi.org/10.1016/j.omega.2014.11.009`):** Pick Best and Worst criteria, perform `2n - 3` comparisons (vs `n(n-1)/2` AHP), and feed consistent weights into TOPSIS, VIKOR, Choquet, and domain 11 Fire Filters.
3. **Tetlock Brier & Conformal Abstention:** Anchor in outside-view base rates (`https://journals.sagepub.com/doi/10.1177/1745691615577794`), emit numerical probabilities `p in [0.01, 0.99]`, score via Brier `(p - o)^2` (`https://journals.ametsoc.org/view/journals/mwre/78/1/1520-0493_1950_078_0001_vofeit_2_0_co_2.xml`), and abstain when conformal coverage fails.
4. **Klein Pre-Mortem (`https://hbr.org/2007/09/performing-a-project-premortem`):** Assume failure 12 months out; record top causes and measurable kill tripwires in `domains/decision_making/materials/templates/premortem_kill_sheet.md`.

## 3. Actionable CLI Commands & Hook Verification

Use `./bin/tqr-decide` (or `tqr decision`) and `harness/lint/decision_gate_hook.py` for deterministic arbitration and spec/ADR gating:

```bash
# 1. Triage, Ergodicity, Conformal, BWM, and TOPSIS/VIKOR/Fire-Filter MCDA
./bin/tqr-decide triage --door ONE_WAY_DOOR --cynefin COMPLEX --probs 0.7,0.3 --json
./bin/tqr-decide ergodic --outcomes 0.5,-0.4 --json
./bin/tqr-decide conformal --probs 0.85,0.15 --alpha 0.1 --json
./bin/tqr-decide bwm --json
./bin/tqr-decide mcda --json

# 2. Domain presets & Parliamentary Factions (workflows/parliamentary_factions_crucible/workflow_spec.json)
./bin/tqr-decide parliament --topic "<decision>" --preset general --door ONE_WAY_DOOR --emit-bridges --json
./bin/tqr-decide domain --mode evpi --json

# 3. Validate decision_spec*.yaml / ADR via decision_gate_hook.py and OKF lint
python3 harness/lint/decision_gate_hook.py < <hook_payload.json>
python3 harness/lint/okf_ccm_lint.py
```

## 4. Verification & ADR Seal Checklist

- [ ] **Triage & Axioms:** Cynefin context, Door Type, `intervention_do` (A06), and `batna` (A11) locked in `decision_spec.yaml`.
- [ ] **Zero-Ruin & MCDA:** `tqr-decide ergodic` passes zero-ruin veto; BWM (`2n - 3`) + TOPSIS/VIKOR ranking logged.
- [ ] **Calibration & Pre-Mortem:** Numerical probabilities (`0.01–0.99`) recorded for Brier scoring; `premortem_kill_sheet.md` tripwires defined.
- [ ] **Hook & Traceability:** `harness/lint/decision_gate_hook.py` returns clean `{}` on `decision_spec*.yaml` and 5-layer L1–L5 ADR (`decision_adr_5layer_template.md`); emitted `SDD check ->`, `Diagnose ->`, `Why ->`, `Verify ->`, `Lesson ->`.
