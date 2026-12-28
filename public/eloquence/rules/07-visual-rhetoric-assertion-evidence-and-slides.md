---
type: Rule
title: "RB-07: Vizualna rytoryka, Assertion-Evidence slaydy i pryntsyp piramidy (Visual Rhetoric, Assertion-Evidence Slides & Pyramid Principle)"
description: "12 kanonichnykh pravyl vizualnoyi rytoryky, slaydiv Assertion-Evidence, pryntsypu piramidy Minto, SCQA ta veb-skanovanosti (ELQ-R073..ELQ-R084)."
tags: [eloquence, rules, visual-rhetoric, assertion-evidence, slides, pyramid-principle, scqa, cat-07, cat-09]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-30T08:55:00Z" }
verified:
  - { by: "agent:antigravity", at: "2026-11-30T08:55:00Z" }
stale_after: "2027-05-30"
ccm_layer: rules
tqr_version: "2026.11.29"
---

# RB-07: Vizualna rytoryka, Assertion-Evidence slaydy i pryntsyp piramidy

**Spine:** Podavay holovnyy vysnovok pershym (BLUF / Minto Pyramid), formulyuy zaholovky slaydiv yak povni tverdzhennya z vizualnym dokazom i trymay prostir chystym vid vizualnoho shumu.

- **Katehoriyi:** `CAT-07`, `CAT-09`
- **Pidporyadkovanyy skil:** `eloquence-persuasive-copy`
- **Diapazon pravyl:** `ELQ-R073` .. `ELQ-R084`

---

## Zvedena tablytsya pravyl (`ELQ-R073` – `ELQ-R084`)

| ID | Nazva | Aksioma | Antypatern | Perevirka |
| :--- | :--- | :--- | :--- | :--- |
| `ELQ-R073` | Zaholovok slayda — povne rechennya-tverdzhennya (Alley) | Zaminit rozplyvchasti yarlyky («Rezultaty», «Arkhitektura») na povni faktychni tverdzhennya, shchob zaholovky sami utvoryuvaly executive summary. | Vykorystannya 1–2-slivnykh imennykovykh yarlykiv yak zaholovkiv slaydiv. | `topic_title_slide_without_assertion` |
| `ELQ-R074` | Vizualnyy dokaz zamist stin bulitiv na slaydi | Audytoriya ne mozhe odnochasno chytaty shchilni abzatsy y slukhaty; poyednuyte zaholovky-tverdzhennya z diahramamy, hrafikamy abo tablytsyamy. | Zapykhuvannya 8 vkladenykh bulit-rechen na odyn slayd. | `list_density_guard` |
| `ELQ-R075` | Minimalizm Presentation Zen: spivvidnoshennya syhnal/shum | Prybyrayte dekoratyvni ramky, stokovi ikonky y zayvi lohotypy, shchob oko myttyevo fiksuvalo fokusnu tochku. | Dodavannya dekoratyvnykh ikonok i hradiyentnykh ramok navkolo kozhnoyi metryky. | `decorative_emoji_bullets` |
| `ELQ-R076` | Pryntsyp piramidy Minto: holovna vidpovid pershoyu (BLUF) | Kerivnyky chytayut zhory donyzu; formulyuyte vysnovok pershym, a pidtrymuvalni dokazy hrupuyte pid nym. | Napysannya memorandumiv u styli «detektyva», de rishennya skhovane v ostannomu abzatsi. | `bluf_opening` |
| `ELQ-R077` | Ramka SCQA (Situation -> Complication -> Question -> Answer) | Zafiksuyte spilnu realnist (S), vvedit zminu-uskladnennya (C), sformulyuyte tochne zapytannya (Q) i dayte vidpovid (A). | Strybok u tekhnichni rishennya bez poyasnennya, yake same uskladnennya zminylo sytuatsiyu. | `bluf_opening` |
| `ELQ-R078` | Skhema rezultativ: Evidence -> Mechanism -> Human Takeaway | Sami po sobi tsyfry ne poyasnyuyut prychynnosti chy nastupnykh diy; zavzhdy poyednuyte metryku z mekhanizmom i rishennyam. | Skydannya syroho JSON benchmarkiv chy vidsotkiv bez poyasnennya «chomu» i «shcho zminyuyetsya». | `conclusion_framing_ok` |
| `ELQ-R079` | Tablytsi dlya paralelnoho porivnyannya kompromisiv | Bahatoatrybutni porivnyannya u prozi zmushuyut do liniynoho perechytuvannya; vyrivnyani tablytsi rozkryvayut kompromisy z odnoho pohlyadu. | Napysannya 3 povtoryuvanykh abzatsiv iz porivnyannyam Variantiv A, B i C za latentnistyu y tsinoyu. | `table_comparison_check` |
| `ELQ-R080` | F-patern skanuvannya i zmistovni pidzaholovky dlya vebu | Veb-chytachi skanuyut zaholovky, pershi ryadky y vydileni yakori, persh nizh zanurytysya u hlyboke chytannya. | Publikatsiya sutsilnykh «stin tekstu» na 800 sliv na veb-storinkakh. | `wall_of_text_paragraph` |
| `ELQ-R081` | Odyn mesydzh na slayd (Pravylo 10/20/30) | Yakshcho slaydu potribni dva nepov'yazani hrafiky — rozbyyte yoho na dva slaydy; nikoly ne zmenshuyte shryft nyzhche chytabelnosti. | Styskannya tablytsi Excel na slayd shryftom 10pt. | `surface_word_budget` |
| `ELQ-R082` | Diahramy dlya potokiv, staniv i zalezhnostey | Perekhody staniv, payplayny ta prychynni DAG shvydshe pereviryayutsya vizualno, nizh u vkladeniy prozi. | Opys 7-vuzlovoyi mashyny staniv vyklyuchno prozovymy abzatsamy. | `diagram_flow_check` |
| `ELQ-R083` | Dozovane zhyrne vydilennya na pochatku punktiv | Poslidovni bulity formatu `**Aspekt:** poyasnennya` syhnalizuyut syntetychne LLM-formatuvannya zamist zv'yaznoyi lyudskoyi prozy. | Oformlennya kozhnoho abzatsu yak bulita, shcho pochynayetsya z `**Key Point:**`. | `bold_lead_in_bullet_monotony` |
| `ELQ-R084` | Zaborona dekoratyvnykh emodzi-bulitiv u diloviy prozi | Bulity z `🚀✨💡🔥` znyzhuyut spryymanyy avtorytet u tekhnichnykh, akademichnykh i kerivnykh dokumentakh. | Dodavannya raket ta iskor pered zaholovkamy RFC abo punktamy changelog. | `decorative_emoji_bullets` |

---

---

## Deep Reference

See the unabridged specification in [07-visual-rhetoric-assertion-evidence-and-slides-deep-reference.md](../references/rules/07-visual-rhetoric-assertion-evidence-and-slides-deep-reference.md).
