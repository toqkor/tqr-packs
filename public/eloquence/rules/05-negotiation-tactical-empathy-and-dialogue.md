---
type: Rule
title: "RB-05: Peremovyny, taktychna empatiya, aktyvne slukhannya i dialoh (Negotiation, Tactical Empathy, Active Listening & Dialogue)"
description: "12 kanonichnykh pravyl peremovyn, taktychnoyi empatiyi, aktyvnoho slukhannya y kooperatyvnoho dialohu (ELQ-R049..ELQ-R060) dlya email, mesendzheriv, RFC, AI-vidpovidey i zhyvykh obhovoren."
tags: [eloquence, rules, negotiation, tactical-empathy, dialogue, active-listening, cat-03, cat-05]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-30T08:55:00Z" }
verified:
  - { by: "agent:antigravity", at: "2026-11-30T08:55:00Z" }
stale_after: "2027-05-30"
ccm_layer: rules
tqr_version: "2026.11.29"
---

# RB-05: Peremovyny, taktychna empatiya, aktyvne slukhannya i dialoh

**Spine:** Spochatku znimy zakhysnu reaktsiyu spivrozmovnyka cherez tochnu taktychnu empatiyu, neytralne markuvannya y parafraz — i lyshe potim proponuy umovy, spyrayuchys na ob'yektyvni kryteriyi ta kooperatyvni maksymy.

- **Katehoriyi:** `CAT-03`, `CAT-05`
- **Pidporyadkovanyy skil:** `eloquence-negotiation-dialogue`
- **Diapazon pravyl:** `ELQ-R049` .. `ELQ-R060`

---

## Zvedena tablytsya pravyl (`ELQ-R049` – `ELQ-R060`)

| ID | Nazva | Aksioma | Antypatern | Perevirka |
| :--- | :--- | :--- | :--- | :--- |
| `ELQ-R049` | Taktychna empatiya pered arhumentatsiyeyu (Voss) | Tochne formulyuvannya perspektyvy spivrozmovnyka hasyt reaktsiyu zahrozy y vidkryvaye ratsionalnyy kompromis. | Tysk vlasnoyu lohikoyu, poky spivrozmovnyk pochuvayetsya nepochutym. | `calibrated_empathy_check` |
| `ELQ-R050` | Viddzerkalennya (Mirroring) 1–3 klyuchovykh sliv + pauza | Povtor ostannikh 1–3 klyuchovykh sliv iz pytalnoyu intonatsiyeyu sponukaye do rozkryttya bez konfrontatsiyi. | Perebyvannya kontrarhumentamy do vyyavlennya spravzhnoho obmezhennya. | `concise_turn_check` |
| `ELQ-R051` | Neytralne markuvannya emotsiy ('Skhozhe, shcho...') | Nazyvannya nevyslovlenoho strakhu chy frustratsiyi u neytralniy ramtsi tretoyi osoby znimaye vorozhist. | Frazy «Vy zanadto emotsiyni / zakhyshchayetes» abo «Ya rozumiyu, shcho vy vidchuvayete». | `calibrated_empathy_check` |
| `ELQ-R052` | Audyt zvynuvachen na starti (Accusation Audit) | Perelichit usi zhorstki prypushchennya, yaki oponent mozhe maty pro vashu propozytsiyu, do toho yak vin yikh ozvuchyt. | Spodivannya, shcho spivrozmovnyk ne pomityt byudzhetnykh abo chasovykh ryzykiv. | `steelman_concession_check` |
| `ELQ-R053` | Kalibrovani zapytannya 'Yak/Shcho' zamist zakhysnoho 'Chomu' | «Chomu» provokuye zvynuvachennya y zakhyst; «Yak» i «Shcho» zaluchayut spivrozmovnyka do rozv'yazannya vashoho obmezhennya. | Zapytannya «Chomu vy ne zadeployily patch vchasno?» u Slack abo email. | `why_accusatory_question` |
| `ELQ-R054` | Prahny 'Same tak' i bezpechnoho 'Ni' zamist falshyvoho 'Tak' | Rezyume, shcho vyklykaye «Same tak», buduye realne uzhodzhennya; zaproshennya do «Ni» zberihaye avtonomiyu. | Zatyskannya steykkholderiv pytannyam «Vy pohodzhuyetes, shcho tse chudovo?». | `calibrated_empathy_check` |
| `ELQ-R055` | Aktyvne slukhannya y parafraz Rodzhersa pered vidpoviddyu | Perekaz tezy spivrozmovnyka do yoho zadovolennya usuvaye 80% rozbizhnostey i khybnykh superechok. | Vidpovid na te, shcho vy sami dodumaly za spivrozmovnyka. | `steelman_concession_check` |
| `ELQ-R056` | Pidvishuvannya prypushchen u dialozi (David Bohm) | U dialozi trymayte vlasni prypushchennya vidkryto pered hrupoyu, a ne zakhyshchayte terytoriyu. | Peretvorennya arkhitekturnykh rev'yu na eho-bytvy z nulovoyu sumoyu. | `hedging_precision_check` |
| `ELQ-R057` | Prysutnist 'Ya — Ty' zamist instrumentalnoho 'Ya — Vono' | Povaha do intelektu y sub'yektnosti chytacha stvoryuye teplishu y dovirlyvishu prozu, nizh manipulyatsiya. | Vykorystannya temnykh paterniv terminovosti abo zverkhnikh shabloniv. | `ai_slop_detected` |
| `ELQ-R058` | Chotyry maksymy kooperatsiyi Hraysa | Davay rivno stilky informatsiyi, skilky treba (Quantity), pravdu (Quality), po suti (Relation), bez tumanu (Manner). | Zakharashchennya prostykh vidpovidey zayvymy dyskleymeramy y perekazamy pidruchnyka. | `rlhf_throat_clearing` |
| `ELQ-R059` | Opora na ob'yektyvni kryteriyi ta BATNA (Harvard) | Vidokremlyuyte lyudey vid problemy, fokusuytes na interesakh i vyrishuyte spory zovnishnimy benchmarkamy. | Peretvorennya peremovyn shchodo skoupu chy kompensatsiyi na zmahannya vpertosti. | `evidence_mechanism_takeaway` |
| `ELQ-R060` | Etyket NoHello i zavershenoho zapytu v odnomu povidomlenni | Oholene «Pryvit» abo «Ye khvylyna?» krade asynkhronnyy fokus; ob'yednuyte vitannya, kontekst i zapyt v odnomu povidomlenni. | Nadsylannya 4 frahmentovanykh pinhiv u Slack («Pryvit», «Ty tut?», «Shvydke pytannya...»). | `single_message_ask_check` |

---

---

## Deep Reference

See the unabridged specification in [05-negotiation-tactical-empathy-and-dialogue-deep-reference.md](../references/rules/05-negotiation-tactical-empathy-and-dialogue-deep-reference.md).
