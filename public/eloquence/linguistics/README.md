---
type: Reference
title: "Ukrainian Linguistics & Euphony Hub (`domain:eloquence/linguistics`)"
description: "L1/L2 router for Ukrainian historical linguistics, euphony (mylozvuchnist), Potebnia's inner form, the 47-entry Izbornyk linguistics catalog, translator training, and Mel'cuk lexical functions."
tags: [tqr, ccm, domain, eloquence, linguistics, ukrainian, euphony, izbornyk, melchuk, translation]
status: stable
generated: { by: "agent:antigravity", at: "2026-12-15T10:40:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: domain
x-tqr-version: "2027.01.03"
---

# Ukrainian Linguistics & Euphony (`linguistics/`)

**Spine:** *Latinitas* (Canon III `Elocutio`) = fonetychna mylozvuchnist + vnutrishnya forma slova (O. Potebnya) + pytomyy ukrayinskyy syntaksys.

Tsey piddomen zabezpechuye movnu chystotu, fonetychnu plynnist i stylistychnu tochnist ukrayinskykh tekstiv u systemi `eloquence-architect`. Vin poyednuye operatsiyni pravyla mylozvuchnosti z veryfikovanym korpusom klasychnoho ukrayinskoho movoznavstva z portalu **«Izbornyk»** (`47` resursiv, `manifest arkhivu`).

---

## 🧭 Navihatsiya piddomenu (JIT Routing)

| Fayl | Typ | Pryznachennya | Koly chytaty |
| :--- | :---: | :--- | :--- |
| [`_index.md`](_index.md) | `Reference` | Strukturnyy indeks dyrektoriyi `linguistics/` ta arkhivu. | Poshuk artefaktiv i perevirka pokryttya. |
| [`ukrainian_linguistic_richness_and_euphony_rules.md`](ukrainian_linguistic_richness_and_euphony_rules.md) | `Rule` | Operatsiyni pravyla ukrayinskoyi *Latinitas*: `u/v`, `i/y/ta`, `z/iz/zi`, vnutrishnya forma slova, klychnyy vidminok, aktyvni diyeprykmetnyky, kalibruvannya rehistru. | **Obov'yazkovo** pered heneratsiyeyu, redahuvannyam abo retsenzuvannyam bud-yakoho ukrayinomovnoho tekstu. |
| [`izbornyk_ukrainian_linguistics_catalog.md`](izbornyk_ukrainian_linguistics_catalog.md) | `Reference` | Povnyy anotovanyy kataloh iz `47` movoznavchykh prats portalu «Izbornyk» (`4` tematychni treky + stsenariyi vykorystannya v `eloquence-architect`). | Etymolohichna veryfikatsiya, istoriya normy, dobir pytomykh koreniv i stylistychnykh pretsedentiv. |
| [`translation-training-and-lexical-functions.md`](translation-training-and-lexical-functions.md) | `Reference` | Treninh perekladacha I. Aleksyeyevoyi + leksychni funktsiyi I. Melchuka (`Magn`, `Oper1`, `Func0`, `Real1`, `Conv21`) dlya semantychno-invariantnoho perefrazuvannya. | Peredperekladatskyy analiz, usunennya kalok i zberezhennya zmistu pid chas perepysuvannya. |

---

## 🔗 Zv'yazky z inshymy modulyamy `domain:eloquence`

- **Holovnyy router domenu:** [`../ccm/README.md`](../ccm/README.md)
- **Redahuvannya ta korektura:** [`../editing/README.md`](../editing/README.md)
- **Pravyla zhyvoyi movy:** [`../rules/living-speech-and-persuasion.md`](../rules/living-speech-and-persuasion.md)
- **Arkhiv vykhidnoho katalohu:** [`archive/inmovozn_parsed_catalog.json`](archive/inmovozn_parsed_catalog.json) · [`archive/manifest.json`](archive/manifest.json)

---

## Pre-Send Quality Checklist

- [ ] Perevireno cherhuvannya `u/v`, `i/y/ta`, `z/iz/zi` na stykakh sliv (`ukrainian_linguistic_richness_and_euphony_rules.md`).
- [ ] Zamineno kantselyaryzmy ta aktyvni diyeprykmetnyky na pytomi diyeslivni konstruktsiyi.
- [ ] Zberezheno klychnyy vidminok u zvertannyakh.
- [ ] Perevireno rehistr vidpovidno do tsilovoho formatu (`speech`, `social_media_post`, `research`, `article`).

## References

- [Treninh perekladacha ta leksychni funktsiyi Melchuka](translation-training-and-lexical-functions.md)
- [Manifest arkhivu `inmovozn_parsed_catalog.json`](archive/manifest.json)
- `Parsenyy kataloh «Izbornyk» (47 zapysiv)`
- [Portal «Izbornyk» — Movoznavstvo](http://litopys.org.ua/links/inmovozn.htm)
