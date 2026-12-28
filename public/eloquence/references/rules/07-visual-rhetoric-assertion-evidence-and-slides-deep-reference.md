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

## Detalnyy opys pravyl

### `ELQ-R073` — Zaholovok slayda — povne rechennya-tverdzhennya (Alley)
* **English Title:** Write Slide Headlines as Full-Sentence Assertions (<= 12-15 Words)
* **Slug:** `assertion_evidence_slide_headline` | **Severity:** `critical` | **Check ID:** `topic_title_slide_without_assertion`
* **Tsilovi poverkhni:** `presentation`, `research` | **Intenty:** `inform_explain`, `persuade_decide` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Zaminit rozplyvchasti tematychni yarlyky («Rezultaty», «Arkhitektura») na povni faktychni tverdzhennya (≤ 12–15 sliv), shchob sami zaholovky utvoryuvaly zv'yazne executive summary.
- **Pershodzherela:** Alley *The Craft of Scientific Presentations* (CAT-07).
- **Antypatern:** Vykorystovuvaty 1–2-slivni imennykovi yarlyky yak nazvy slaydiv.
- **Praktychne zastosuvannya:** Pereviryayte, shchob kozhen zaholovok slayda mistyv osobove diyeslovo (finite verb), yake fiksuye holovnyy vysnovok.
- **Koly NE zastosovuvaty:** Tytulnyy obkladynkovyy slayd (`Title cover slide`).

---

### `ELQ-R074` — Vizualnyy dokaz zamist stin bulitiv na slaydi
* **English Title:** Replace Slide Bullet Walls with Visual Evidence
* **Slug:** `visual_evidence_over_bullet_walls` | **Severity:** `high` | **Check ID:** `list_density_guard`
* **Tsilovi poverkhni:** `presentation` | **Intenty:** `inform_explain`, `persuade_decide` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Audytoriya ne zdatna odnochasno chytaty shchilni abzatsy tekstu y slukhaty dopovidacha; poyednuyte zaholovky-tverdzhennya z diahramamy, hrafikamy abo tablytsyamy.
- **Pershodzherela:** Alley *The Craft of Scientific Presentations* (CAT-07); Reynolds *Presentation Zen* (CAT-07).
- **Antypatern:** Vmishchuvaty 8 vkladenykh bulit-rechen na odyn slayd.
- **Praktychne zastosuvannya:** Obmezhuyte tekstovu chastynu slayda styslymy pidpysamy-vynoskamy (callout labels) ta vizualnym dokazom.
- **Koly NE zastosovuvaty:** Pysmovi rozhornuti RFC (`Written long-form RFCs`).

---

### `ELQ-R075` — Minimalizm Presentation Zen: spivvidnoshennya syhnal/shum
* **English Title:** Maximize Visual Signal-to-Noise Ratio and Whitespace
* **Slug:** `signal_to_noise_zen_reynolds` | **Severity:** `medium` | **Check ID:** `decorative_emoji_bullets`
* **Tsilovi poverkhni:** `presentation`, `website` | **Intenty:** `inform_explain`, `persuade_decide` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Prybyrayte dekoratyvni ramky, stokovyy klipart i dublovani lohotypy, shchob pohlyad myttyevo fiksuvavsya na fokusniy tochtsi.
- **Pershodzherela:** Reynolds *Presentation Zen* (CAT-07); Tufte *The Visual Display of Quantitative Information*.
- **Antypatern:** Dodavaty dekoratyvni ikonky y hradiyentni boksy navkolo kozhnoyi metryky.
- **Praktychne zastosuvannya:** Zalyshayte shchonaymenshe 40% vidkrytoho vilnoho prostoru (whitespace) na vizualnykh slaydakh i diahramakh.
- **Koly NE zastosovuvaty:** Shchilni yurydychni dodatky (`Dense legal appendices`).

---

### `ELQ-R076` — Pryntsyp piramidy Minto: holovna vidpovid pershoyu (BLUF)
* **English Title:** Lead with the Governing Answer Before Supporting Branches
* **Slug:** `minto_pyramid_bluf_first` | **Severity:** `critical` | **Check ID:** `bluf_opening`
* **Tsilovi poverkhni:** `email`, `executive_brief`, `rfc_adr_memo`, `presentation` | **Intenty:** `persuade_decide`, `inform_explain` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Chytachi-kerivnyky skanuyut dokument zhory donyzu; formulyuyte holovnyy vysnovok (Bottom Line Up Front) pershym, a pidtrymuvalni hilky dokaziv hrupuyte pid nym.
- **Pershodzherela:** Minto *The Pyramid Principle* (CAT-06/CAT-07).
- **Antypatern:** Pysaty memorandumy-detektyvy, yaki khovayut rishennya azh v ostannomu abzatsi.
- **Praktychne zastosuvannya:** Rozmishchuyte 1–2 rechennya BLUF-rishennya u pershomu ekrani (first fold) lystiv, memorandumiv i prezentatsiy.
- **Koly NE zastosovuvaty:** Saspens-istoriyi dlya keynote-vystupiv, de zatrymka pratsyuye na nespodivane rozkryttya (`Suspenseful keynote stories where delay creates reveal`).

---

### `ELQ-R077` — Ramka SCQA (Situation -> Complication -> Question -> Answer)
* **English Title:** Frame Complex Proposals Using SCQA
* **Slug:** `scqa_opening_frame` | **Severity:** `high` | **Check ID:** `bluf_opening`
* **Tsilovi poverkhni:** `rfc_adr_memo`, `executive_brief`, `research`, `email` | **Intenty:** `persuade_decide`, `inform_explain` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Zafiksuyte spilnu realnist (`S`), vvedit zminu abo problemu, shcho porushyla rivnovahu (`C`), sformulyuyte tochne zapytannya (`Q`) i dayte vidpovid (`A`).
- **Pershodzherela:** Minto *The Pyramid Principle* (CAT-06/CAT-07).
- **Antypatern:** Strybaty odrazu v tekhnichni rishennya, ne poyasnyvshy, yake same uskladnennya (`Complication`) zminylo kontekst.
- **Praktychne zastosuvannya:** Vykorystovuyte 4 chitki rechennya SCQA u vstupi stratehichnykh memorandumiv ta RFC.
- **Koly NE zastosovuvaty:** Shvydki odnoryadkovi vidpovidi u Slack (`Quick 1-line Slack answers`).

---

### `ELQ-R078` — Skhema rezultativ: Evidence -> Mechanism -> Human Takeaway
* **English Title:** Frame Results as Evidence -> Mechanism -> Human Takeaway
* **Slug:** `evidence_mechanism_takeaway_framing` | **Severity:** `critical` | **Check ID:** `conclusion_framing_ok`
* **Tsilovi poverkhni:** `ai_chat_response`, `research`, `executive_brief`, `article` | **Intenty:** `inform_explain`, `synthesise_research`, `persuade_decide` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Sami po sobi chysla ne poyasnyuyut prychynno-naslidkovykh zv'yazkiv chy podalshykh krokiv; zavzhdy poyednuyte dokazovu metryku z mekhanizmom i praktychnym vysnovkom dlya lyudyny.
- **Pershodzherela:** Domain Eloquence Axis 7 Standard; Minto *The Pyramid Principle*.
- **Antypatern:** Skydaty syryy JSON benchmarkiv abo holi vidsotky bez poyasnennya, chomu tak stalosya i shcho tse zminyuye.
- **Praktychne zastosuvannya:** Zastosovuyte triadu `Evidence -> Mechanism -> Takeaway` v usikh pidsumkakh i zvitakh.
- **Koly NE zastosovuvaty:** Syri mashynni protokoly obminu danymy (`Raw machine wire formats`).

---

### `ELQ-R079` — Tablytsi dlya paralelnoho porivnyannya kompromisiv
* **English Title:** Use Markdown Tables for >= 3 Parallel Options or Trade-Offs
* **Slug:** `tables_for_parallel_tradeoffs` | **Severity:** `medium` | **Check ID:** `table_comparison_check`
* **Tsilovi poverkhni:** `rfc_adr_memo`, `research`, `ai_chat_response`, `docs_runbook` | **Intenty:** `persuade_decide`, `synthesise_research`, `inform_explain` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Bahatoatrybutni porivnyannya v sutsilniy prozi zmushuyut perechytuvaty tekst liniyno; vyrivnyani tablytsi pokazuyut kompromisy za odyn pohlyad.
- **Pershodzherela:** Domain Eloquence Formatting Laws; Tufte.
- **Antypatern:** Pysaty 3 odnomanitni abzatsy, porivnyuyuchy Option A, B i C za latentnistyu ta vartistyu.
- **Praktychne zastosuvannya:** Peretvoryuyte ≥ 3 paralelni bahatoatrybutni varianty na kompaktnu porivnyalnu tablytsyu Markdown.
- **Koly NE zastosovuvaty:** Tepli osobysti notatky abo usni promovy (`Warm personal notes or spoken speeches`).

---

### `ELQ-R080` — F-patern skanuvannya i zmistovni pidzaholovky dlya vebu
* **English Title:** Structure Web Prose for F-Pattern Scannability
* **Slug:** `f_pattern_web_scannability` | **Severity:** `high` | **Check ID:** `wall_of_text_paragraph`
* **Tsilovi poverkhni:** `website`, `article`, `github_readme`, `docs_runbook` | **Intenty:** `inform_explain`, `persuade_decide` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Veb-chytachi skanuyut zaholovky, pershi ryadky ta vydileni yakori za F-paternom, persh nizh vyrishyty, chy varto chytaty hlyboko.
- **Pershodzherela:** Nielsen Norman Group Web Usability; Domain Eloquence Website Rules.
- **Antypatern:** Publikuvaty na veb-storinkakh 800-slivni sutsilni polotna tekstu bez rozbyttya.
- **Praktychne zastosuvannya:** Vstavlyayte zmistovni pidzaholovky kozhni 150–250 sliv i obmezhuyte abzatsy do ≤ 95 sliv.
- **Koly NE zastosovuvaty:** Rozdily khudozhnoyi literatury (`Literary fiction chapters`).

---

### `ELQ-R081` — Odyn mesydzh na slayd (Pravylo 10/20/30)
* **English Title:** Keep One Core Claim Per Slide and Readable Type (>= 24pt)
* **Slug:** `one_idea_per_slide_ten_twenty_thirty` | **Severity:** `medium` | **Check ID:** `surface_word_budget`
* **Tsilovi poverkhni:** `presentation` | **Intenty:** `persuade_decide`, `inform_explain` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Yakshcho na slaydi opynylysya dva nepov'yazani hrafiky — rozbyyte yoho na dva slaydy; nikoly ne zmenshuyte kehl shryftu nyzhche porohu chytabelnosti (≥ 24pt).
- **Pershodzherela:** Kawasaki *10/20/30 Rule*; Reynolds *Presentation Zen* (CAT-07).
- **Antypatern:** Vtyskaty elektronnu tablytsyu na slayd shryftom 10pt.
- **Praktychne zastosuvannya:** Obmezhuyte pitch-deky pryblyzno 10 sfokusovanymy slaydamy z velykymy, lehkochytnymy vynoskamy.
- **Koly NE zastosovuvaty:** Drukovani arkhivni dovidkovi tablytsi (`Printed archival reference tables`).

---

### `ELQ-R082` — Diahramy dlya potokiv, staniv i zalezhnostey
* **English Title:** Use Directed Diagrams Instead of Prose for State Flows
* **Slug:** `mermaid_for_state_and_flow` | **Severity:** `low` | **Check ID:** `diagram_flow_check`
* **Tsilovi poverkhni:** `rfc_adr_memo`, `docs_runbook`, `github_readme`, `article` | **Intenty:** `inform_explain`, `instruct_guide` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Perekhody staniv, konveyery obrobky ta prychynni DAG pereviryayutsya vizualno znachno shvydshe, nizh u vkladenykh prozovykh opysakh.
- **Pershodzherela:** Alley (CAT-07); Domain Eloquence Architecture.
- **Antypatern:** Opysuvaty 7-vuzlovu mashynu staniv vyklyuchno sutsilnymy abzatsamy prozy.
- **Praktychne zastosuvannya:** Dodavayte chystu blok-skhemu (`flowchart`) abo diahramu poslidovnosti (`sequenceDiagram`) shchorazu, koly poyasnyuyete ≥ 4 vzayemopov'yazani stany.
- **Koly NE zastosovuvaty:** Korotki email-lysty abo usni keynote-vystupy (`Short emails or spoken keynotes`).

---

### `ELQ-R083` — Dozovane zhyrne vydilennya na pochatku punktiv
* **English Title:** Avoid Bold-Lead-In Bullet Monotony Across Prose
* **Slug:** `bold_lead_in_only_for_scannable_specs` | **Severity:** `high` | **Check ID:** `bold_lead_in_bullet_monotony`
* **Tsilovi poverkhni:** `article`, `book`, `social_media_post`, `email` | **Intenty:** `inform_explain`, `inspire_storytell` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Dovhi ryady odnotypnykh bulitiv `**Aspekt:** poyasnennya` vydayut syntetychne LLM-formatuvannya zamist tsilisnoyi lyudskoyi prozy.
- **Pershodzherela:** UnSlop / Signs of AI Writing (`AI-SKILLS`).
- **Antypatern:** Oformlyuvaty kozhen abzats yak bulit, shcho startuye z `**Key Point:**`.
- **Praktychne zastosuvannya:** Peretvoryuyte monotonni spysky z zhyrnym lidom na zv'yazni abzatsy abo okhaynu tablytsyu.
- **Koly NE zastosovuvaty:** Strukturovani hlosariyi API-parametriv (`Structured API parameter glossaries`).

---

### `ELQ-R084` — Zaborona dekoratyvnykh emodzi-bulitiv u diloviy prozi
* **English Title:** Ban Decorative Emoji Bullets in Technical and Executive Prose
* **Slug:** `no_visual_clutter_or_emoji_bullets` | **Severity:** `high` | **Check ID:** `decorative_emoji_bullets`
* **Tsilovi poverkhni:** `rfc_adr_memo`, `research`, `executive_brief`, `legal_forensic_brief`, `docs_runbook` | **Intenty:** `inform_explain`, `persuade_decide`, `instruct_guide` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Bulity na kshtalt `🚀✨💡🔥` znyzhuyut spryymanyy avtorytet u tekhnichnykh, akademichnykh, yurydychnykh ta upravlinskykh dokumentakh.
- **Pershodzherela:** `avoid-ai-writing` (`AI-SKILLS`); Domain Eloquence Standards.
- **Antypatern:** Prykrashaty zaholovky RFC abo punkty changelog raketamy y zirochkamy.
- **Praktychne zastosuvannya:** Vykorystovuyte prosti typohrafski markery ta yasnu strukturu prozy.
- **Koly NE zastosovuvaty:** Neformalni druzhni chaty (`Casual friend chats`).

---

## When NOT to Use

Pravyla vizualnoyi rytoryky ta formatuvannya `RB-07` mayut chitki mezhi zastosovnosti:
1. **Khudozhni, usni ta saspens-zhanry:** Rozdily khudozhnoyi literatury, tepli osobysti notatky y saspens-istoriyi dlya keynote ne potrebuyut BLUF-vidkryttya, tablyts porivnyannya chy F-patern pidzaholovkiv (`ELQ-R076`, `ELQ-R079`, `ELQ-R080`).
2. **Systemni y arkhivni spetsyfikatsiyi:** Syri mashynni formaty, drukovani arkhivni dovidkovi tablytsi, shchilni yurydychni dodatky ta strukturovani hlosariyi API-parametriv keruyutsya vymohamy povnoty skhemy, a ne prezentatsiynoho minimalizmu (`ELQ-R075`, `ELQ-R078`, `ELQ-R081`, `ELQ-R083`).
3. **Korotki chy neformalni kanaly:** Obkladynkovyy slayd prezentatsiyi, korotki Slack-vidpovidi ta druzhni chaty ne potrebuyut tverdzhen-zaholovkiv, SCQA-ramky chy povnoyi zaborony emodzi (`ELQ-R073`, `ELQ-R077`, `ELQ-R084`).

---

## References

1. Alley, M. (2013). *The Craft of Scientific Presentations*. Springer. (`CAT-07`)
2. Reynolds, G. (2011). *Presentation Zen: Simple Ideas on Presentation Design and Delivery*. New Riders. (`CAT-07`)
3. Tufte, E. R. (2001). *The Visual Display of Quantitative Information*. Graphics Press.
4. Minto, B. (2009). *The Pyramid Principle: Logic in Writing and Thinking*. Financial Times Prentice Hall. (`CAT-06/CAT-07`)
5. Kawasaki, G. (2004). *The Art of the Start* (10/20/30 Rule). Portfolio.
6. Nielsen Norman Group. *F-Shaped Pattern of Reading on the Web*. Web Usability Research.
7. Domain Eloquence Standards: Axis 7 Standard, Formatting Laws, Website Rules, Architecture (`AI-SKILLS` / `avoid-ai-writing`).
