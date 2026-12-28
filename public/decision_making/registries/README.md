---
type: Registry
title: "Decision Making Domain Registries"
description: "Index and dual-ledger router for extracted decision axioms, formulas, mechanisms, and project inventories across TQR domains and corpora."
tags: [tqr, decision-making, registries, index]
status: stable
generated: { by: "agent:corpus-miner", at: "2026-12-11T12:28:00Z" }
verified: [{ by: "agent:corpus-miner", at: "2026-12-11T12:28:00Z" }]
stale_after: "2027-06-11"
ccm_layer: L2
tqr_version: "2026.12.11"
---

# Decision Making Domain Registries

> **Purpose:** Canonical Dual-Ledger extractions from TQR internal domains (`ideation`, `okf`, `enterprise`), the 89-book enterprise corpus, the 305-work Communication & Negotiation corpus, the 114-work Ancient Roman corpus, the 323-work Philosophy & Formal Logic corpus, and the 23 `contributor` decision repositories + `tqr-engine` `crucible.py`.

---

## Part A: Grouped Thematic Summary

1. **Axiomatic, Epistemic & Inventive Foundations** — [`ideation_and_okf_decision_extraction.md`](ideation_and_okf_decision_extraction.md)
   - ideation_core v46–v49 IFR formula ($I = \sum F_i / (\sum C_j + \sum H_k)$), 11 Fire Filters (`FF-1..FF-11`), Invention Bypass over Gray Compromise (`Q.10`/`Q.11`), Diamond Protocol (`P.0–P.12`, $\ge 80/100$), 5-Whys circuit breaker, Conformal Abstention ($H(x)/\gamma$ matrix), Dialectical Debate (`rostra` Dung AF + MCDA), and KREDO-LINTER v8.0 (64 rules: B-ALERT, Stoic dichotomy, Eisenhower Matrix, 4Q Meeting Protocol).
2. **Commercial, Operational & Management Mechanisms** — [`enterprise_corpus_decision_mechanisms.md`](enterprise_corpus_decision_mechanisms.md)
   - enterprise CCM unit-economics & autonomy gates ($\Pi_{\text{net}} > \$1,000/\text{mo}$, $M_{\text{gross}} \ge 85\%$, `Code Nodes >= 85%`, $K_{\text{manual}} = 0$, 5% ARPU token bucket), 48h MVE & 14-day Kill Criteria, 3-Mind Council + 4-Attack Red-Team, 46 Fortune-500 frameworks (`F500-01..F500-46`), and all **89/89** `converted_md/` books across all 9 corporate disciplines (`0` skipped).
3. **Negotiation, Rhetoric & Fallacy Defense** — [`communication_and_negotiation_decision_axioms.md`](communication_and_negotiation_decision_axioms.md)
   - Mined across 305 works in `Nauka spilkuvannya`: Chris Voss BATNA/calibrated-question/Black-Swan protocols, Harvard ZOPA, Cialdini/Kolenda cognitive bias shields, Grice 4 Maxims, Schopenhauer 38 eristic stratagems, Povarnin 3-question thesis clarification & sophism taxonomy, Bredemeier question traps, and classical logical laws.
4. **Ancient Roman Constitutional, Military & Stoic Governance** — [`ancient_roman_decision_mechanisms.md`](ancient_roman_decision_mechanisms.md)
   - Mined across all 114 works in `Davnorymska literatura`: SPQR *Collegialitas*/*Intercessio*/*Dividere Sententiam*, *Celeritas Caesaris* vs. *Cunctatio Fabiana*, Ciceronian *In Utramque Partem*/*Honestum vs. Utile*, Pliny–Trajan 4-part escalation, Stoic *ta eph' hemin* & *Praemeditatio Malorum*, and Vitruvian Triad.
5. **Philosophy & Formal Logic Foundations** — [`philosophy_and_formal_logic_decision_registry.md`](philosophy_and_formal_logic_decision_registry.md)
   - Mined across all 323 works in `Filosofiya/` + `Lohika`: Aristotle *Phronesis*, Aquinas 12-Step & Double Effect, Ockham MDL, Leibniz *Calculemus*, Pascal's Wager, Hume `Is != Ought`, Condorcet Jury, MacAskill Moral Parliament, Popper Falsificationism, *Wu-Wei*/*Zhengming*/*Catuṣkoṭi*, Kyiv-Mohyla (Prokopovych/Potebnia/Skovoroda), and modern decision logics (Belnap, `AGM`, `DEL`, `CTD`, `LTL`, Linear FinOps, `Z3/Lean 4`).
6. **Software Reuse & Gap Analysis** — [`contributor_projects_decision_inventory.md`](contributor_projects_decision_inventory.md)
   - Full inventory of 23 decision repositories across `~/src/projects/{oss,prototypes}` + `tqr-engine/ideation/crucible.py`, their CLI/MCP entry points, reuse contracts, and exact gaps filled by `tqr-decide`.

---

## Part B: Full Untruncated Alphabetical Register

| Registry File | Scope | Dual Ledger | Primary Consumers |
| :--- | :--- | :---: | :--- |
| [`ancient_roman_decision_mechanisms.md`](ancient_roman_decision_mechanisms.md) | 114 Roman works (`SPQR`, `Cicero`, `Caesar`, `Fabius`, `Seneca`, `Vitruvius`) | Yes (Part A + Part B) | `domain-architect`, `research-v2` |
| [`enterprise_corpus_decision_mechanisms.md`](enterprise_corpus_decision_mechanisms.md) | enterprise CCM + `F500-01..46` + 89 books | Yes (Part A + Part B) | `domain-architect`, `engine-builder` |
| [`communication_and_negotiation_decision_axioms.md`](communication_and_negotiation_decision_axioms.md) | 305 works (`Voss`, `Schopenhauer`, `Povarnin`, `Cialdini`, etc.) | Yes (Part A + Part B) | `domain-architect`, `engine-builder` |
| [`ideation_and_okf_decision_extraction.md`](ideation_and_okf_decision_extraction.md) | ideation v46–v49 + OKF + KREDO v8.0 (64 rules) | Yes (Part A + Part B) | `domain-architect`, `engine-builder` |
| [`philosophy_and_formal_logic_decision_registry.md`](philosophy_and_formal_logic_decision_registry.md) | 323 Philosophy works + `Lohika` (Aristotle to Belnap/`AGM`/`Z3`) | Yes (Part A + Part B) | `domain-architect`, `research-v2` |
| [`contributor_projects_decision_inventory.md`](contributor_projects_decision_inventory.md) | 23 `oss/` & `prototypes/` repos + `crucible.py` | Yes (Part A + Part B) | `engine-builder`, `domain-architect` |
