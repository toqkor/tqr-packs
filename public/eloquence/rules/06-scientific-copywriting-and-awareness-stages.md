---
type: Rule
title: "RB-06: Naukovyy kopiraytynh, stadiyi usvidomlennya i dokazove perekonannya (Scientific Copywriting, Awareness Stages & Evidence-Led Persuasion)"
description: "12 kanonichnykh pravyl naukovoho kopiraytynhu, kalibruvannya stadiy usvidomlennya Shvartsa y dokazovoho perekonannya (ELQ-R061..ELQ-R072) dlya lendinhiv, README, email, statey i vykonavchykh bryfiv."
tags: [eloquence, rules, copywriting, awareness-stages, persuasion, evidence, cat-04, cat-10]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-30T08:55:00Z" }
verified:
  - { by: "agent:antigravity", at: "2026-11-30T08:55:00Z" }
stale_after: "2027-05-30"
ccm_layer: rules
tqr_version: "2026.11.29"
---

# RB-06: Naukovyy kopiraytynh, stadiyi usvidomlennya i dokazove perekonannya

**Spine:** Perekonuy ne porozhnimy superlatyvamy, a vymiryanymy faktamy, tochnym popadannyam u stadiyu usvidomlennya chytacha, mekhanizmom Reason-Why ta chesnymy mezhamy zastosuvannya.

- **Katehoriyi:** `CAT-10`, `CAT-04`
- **Pidporyadkovanyy skil:** `eloquence-persuasive-copy`
- **Diapazon pravyl:** `ELQ-R061` .. `ELQ-R072`

---

## Zvedena tablytsya pravyl (`ELQ-R061` – `ELQ-R072`)

| ID | Nazva | Aksioma | Antypatern | Perevirka |
| :--- | :--- | :--- | :--- | :--- |
| `ELQ-R061` | Konkretna tsyfra b'ye porozhniy superlatyv (Hopkins) | «Naykrashchyy u klasi» ne perekonuye nikoho; tochni vymiryuvannya («znyzhuye latentnist z 420 ms do 19 ms») perekonuyut myttyevo. | Vzhyvannya «blyskavychno shvydkyy», «revolyutsiynyy», «svitovoho rivnya» bez tsyfr. | `superlative_without_proof` |
| `ELQ-R062` | Kalibruvannya vstupu pid 5 stadiy usvidomlennya (Schwartz) | Most-Aware potrebuye oferu/dokazu; Product-Aware — dyferentsiatsiyi; Solution-Aware — mekhanizmu; Problem-Aware — empatiyi do bolyu; Unaware — istoriyi. | Nav'yazuvannya CLI-praportsiv vstanovlennya chytachu na stadiyi Unaware, yakyy shche ne vidchuvaye bolyu. | `hook_length_check` |
| `ELQ-R063` | Kozhna obitsyanka vymahaye prychyny 'Chomu' (Reason-Why) | Chytachi znetsinyuyut vyhody, doky ne pobachat tochnyy mekhanizm, shcho yikh porodzhuye. | Perelik 5 bulitiv iz perevahamy bez zhodnoho poyasnennya, yak systema yikh dosyahaye. | `evidence_mechanism_takeaway` |
| `ELQ-R064` | Chitka dyferentsiyna propozytsiya (USP, Reeves) | Sylna propozytsiya nazyvaye tochnu vyhodu, dovodyt yiyi vidminnist vid konkurentiv i lehko zapam'yatovuyetsya. | Zahalni misiyni slohany, yaki pidiyshly b bud-yakomu konkurentu. | `throughline_lock` |
| `ELQ-R065` | Zaholovok nese 80% uvahy (Ogilvy) | Zaholovok chytayut u 5 raziv chastishe za osnovnyy tekst; ne marnuyte zaholovky na kalambury, shcho khovayut sut. | Rozplyvchasti zaholovky na kshtalt «Vstup», «Dumky» chy «Nova era». | `topic_title_slide_without_assertion` |
| `ELQ-R066` | Kovzka hirka: meta pershoho rechennya — zmusyty prochytaty druhe (Sugarman) | Korotki yaskravi pochatkovi ryadky stvoryuyut inertsiyu, shchob chytach lehko zanuryvsya u skladnyy tekhnichnyy dokaz. | Pochatok iz 65-slivnoho vstupnoho abzatsu-rozihrivu. | `hook_length_check` |
| `ELQ-R067` | 6 pryntsypiv zhyvuchosti idey SUCCESs (Braty Khizy) | Ideyi chiplyayut, koly zvedeni do prostoho yadra, porushuyut ochikuvannya, mayut sensorni detali y spyrayutsya na pravdyvi istoriyi. | Abstraktnyy zharhon («optymizatsiya kros-funktsionalnoho uzhodzhennya»), shcho vyvitryuyetsya za 10 sekund. | `concrete_scene_check` |
| `ELQ-R068` | Etychni tryhery Chaldini: vzayemnist, defitsyt, sotsialnyy dokaz | Realni benchmarky, prozori kompromisy y koryst napered buduyut tryvalu doviru bez temnykh paterniv. | Vyhadani taymery zvorotnoho vidliku abo neperevireni banery «nam doviryayut tysyachi». | `weasel_vague_attribution` |
| `ELQ-R069` | Pereviryay tezu konkretnym rezultatom, a ne zdohadom (Caples) | Pokazuyte tochni vymiryani bazovi liniyi «Do i Pislya», a ne hipotetychni obitsyanky. | Obitsyanky rozmytykh pokrashchen bez bazovoyi tochky vidliku. | `evidence_mechanism_takeaway` |
| `ELQ-R070` | Vkhid u rozmovu, yaka vzhe tryvaye v holovi chytacha (Collier) | Zustrinte aktyvne tertya chytacha ranishe, nizh zaprovadzhuvaty slovnyk vlasnoho freymvorku. | Zmushuvannya chytacha vyvchyty 6 vnutrishnikh akronimiv, persh nizh vin zrozumiye, navishcho tse potribno. | `jargon_budget_check` |
| `ELQ-R071` | Sotsialna valyuta i praktychna koryst STEPPS (Berger) | Lyudy dilyatsya materialamy, yaki roblyat yikh rozumnishymy, vyrishuyut nehaynu zadachu abo mayut chitkyy tryher. | Publikatsiya zahalnykh ohlyadiv, yaki bud-khto mozhe zheneruvaty odnym promptom. | `ai_slop_detected` |
| `ELQ-R072` | Rozdil 'Koly NE vykorystovuvaty' pidsylyuye doviru | Vyznannya tochnykh mezh, de instrument abo arhument ne pratsyuye, znimaye opir do reklamy y perebilshen. | Tverdzhennya, shcho rishennya pratsyuye universalno dlya bud-yakoyi zadachi. | `when_not_to_use_present` |

---

---

## Deep Reference

See the unabridged specification in [06-scientific-copywriting-and-awareness-stages-deep-reference.md](../references/rules/06-scientific-copywriting-and-awareness-stages-deep-reference.md).
