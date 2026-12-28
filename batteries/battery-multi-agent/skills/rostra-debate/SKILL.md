---
type: Skill
name: rostra-debate
title: "Rostra Debate"
description: "Orchestrate parallel debating subagents using blind openings, Rules of the Road, Pozner-Dodd cross-examination, STE-100 compression, and rostra Dung/MCDA adjudication."
status: draft
tags: [tqr, skill, battery-multi-agent]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rostra Multi-Agent Debate (`rostra-debate`)

Use this skill to run parallel debating subagents for high-stakes decisions.
Follow these six phases in strict sequence.

## Phase 1: Orchestration Map and Rules of the Road

1. Publish an Agent Orchestration Map before spawning any debater.
2. Assign each debater a read-only role or a disjoint brief file (`W_i ∩ W_j = ∅`).
3. Lock the shared **Rules of the Road** axioms before opening arguments start.
4. Derive each axiom from verified repository facts, invariants, or user constraints.
5. Reject any later claim that violates a locked Rule of the Road.

## Phase 2: Sunstein Blind Pre-Commit Openings

1. Spawn Proponent, Skeptic, and optional Specialist debaters in one parallel wave.
2. Downshift opening scouts to the fast model tier when exploring files.
3. Hide peer arguments until every debater commits an opening brief.
4. Require each opening brief to cite concrete evidence paths and failure risks.
5. Prevent group polarization and cascade bias through strict opening isolation.

## Phase 3: Wire Compression (`ASD-STE100` and `pause-effect`)

1. Write every claim, objection, and rebuttal in strict ASD-STE100 English.
2. Keep every procedural sentence at or below 20 words in active voice.
3. Strip filler, synonym rotation, and compound clauses from inter-agent messages.
4. Run `pause-effect` compression when any brief or log approaches 8,000 characters.
5. Keep every debate wire payload at or below 8,000 characters.

## Phase 4: Pozner-Dodd Cross-Examination

1. Run targeted cross-examination rounds in parallel after blind openings close.
2. Ask exactly one factual yes-or-no question per probe.
3. Anchor every question to a verified receipt, test output, or file line.
4. Forbid open-ended "why" questions during cross-examination.
5. Stop the probe line immediately after the target concedes the single fact.
6. Cap debate exchange at two rounds to prevent circular token waste.

## Phase 5: `rostra` Dung and MCDA Adjudication

1. Collect all surviving claims, attacks, and conceded facts into one debate graph.
2. Invoke `rostra` to build a Dung abstract argumentation attack framework.
3. Compute grounded and preferred extensions to eliminate defeated or circular claims.
4. Score surviving extensions with Multi-Criteria Decision Analysis (MCDA) weights.
5. Rank alternatives by weighted score across safety, simplicity, cost, and reversibility.

## Phase 6: Final Verdict and Residual Risk Ledger

1. Record the winning extension, rejected attacks, and exact MCDA scores.
2. Log every unresolved Skeptic objection as an explicit residual risk.
3. Escalate irreversible `ONE_WAY_DOOR` decisions to the user for final approval.
4. Invoke `tqr_rostra_debate` or `tqr.harness.dialectical_debate` (`TQRClient`) and check `okf/standards/dialectical_debate.md`.

## Collaborative Review Arena (`rostra review-team`)

1. Run `rostra review-team` or `tqr_rostra_debate(arena="collaborative_review")` to review a tool, topic, or goal.
2. Select a collaboration medium (`roundtable`, `code_review`, `design_studio`, `war_room`, or `salon`) and `target_kind`.
3. Collect blind pre-commit disciplinary scores, cross-discipline synergies, unresolved tensions, and prioritized actions (`P0` to `P3`).
4. Preserve every evidenced minority dissent report and the SHA-256 transcript digest.
5. For persona-calibrated prose reviews (`maintainer` across its 6 registers: `blog_social`, `popular`, `pop_science`, `scientific_research`, `scientific_academic`, `encyclopedic_domain`), build `disciplines` and `brief` via `tqr.eloquence.personas.get_rostra_review_profile(...)`.

## Execution Checklist

| Step | Action | Gate |
| :--- | :--- | :--- |
| 1 | Lock Rules of the Road and Agent Map | `W_i ∩ W_j = ∅` |
| 2 | Run parallel Sunstein blind openings | Zero cross-exposure |
| 3 | Compress briefs with STE-100 and `pause-effect` | `<= 8,000` chars |
| 4 | Execute Pozner-Dodd single-fact probes | `<= 2` rounds |
| 5 | Adjudicate with `rostra` Dung and MCDA | Auditable verdict |

## Invariants

- Never reveal peer opening briefs before all opening commits finish.
- Never allow two concurrent debaters to edit the same artifact file.
- Never drop an unresolved Skeptic risk from the final verdict ledger.

## Multi-Faction Parliamentary Coalition Mode
For Westminster multi-faction debates uniting `rostra` (`ASD-STE100` + `pause-effect` wire compression, Sunstein blind openings, Pozner–Dodd POIs, `rostra_solve_dung`) with `tqr-enterprise` caucuses and `tqr decision parliament` (Shapley–Shubik/Banzhaf + Condorcet), invoke `skills/parliamentary-debate/SKILL.md`.
