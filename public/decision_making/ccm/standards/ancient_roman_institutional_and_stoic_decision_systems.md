---
type: Standard
title: "Ancient Roman Institutional & Stoic Decision Systems (SPQR, Tempo, Cicero, Law & Vitruvius)"
description: "11th L3 standard for domain:decision_making codifying SPQR Collegialitas, Intercessio Tribunicia READ_ONLY veto, Dividere Sententiam, Time-Boxed Dictatura, Censura, Celeritas Caesaris vs Cunctatio Fabiana, Ciceronian In Utramque Partem / Probabile / Honestum > Utile, Pliny-Trajan escalation & Sine Auctore ban, Stoic ta eph' hemin / Praemeditatio Malorum, and the multiplicative Vitruvian Triad mapped to tqr-decide roman and --preset roman_senate."
tags: [tqr, decision_making, ancient_rome, spqr, collegialitas, intercessio, fabius, caesar, cicero, stoicism, vitruvius]
status: stable
generated: { by: "agent:architect-v2", at: "2026-12-11T12:48:00Z" }
verified:
  - { by: "agent:architect-v2", at: "2026-12-11T12:48:00Z" }
stale_after: "2027-06-11"
ccm_layer: standard
tqr_version: "2026.12.11"
---

# Ancient Roman Institutional & Stoic Decision Systems

> **Corpus Basis:** Mined from all `114` works in [`registries/ancient_roman_decision_mechanisms.md`](../../registries/ancient_roman_decision_mechanisms.md) (`40` markdown + `74` cataloged).

## 1. SPQR Constitutional & Senatorial Governance (`simulate_spqr_senate`)
Roman republican institutions prevent unilateral capture on `ONE_WAY_DOOR` commitments through structural separation of powers:
- **Dual-Consul *Collegialitas* (`par potestas`):** Equal co-magistrates hold mutual veto; no executive act proceeds if one consul exercises *prohibitio*.
- **Tribunician *Intercessio* (`READ_ONLY` Veto):** A dedicated non-executive `Tribunus Plebis` blocks unsafe or rights-violating motions without seizing executive command (mirrors `corp-vp-qa-reliability` and `corp-trade-union-rep` `READ_ONLY` whips).
- **Senatorial Deliberation & *Dividere Sententiam*:** *Relatio* (framing) $\to$ *Sententiae* (ordered debate) $\to$ ***Dividere Sententiam*** (mandatory splitting of bundled gray-compromise motions into atomic votes) $\to$ *Discessio* (physical division vote).
- **Time-Boxed *Dictatura* (Cincinnatus Sunset):** Emergency single-point authority is strictly bounded (`<= 6 months` / `ttl_hours <= 6` in agentic runtime) with automatic sunset; perpetual *Dictatura* is classified as constitutional capture.
- ***Censura* (5-Year *Lustrum*):** Periodic institutional hygiene, roster purge, and integrity audit of decision-makers and registries.

## 2. Military-Strategic Tempo: *Celeritas Caesaris* vs. *Cunctatio Fabiana* (`select_caesar_vs_fabius_tempo`)
Select execution tempo by comparing edge ratio, reserve runway, and reversibility:
- ***Celeritas Caesaris* (`CAESAR_CELERITAS_STRIKE`):** High OODA tempo and decisive concentration when edge ratio is favorable and hesitation destroys option value.
- ***Alea iacta est* (`RUBICON_ONE_WAY_ESCALATE`):** Explicit `ONE_WAY_DOOR` escalation gate when crossing an irreversible threshold requires human/sovereign sign-off.
- ***Cunctatio Fabiana* (`FABIUS_CUNCTATOR_ATTRITION`):** Asymmetric survival attrition—refuse pitched battle against a fat-tail or tactically superior adversary when reserve runway favors delay, harassment, and preservation of core capacity (`A01` Ergodicity).
- ***Consilium* & *Res Frumentaria*:** Pre-engagement war-council deliberation paired with hard logistical/supply-chain feasibility gating before maneuvering.

## 3. Ciceronian Epistemology & Moral Calculus (`evaluate_cicero_officiis_probabile`)
- ***In Utramque Partem*:** Mandatory adversarial argumentation of both sides of a thesis before forming judgment (precursor to Sunstein/`rostra` dialectical debate).
- ***Probabile* & *Epoche* (*Academica*):** Act on calibrated plausibility (*probabile* / *veri simile*) when evidence crosses the action threshold; invoke *Epoche* (suspension of assent) when evidence is insufficient (`A05` Conformal Abstention).
- ***Honestum* > *Utile* (*De Officiis* Book III):** Constitutional integrity (*honestum*) strictly dominates short-term expediency (*utile*); apparent conflicts between them indicate incomplete analysis.

## 4. Roman Law Escalation & *Sine Auctore* Ban
- **Pliny–Trajan 4-Part Precedent Escalation (*Epistulae* X):** (1) State verified facts, (2) cite local custom/precedent, (3) formulate the exact legal/policy ambiguity, (4) request a bounded ruling without over-generalizing.
- ***Sine Auctore* Ban:** Anonymous, unattributed accusations or unverified claims are rejected as inadmissible (Trajan's rescript to Pliny).
- ***Bona Fides*, *Aequitas*, *Audi Alteram Partem*:** Good-faith interpretation, equity over rigid formalism, and mandatory hearing of both sides.

## 5. Stoic Inner Governance & Vitruvian Quality Gate (`evaluate_stoic_vitruvian_gate`)
- **Stoic Dichotomy of Control (*ta eph' hemin*):** Epictetus and Marcus Aurelius filter separating controllable actions/judgments from uncontrollable external outcomes before allocating effort.
- ***Praemeditatio Malorum* & *De Brevitate Vitae* (Seneca):** Pre-mortem worst-case rehearsal paired with ruthless time-scarcity triage against low-value busywork; Cato/Varro estate unit-economics (*vendacem, non emacem*) enforce net surplus discipline.
- **Vitruvian Triad (*De Architectura*):** Multiplicative quality gate $\text{Firmitas} \times \text{Utilitas} \times \text{Venustas}$ — zero structural durability (`Firmitas == 0`) collapses total system value to `0`.

## 6. CLI & Parliamentary Mapping
- **Quantitative Solvers:** `tqr-decide roman --mode {senate,fabian-caesar,cicero-officiis,stoic-vitruvius,demo} --json` (`src/tqr/decision/roman.py`).
- **Multi-Faction Debate:** `tqr-decide parliament --topic "<decision>" --preset roman_senate --emit-bridges --json`.
