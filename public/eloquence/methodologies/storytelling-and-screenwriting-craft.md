---
type: Reference
title: "Methodology — Storytelling, Screenwriting Craft & Narrative Conflict"
description: "Operational methodology uniting Aristotle's Poetics, Robert McKee's value-charge scene design, Blake Snyder's beat architecture, Ivana Chubbuck's objective-obstacle method, Matthew Dicks's 5-Second Moment, and Nancy Duarte's Sparkline."
tags: [eloquence, methodology, storytelling, screenwriting, dramaturgy, mckee, dicks, duarte, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-12-15T10:50:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: methodology
x-tqr-version: "2027.01.03"
---

# Metodolohiya storitelinhu, kinostsenarnoyi maysternosti ta dramaturhiyi konfliktu

**Spine:** Istoriya — tse ne khronolohiya podiy, a **kerovana zmina tsinnisnoho zaryadu cherez konflikt** (R. Makki), yaka zavershuyetsya myttyu vnutrishnoyi abo stratehichnoyi transformatsiyi (*5-Second Moment* M. Diksa) i zakriplyuye odnu naskriznu dumku (`<= 15` sliv).

---

## 1. Teoretychni opory metodolohiyi

| Mayster / Shkola | Klyuchovyy konstrukt | Operatsiyna vymoha v `domain:eloquence` |
| :--- | :--- | :--- |
| **Aristotel (*Poetyka*)** | *Mythos* (prychynno-naslidkova fabula), perypetiya (*peripeteia*), upiznavannya (*anagnorisis*) | Zv'yazok podiy cherez **«tomu shcho / ale»**, nikoly cherez plaske «a potim… a potim…» (`ELQ-R149`) |
| **Robert Makki (*Story*)** | Tsinnisnyy zaryad stseny (`+` -> `-` abo `-` -> `+`), rozryv mizh ochikuvannyam i rezultatom (*The Gap*), vybir pid tyskom | Kozhna stsena zminyuye stan heroya; yakshcho zaryad na vkhodi y vykhodi odnakovyy — stsenu vyrizaty (`ELQ-R146`) |
| **Bleyk Snayder (*Save the Cat*)** | 15-bitna struktura, *Logline* z ironiyeyu y stavkoyu, *Catalyst*, *Midpoint*, *All Is Lost* | Dlya dovhykh vystupiv (`speech`) i knyh (`book`) fiksuvaty *Logline* ta tochku nepovernennya do napysannya pershoho rozdilu |
| **Ivana Chabbak (*The Power of the Actor*)** | Nadzavdannya (*Overall Objective*), stsenichna meta, konkretna pereshkoda (*Obstacle*), zhyttyeva pidstanovka | Protahonist zavzhdy diye aktyvno proty oporu, a ne pasyvno «perezhyvaye obstavyny» (`ELQ-R150`) |
| **Mettyu Diks (*Storyworthy*)** | **5-sekundnyy moment** (*Five-Second Moment*), pochatok z protylezhnoho kintsya (*Beginning = Opposite of End*), pryntsyp «vecheri» (*Dinner Test*) | Buduvaty kozhnu zhyvu istoriyu nazad — vid 5-sekundnoyi myti prozrinnya do kontrastnoyi pochatkovoyi stseny (`ELQ-R148`) |
| **Nensi Duarte (*Resonate*)** | Ostsylyatsiya *What Is* ↔ *What Could Be*, kulminatsiya *S.T.A.R. Moment*, zaklyk *New Bliss* | Dlya klyuchovykh dopovidey (`speech`, `presentation`) cherhuvaty realne tertya y bachennya rishennya minimum dvichi |

---

## 2. Pokrokovyy alhorytm pobudovy istoriyi (6 etapiv)

1. **Zafiksuyte naskriznu dumku (*Throughline*):** Odne rechennya `<= 15` sliv. Use, shcho ne pratsyuye na tsyu dumku, — zayve.
2. **Znaydit 5-sekundnyy moment:** Vyznachte tochnu myt, koly heroy (komanda, kliyent, doslidnyk) pobachyv realnist inakshe abo ukhvalyv nezvorotne rishennya.
3. **Zadayte kontrastnyy vkhid (Makki × Diks):** Pochnit yakomoha blyzhche do intsydentu zlamu (*in medias res*) u tochtsi z protylezhnym tsinnisnym zaryadom.
4. **Pobuduyte konflikt cherez rozryv (*The Gap*):** Heroy robyt ratsionalnu diyu -> svit vidpovidaye nespodivanym oporom -> stavka zrostaye -> heroy zmushenyy zrobyty vazhchyy vybir.
5. **Ochystit stsenu vid abstraktsiy:** Zaminit perekazy (*«bulo vazhko»*) na sposterezhuvani detali (chas, tsyfra, replika, fizychna diya — `ELQ-R145`).
6. **Vidkalibruyte rytm i pauzy:** Pered kulminatsiyeyu zmenshuyte dovzhynu rechen (`3–7` sliv) i stavte yavnu 2-sekundnu pauzu (`pause-effect`, `ted_story_linter.py`).

---

## 3. Zastosuvannya za poverkhnyamy

- **`speech` (TED / Keynote):** Povna duha Duarte + 1–2 stsenichni istoriyi z 5-sekundnym zlamom + `125–145` WPM.
- **`social_media_post` (LinkedIn / Medium):** Stysla odnostsenna duha (`85–220` sliv): khuk-stsena -> intsydent -> 5-sekundne prozrinnya -> konkretnyy vysnovok.
- **`article` / `book`:** Bahatosharovi syuzhetni arky rozdiliv, de intelektualne vidkryttya podano yak rozv'yazannya doslidnytskoho konfliktu.

## When NOT to Use

Ne nav'yazuyte dramaturhichni arky, saspens chy intryhu v sukhi dovidnyky (`docs_runbook`), entsyklopedychni statti editorial_corpus (`encyclopedic_article`), API-spetsyfikatsiyi abo ekstreni SRE-spovishchennya (`slack_messengers` war-room), de chytachevi potribna vidpovid u pershomu ryadku.

## References

- [`../rules/13-storytelling-dramaturgy-and-narrative-conflict.md`](../rules/13-storytelling-dramaturgy-and-narrative-conflict.md) — Pravyla `ELQ-R145..R156`.
- [`../rules/04-storytelling-dramaturgy-and-keynote-arcs.md`](../rules/04-storytelling-dramaturgy-and-keynote-arcs.md) — Pravyla `ELQ-R037..R048`.
- [`../practices_and_examples/EX-10-storytelling-five-second-turn.md`](../practices_and_examples/EX-10-storytelling-five-second-turn.md) — Pratsyuyuchyy pryklad transformatsiyi stseny.
- [`agent_instructions_eloquence.md`](agent_instructions_eloquence.md) — Holovna metodolohiya domenu.
