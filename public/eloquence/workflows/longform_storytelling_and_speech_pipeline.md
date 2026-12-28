---
type: Workflow
title: "Longform Storytelling & Speech Production Pipeline"
description: "End-to-end 6-stage workflow orchestrating Inventio, McKee/Duarte/Dicks dramaturgy, Voice-DNA drafting, deterministic linting, Ars Memoriae loci anchoring, and multi-surface campaign transcoding."
tags: [eloquence, workflow, storytelling, speech, book, longform, sparkline, memoria, okf]
status: stable
generated: { by: "agent:elq-core-arch", at: "2026-12-15T10:30:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: domain
tqr_version: "2027.01.03"
---

# Konveyer dovhoformatnoho storitelinhu y pidhotovky promov (`speech` / `book` / `article`)

**Stryzhen:** Yedynyy naskriznyy payplayn peretvoryuye syryy zadum abo doslidzhennya na vyvirenu promovu, rozdil knyhy chy lonhrid i kaskadno perekodovuye yoho na sumizhni poverkhni bez vtraty rytmu ta avtorskoho holosu.

---

## Skhema 6-etapnoho konveyera

```mermaid
flowchart TD
    S1["Stage 1: 7-Axis Calibration & Throughline (<= 15 words)"] --> S2["Stage 2: Corpus Grounding (Worldview FTS5 + Eloquence Library CAT-13)"]
    S2 --> S3["Stage 3: Dramaturgy Architecture (Playbook Matrix -> McKee / Duarte / Dicks / Snyder)"]
    S3 --> S4["Stage 4: Voice-DNA Drafting & Mel'cuk/Kurylo Line Edit"]
    S4 --> S5["Stage 5: Deterministic Gate L4 (target_linter + eloquence audit + orthography)"]
    S5 -- "Defects > 0" --> S4
    S5 -- "PASS" --> S6["Stage 6: Memoria/Pronuntiatio Rehearsal OR Multi-Surface Campaign Rollout"]
```

---

## Etapy vykonannya

### Etap 1. Kalibruvannya 7 osey i fiksatsiya `Truth Packet`
- Vkhid: tema, tsilova audytoriya (`Axis 2`), byudzhet sliv/chasu, poverkhnya (`speech`, `book`, `article`, `presentation`).
- Vyklyk: `tqr eloquence plan --surface <slug> --audience <archetype> --intent <intent> --language <uk|en>`.
- Artefakt: **Truth Packet** (`Throughline <= 15` sliv, perevireni chysla/posylannya, test protylezhnosti Pochatok $\neq$ Kinets).

### Etap 2. Faktychne ta teoretychne zazemlennya
- Perevirte ponyattya y istorychni fakty cherez `worldview/` (`165,033` FTS5-zapysiv).
- Za potreby pidtyahnit pryklady dramaturhiyi abo rytorychnykh fihur cherez `tqr_eloquence_library_search` (`CAT-13` dlya naratolohiyi, `CAT-01..04` dlya rytoryky) i perekonaytesya v chynnosty standartiv cherez `tqr_eloquence_check_freshness`.

### Etap 3. Vybir i pobudova dramaturhichnoyi struktury
- Oberit model za `domains/eloquence/playbooks/storytelling-and-dramaturgy-selection-matrix.md`:
  - `speech` (5–18 khv) $\rightarrow$ Duarte *Sparkline* + Makki *Value-Charge Turn* + Chabbak *Scene Objective*;
  - `book` / dovhyy lonhrid $\rightarrow$ Aristotel (*Peripeteia/Anagnorisis*) + Makki + 15-bitna karta Snaydera;
  - suprovidni `social_media_post` $\rightarrow$ Metyu Diks (*5-Second Moment*).
- Vorota etapu: kozhna stsena zminyuye tsinnisnyy zaryad (`+` $\leftrightarrow$ `-`); ekspozytsiya podayetsya lyshe v tochtsi konfliktu.

### Etap 4. Napysannya ta liniyna redaktura zi zberezhennyam Voice-DNA
- Zavantazhte tsilovyy profil iz `domains/eloquence/personas/contributor/contributor_style_registry.json` ta `Protect-List`.
- Zastosuyte zakony zhyvoyi movy (`RB-08`, `RB-09`, `RB-13`), leksychni funktsiyi I. Melchuka dlya tochnykh kolokatsiy i metaboly Hrupy μ dlya tochnykh obraziv (nul porozhnikh metafor i AI-klishe `RB-10`).
- Zafiksuyte `ASD-STE100` u stani **OFF** (naratyvni ta ukrayinski poverkhni ne vykorystovuyut STE-100).

### Etap 5. Determinovanyy shlyuz yakosti (Gate L4)
1. Zapustit `domains/eloquence/scripts/target_linter.py --target <slug> --file <draft.md>`.
2. Dlya promov i mikroistoriy dodatkovo zapustit `domains/eloquence/scripts/ted_story_linter.py`.
3. Vykonayte `tqr eloquence audit --surface <slug> --file <draft.md>` (perevirka rytmu `stddev`, abzatsiv `<= 95` sliv, anty-AI-slop, 168 pravyl).
4. Dlya ukrayinskykh tekstiv vykonayte obov'yazkovyy prokhid `orthography` (`orthography 2026 §§ 1–168`).

### Etap 6. Post-prodakshn (Stsena abo Kaskadna kampaniya)
- **Dlya vystupu (`speech` + `presentation`):** Vykonayte kroky 5–6 ranbuku `domains/eloquence/runbooks/keynote-and-speech-production-runbook.md` (Method of Loci, rozmitka pauz `[|]/[||]/[|||]`, 3 prohony).
- **Dlya knyhy (`book`):** Proydit 5-prokhidnyy audyt za `domains/eloquence/runbooks/longform-book-and-monograph-editing-runbook.md` z `Audit Diff Matrix`.
- **Dlya rozshyrennya okhoplennya:** Perekoduyte Truth Packet na 5–6 poverkhon za `domains/eloquence/playbooks/multi-surface-throughline-campaign-playbook.md` ta [`inbound_executive_storytelling_funnel.md`](inbound_executive_storytelling_funnel.md).

---

## Pov'yazani resursy

- [`README.md`](README.md) — indeks usikh konveyeriv `workflows/`.
- [`inbound_executive_storytelling_funnel.md`](inbound_executive_storytelling_funnel.md) — 3-poverkhneva vkhidna voronka.
- `domains/eloquence/runbooks/keynote-and-speech-production-runbook.md` — pokrokovyy ranbuk promovy.
- `domains/eloquence/runbooks/longform-book-and-monograph-editing-runbook.md` — pokrokovyy ranbuk knyhy.
- `domains/eloquence/theory/narrative-dramaturgy-and-story-theory.md` — teoretychna baza dramaturhiyi.
