---
type: Workflow
title: "Forensic Argument & Linguistic Text Expertise Workflow"
description: "Structured 6-stage workflow for forensic linguistic examination, argument-map auditing, Status Causae framing, Walton/Dung formal validation, ISO 24495-2:2025 plain-legal drafting, and human sign-off."
tags: [eloquence, workflow, forensic, argumentation, linguistics, status-causae, iso24495, legal, okf]
status: stable
generated: { by: "agent:elq-core-arch", at: "2026-12-15T10:30:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: domain
tqr_version: "2027.01.03"
---

# Konveyer sudovo-arhumentatsiynoho audytu y linhvistychnoyi ekspertyzy tekstu

**Stryzhen:** Spirni, pravovi y polemichni teksty prokhodyat izolovanu perevirku na 4 rivnyakh — fiksatsiya nezminnoho oryhinalu, rozvedennya faktiv/otsinok/presupozytsiy, formalnyy hraf arhumentatsiyi ta pravova yasnist ISO 24495-2:2025 — z obov'yazkovym finalnym zatverdzhennyam lyudynoyu (`ONE_WAY_DOOR -> WAITING_HUMAN`).

---

## Skhema konveyera ekspertyzy

```mermaid
flowchart TD
    E1["Stage 1: Immutable Evidence Intake & PII Redaction"] --> E2["Stage 2: Status Causae & Baranov Semantic Triage (Fact vs Opinion vs Presupposition)"]
    E2 --> E3["Stage 3: Argument Map (Povarnin + Walton Schemes + 20 Fallacies + CDA)"]
    E3 --> E4["Stage 4: Adversarial Steelman & Cross-Examination (rostra / debate_qa)"]
    E4 --> E5["Stage 5: ISO 24495-2:2025 Legal Brief Synthesis & L4 Linter Gate"]
    E5 --> E6["Stage 6: ONE_WAY_DOOR -> WAITING_HUMAN Sign-Off"]
```

---

## Etapy vykonannya

### Etap 1. Pryymannya nezminnoho oryhinalu ta hihiyena konfidentsiynosti
- Zberezhit doslidzhuvanyy tekst u rezhymi `READ-ONLY` bez zhodnykh vypravlen orfohrafiyi chy punktuatsiyi (tekstolohichna vymoha S. Reysera).
- Zamaskuyte personalni dani y identyfikatory v robochykh lohakh i chernetkakh (`[REDACTED_*]`).
- Perevirte aktualnist tsytovanykh normatyvnykh aktiv i standartiv cherez `tqr_eloquence_check_freshness`.

### Etap 2. Kvalifikatsiya sporu (*Status Causae*) ta semantychnyy rozbir
- Vyznachte tochnyy status sporu: *Coniecturalis* (fakt), *Definitivus* (kvalifikatsiya), *Qualitatis* (otsinka obstavyn) abo *Translationis* (protsedura).
- Provedit rozbir vyslovlen za metodykoyu O. Baranova (`domains/eloquence/runbooks/forensic-linguistic-and-argument-audit-runbook.md`): vidokremte pereviryuvani **tverdzhennya pro fakt** vid **otsinnykh sudzhen**, **presupozytsiy** ta **performatyviv**.
- Za potreby pidtyahnit metodolohichni pretsedenty cherez `tqr_eloquence_library_search` (`CAT-14`, `CAT-03`).

### Etap 3. Formalna karta dovedennya y dyskurs-analiz
- Zastosuyte zakony lohiky S. Povarnina (`RB-03`, `domains/eloquence/logic/povarnin-art-of-dispute-and-eristics.md`): perevirte nezminnist tezy (*Zakon totozhnosty*), povnotu podilu (MECE) ta zv'yaznist dokaziv.
- Klasyfikuyte perekhody za **arhumentatsiynymy skhemamy D. Voltona** ta postavte krytychni zapytannya do kozhnoyi skhemy.
- Zafiksuyte vyyavleni sofizmy (z reyestru 20 khyb) i prykhovani znyattya vidpovidalnosti za krytychnym dyskurs-analizom N. Ferklafa (`domains/eloquence/communication/discourse-analysis-and-semiotics.md`).

### Etap 4. Adversarna perevirka (`author != verifier` × `rostra`)
- Sformulyuyte **Steelman** pozytsiyi oponenta (pryntsyp polifoniyi Bakhtina ta pravylo Rodzhersa).
- Dlya vysokoryzykovykh abo spirnykh vysnovkiv provedit nezalezhnu kros-ekzamenatsiyu v izolovanomu konteksti cherez `skills/rostra-debate/SKILL.md` (abstraktna arhumentatsiya F. M. Dunha) abo `skills/eloquence-forensic-debate/SKILL.md`.

### Etap 5. Syntez vysnovku (`legal_forensic_brief`) i veryfikatsiya L4
- Oformit dokument za strukturoyu `BLUF -> Predmet i mezhi -> Tablytsya frahmentiv -> Karta arhumentiv i Refutatio -> Vysnovky`.
- Pryvedit formulyuvannya u vidpovidnist do **ISO 24495-2:2025**: yavnyy sub'yekt obov'yazku, rozmezhuvannya prav/obov'yazkiv/sanktsiy, prozori posylannya.
- Zapustit determinovanu perevirku:
  - `domains/eloquence/scripts/target_linter.py --target legal_forensic_brief --file <brief.md>`
  - `tqr eloquence audit --surface legal_forensic_brief --file <brief.md>`
  - `orthography` (dlya ukrayinomovnykh dokumentiv).

### Etap 6. Eskalatsiya `ONE_WAY_DOOR -> WAITING_HUMAN`
- Zhoden yurydychnyy vysnovok, sudove podannya chy ofitsiyna pretenziya ne peredayutsya nazovni avtomatychno.
- Ahent peredaye hotovyy paket iz tablytseyu tsytat, `Audit Diff Matrix` ta perelikom nevyrishenykh faktolohichnykh prohalyn fakhivtsevi-lyudyni na finalne zatverdzhennya.

---

## Pov'yazani resursy

- [`README.md`](README.md) — indeks konveyeriv `workflows/`.
- `domains/eloquence/runbooks/forensic-linguistic-and-argument-audit-runbook.md` — operatsiynyy ranbuk ekspertyzy.
- `domains/eloquence/communication/discourse-analysis-and-semiotics.md` — CDA ta semiotyka.
- `domains/eloquence/theory/tropes-figures-and-hermeneutics.md` — konstatyv vs performatyv (de Man) i polifoniya (Bakhtin).
- `domains/eloquence/targets/legal_forensic_brief/README.md` — kontrakt poverkhni `legal_forensic_brief`.
