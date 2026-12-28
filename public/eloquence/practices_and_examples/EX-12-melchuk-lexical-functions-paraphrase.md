---
type: Reference
title: "EX-12: Semantic-Invariant Paraphrasing via Mel'cuk Lexical Functions (UK & EN)"
description: "Worked Before -> Diagnosis -> After transformation demonstrating Igor Mel'cuk's lexical functions (Oper1, Magn, Func0, Real1, Conv21) to eliminate Ukrainian bureaucratic calques while keeping propositions 100% invariant."
tags: [eloquence, examples, melchuk, lexical-functions, meaning-text, ukrainian, paraphrase, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-12-15T10:45:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: L2
x-tqr-version: "2027.01.03"
---

# EX-12: Semantychno-invariantne perefrazuvannya cherez leksychni funktsiyi I. Melchuka

**Surface:** `article` / `research` / `executive_brief` · **Pillar:** Ukrainian Linguistics & MTT · **Rules:** `ELQ-R097..R108`, `ELQ-R120`.

---

## 1. Do pravky (Before — kantselyarski kalky i mertvi diyeslova-zv'yazky)

> «U danomu doslidzhenni pryymaly uchast 140 inzheneriv. Provedennya refaktorynhu zdiysnylo duzhe velykyy vplyv na znyzhennya kilkosti zboyiv. Takozh malo mistse suttyeve skorochennya chasu vidhuku, vnaslidok choho komandoyu bulo vykonano vymohy SLA bez zhodnoho porushennya.»

### Diahnostyka cherez leksychni funktsiyi I. Melchuka

| Frahment *Before* | Defekt | Tochna leksychna funktsiya (`f(X)`) | Pytoma ukrayinska forma |
| :--- | :--- | :--- | :--- |
| *pryymaly uchast* | Kalka z ros. *prynymat uchastye* | `Oper1(uchast)` | **braly uchast** |
| *zdiysnylo duzhe velykyy vplyv* | Rozshcheplenyy prysudok + slabkyy intensyfikator | `Oper1(vplyv)` + `Magn(vplyv)` (abo chyste diyeslovo) | **spravylo vidchutnyy vplyv** / **rizko zmenshylo** |
| *malo mistse skorochennya* | Kantselyaryt *«maty mistse»* | `Func0(skorochennya)` -> diyeslivna transformatsiya | **skorotyvsya** |
| *komandoyu bulo vykonano vymohy* | Nezhrabnyy pasyv iz tvorchym vidminkom diyacha | `Conv21` -> aktyvnyy sub'yekt + `Real1(vymohy)` | **komanda dotrymala vymoh SLA** |
| *u danomu doslidzhenni* | Kantselyaryt *danyy* zamist *tsey* | Vkazivna zamina | **u tsomu doslidzhenni** |

---

## 2. Pislya pravky (After — 100% zberezhennya zmistu, pryrodnyy ukrayinskyy syntaksys)

> «U tsomu doslidzhenni vzyaly uchast 140 inzheneriv. Refaktorynh rizko zmenshyv kilkist zboyiv i skorotyv chas vidhuku, zavdyaky chomu komanda dotrymala vsikh vymoh SLA bez zhodnoho porushennya.»

---

## 3. Anhliyska paralel (`EN` MTT Paraphrase)

- **Before (bloated nominalizations):** *"The execution of the index migration exerted a very large positive impact on the reduction of query latency, and compliance with the 50 ms p99 target was achieved by the storage team."* (`34` words)
- **MTT Operations:** Replace `Oper1(impact)` + `Magn` -> direct verb *cut*; apply `Conv21` to restore actor subject (`the storage team`); apply `Real1(target)` -> *met*.
- **After:** *"The index migration cut query latency sharply, and the storage team met the 50 ms p99 target."* (`17` words — 50% shorter, 0 semantic loss).

---

## 4. Avtomatychna perevirka invariantnosti

```bash
python3 -m tqr eloquence preserve \
  --original-text "U danomu doslidzhenni pryymaly uchast 140 inzheneriv..." \
  --text "U tsomu doslidzhenni vzyaly uchast 140 inzheneriv..." --json
```

## References

- [`../linguistics/translation-training-and-lexical-functions.md`](../linguistics/translation-training-and-lexical-functions.md)
- [`../methodologies/discourse-semiotics-and-meaning-text.md`](../methodologies/discourse-semiotics-and-meaning-text.md)
- [`../rules/09-ukrainian-latinitas-euphony-and-antikantselearyt.md`](../rules/09-ukrainian-latinitas-euphony-and-antikantselearyt.md)
