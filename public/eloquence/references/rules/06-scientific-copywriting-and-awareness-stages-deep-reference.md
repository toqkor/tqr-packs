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

## Detalnyy opys pravyl

### `ELQ-R061` — Konkretna tsyfra b'ye porozhniy superlatyv (Hopkins)
* **English Title:** Replace Unproven Superlatives with Specific Verified Facts
* **Slug:** `specific_numbers_beat_superlatives_hopkins` | **Severity:** `critical` | **Check ID:** `superlative_without_proof`
* **Tsilovi poverkhni:** `website`, `github_readme`, `email`, `executive_brief`, `social_media_post` | **Intenty:** `persuade_decide`, `inform_explain` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Formulyuvannya «naykrashchyy u klasi» (*best in class*) ne perekonuye nikoho; tochni vymiryani fakty («znyzhuye latentnist z 420 ms do 19 ms») perekonuyut myttyevo.
- **Pershodzherela:** Hopkins *Scientific Advertising* (1923, CAT-10); Hopkins *My Life in Advertising* (1927, CAT-10).
- **Antypatern:** Vzhyvaty otsinochni epitety na kshtalt «blyskavychno shvydkyy», «revolyutsiynyy» abo «svitovoho rivnya» bez chyslovykh pidtverdzhen.
- **Praktychne zastosuvannya:** Pereviryayte kozhen prykmetnyk-otsinku na nayavnist konkretnoyi tsyfry, umov testuvannya abo mekhanizmu.
- **Koly NE zastosovuvaty:** Chysta poeziya abo osobysti tepli notatky (`Pure poetry or personal affection notes`).

---

### `ELQ-R062` — Kalibruvannya vstupu pid 5 stadiy usvidomlennya (Schwartz)
* **English Title:** Match Lead to Reader's Exact Awareness Stage (1-5)
* **Slug:** `calibrate_schwartz_5_awareness_stages` | **Severity:** `high` | **Check ID:** `hook_length_check`
* **Tsilovi poverkhni:** `website`, `email`, `social_media_post`, `github_readme` | **Intenty:** `persuade_decide`, `inspire_storytell` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Chytachi na stadiyi `Most-Aware` potrebuyut oferu/dokazu; `Product-Aware` — dyferentsiatsiyi; `Solution-Aware` — mekhanizmu; `Problem-Aware` — empatiyi do bolyu; `Unaware` — istoriyi.
- **Pershodzherela:** Schwartz *Breakthrough Advertising* (CAT-10).
- **Antypatern:** Proponuvaty CLI-praportsi vstanovlennya chytachevi zi stadiyi `Unaware`, yakyy shche navit ne usvidomlyuye problemy.
- **Praktychne zastosuvannya:** Vyznachte tochnu stadiyu usvidomlennya audytoriyi pered tym, yak pysaty zaholovok abo pershyy abzats.
- **Koly NE zastosovuvaty:** Vnutrishni SRE-ranbuky z reahuvannya na intsydenty (`Internal SRE incident runbooks`).

---

### `ELQ-R063` — Kozhna obitsyanka vymahaye prychyny 'Chomu' (Reason-Why)
* **English Title:** Back Every Benefit Claim with a Concrete 'Reason Why'
* **Slug:** `reason_why_mechanism_kennedy` | **Severity:** `high` | **Check ID:** `evidence_mechanism_takeaway`
* **Tsilovi poverkhni:** `website`, `github_readme`, `rfc_adr_memo`, `executive_brief` | **Intenty:** `persuade_decide`, `inform_explain` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Chytachi skeptychno znetsinyuyut obitsyani vyhody, doky vy ne pokazhete tochnyy mekhanizm (*Reason Why*), yakyy yikh stvoryuye.
- **Pershodzherela:** Kennedy *Reason-Why Advertising* (CAT-10); Hopkins *Scientific Advertising* (CAT-10).
- **Antypatern:** Navodyty spysok iz 5 bulitiv-perevah bez zhodnoho poyasnennya toho, yak same systema yikh zabezpechuye.
- **Praktychne zastosuvannya:** Pislya kozhnoyi tezy pro vyhodu dodavayte «oskilky [konkretnyy mekhanizm]» (`because [concrete mechanism]`).
- **Koly NE zastosovuvaty:** Korotki osobysti lysty podyaky (`Brief personal thank-you notes`).

---

### `ELQ-R064` — Chitka dyferentsiyna propozytsiya (USP, Reeves)
* **English Title:** State One Falsifiable Differentiator Readers Cannot Get Elsewhere
* **Slug:** `unique_selling_proposition_reeves` | **Severity:** `high` | **Check ID:** `throughline_lock`
* **Tsilovi poverkhni:** `website`, `github_readme`, `presentation`, `executive_brief` | **Intenty:** `persuade_decide` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Sylna unikalna torhova propozytsiya (USP) nazyvaye konkretnu vyhodu, dovodyt, shcho konkurenty ne dayut yiyi identychno, i lyshayetsya pam'yatnoyu.
- **Pershodzherela:** Reeves *Reality in Advertising* (CAT-10); Tipper *Advertising Principles* (1915, CAT-10).
- **Antypatern:** Zahalni misiyni slohany, yakymy mozhna opysaty bud-yakoho hravtsya na rynku.
- **Praktychne zastosuvannya:** Vynoste odyn falsyfikovanyy dyferentsiator u pidzaholovok README abo hero-sektsiyu lendinhu.
- **Koly NE zastosovuvaty:** Akademichni ohlyady literatury (`Academic literature reviews`).

---

### `ELQ-R065` — Zaholovok nese 80% uvahy (Ogilvy)
* **English Title:** Make Every Headline Deliver Concrete Reader Value
* **Slug:** `headline_carries_80_pct_readership_ogilvy` | **Severity:** `high` | **Check ID:** `topic_title_slide_without_assertion`
* **Tsilovi poverkhni:** `article`, `website`, `github_readme`, `email` | **Intenty:** `inform_explain`, `persuade_decide` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Zaholovok chytayut u p'yat raziv bilshe lyudey, nizh osnovnyy tekst; nikoly ne vytrachayte zaholovky na dotepni kalambury, yaki prykhovuyut sut.
- **Pershodzherela:** Ogilvy *Confessions of an Advertising Man* (CAT-10); *Ogilvy on Advertising* (CAT-10).
- **Antypatern:** Rozplyvchasti nazvy na kshtalt «Vstup», «Dumky» chy «Nova epokha».
- **Praktychne zastosuvannya:** Napyshit shchonaymenshe 5 konkretnykh zaholovkiv iz faktom chy vyhodoyu, persh nizh obraty nayyasnishyy.
- **Koly NE zastosovuvaty:** Bezimenni osobysti shchodennykovi frahmenty (`Untitled personal journal fragments`).

---

### `ELQ-R066` — Kovzka hirka: meta pershoho rechennya — zmusyty prochytaty druhe (Sugarman)
* **English Title:** Engineer Sentence 1 Solely to Pull the Reader into Sentence 2
* **Slug:** `slippery_slide_first_sentence_sugarman` | **Severity:** `high` | **Check ID:** `hook_length_check`
* **Tsilovi poverkhni:** `article`, `website`, `social_media_post`, `email` | **Intenty:** `inspire_storytell`, `persuade_decide` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Korotki, vyrazni pershi ryadky stvoryuyut «kovzku hirku» (*slippery slide*), zavdyaky yakiy chytach bez zusyl perekhodyt do skladnykh tekhnichnykh dokaziv.
- **Pershodzherela:** Sugarman *The Adweek Copywriting Handbook* (CAT-10); Halbert *The Boron Letters* (CAT-10).
- **Antypatern:** Pochynaty tekst iz 65-slivnoho abzatsu zahalnoho «rozihrivu».
- **Praktychne zastosuvannya:** Trymayte pershe rechennya korotshym za 14 sliv i maksymalno predmetnym iz pershoho slova.
- **Koly NE zastosovuvaty:** Preambuly yurydychnykh dohovoriv (`Legal contract preambles`).

---

### `ELQ-R067` — 6 pryntsypiv zhyvuchosti idey SUCCESs (Braty Khizy)
* **English Title:** Apply SUCCESs: Simple, Unexpected, Concrete, Credible, Emotional, Stories
* **Slug:** `succes_made_to_stick_heath` | **Severity:** `high` | **Check ID:** `concrete_scene_check`
* **Tsilovi poverkhni:** `speech`, `presentation`, `article`, `social_media_post` | **Intenty:** `inspire_storytell`, `inform_explain` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Ideyi zakarbovuyutsya v pam'yati, koly vony zvedeni do prostoho yadra (*Simple*), lamayut ochikuvannya (*Unexpected*), operuyut sensornymy detalyamy (*Concrete*), zasluhovuyut na doviru (*Credible*), vyklykayut emotsiyu (*Emotional*) i podani cherez istoriyu (*Stories*).
- **Pershodzherela:** Heath & Heath *Made to Stick* (CAT-08/CAT-10).
- **Antypatern:** Abstraktnyy korporatyvnyy zharhon («optymizuvaty kros-funktsionalne uzhodzhennya steykkholderiv»), yakyy vyvitryuyetsya za 10 sekund.
- **Praktychne zastosuvannya:** Pered publikatsiyeyu perevirte klyuchovyy mesedzh na nayavnist prynaymni 3 iz 6 oznak `SUCCESs`.
- **Koly NE zastosovuvaty:** Skhemy konfihuratsiyi mashyn (`Machine configuration schemas`).

---

### `ELQ-R068` — Etychni tryhery Chaldini: vzayemnist, defitsyt, sotsialnyy dokaz
* **English Title:** Use Verifiable Social Proof and Generous Value First
* **Slug:** `cialdini_ethical_social_proof_and_reciprocity` | **Severity:** `high` | **Check ID:** `weasel_vague_attribution`
* **Tsilovi poverkhni:** `website`, `github_readme`, `email` | **Intenty:** `persuade_decide` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Perevireni benchmarky koleh, prozori kompromisy ta realna koryst, nadana napered (*reciprocity*), formuyut stiyku doviru bez temnykh paterniv.
- **Pershodzherela:** Goldstein, Martin, & Cialdini *Yes! 50 Scientifically Proven Ways to Be Persuasive* (2008, CAT-04); Cialdini *Influence* (CAT-04).
- **Antypatern:** Vyhaduvaty falshyvi taymery zvorotnoho vidliku abo nepidtverdzheni banery «nam doviryayut tysyachi».
- **Praktychne zastosuvannya:** Spochatku dayte pratsezdatnyy quickstart abo bezkoshtovnyy insayt, persh nizh prosyty zirku na GitHub, dzvinok chy pokupku.
- **Koly NE zastosovuvaty:** Naukovi rukopysy dlya retsenzuvannya (`Scientific peer-review manuscripts`).

---

### `ELQ-R069` — Pereviryay tezu konkretnym rezultatom, a ne zdohadom (Caples)
* **English Title:** Anchor Claims in Tested Results and Clear Before/After Deltas
* **Slug:** `tested_proof_and_control_caples` | **Severity:** `high` | **Check ID:** `evidence_mechanism_takeaway`
* **Tsilovi poverkhni:** `github_readme`, `website`, `executive_brief`, `rfc_adr_memo` | **Intenty:** `persuade_decide`, `inform_explain` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Demonstruyte tochni vymiryani bazovi pokaznyky «Do i Pislya» zamist hipotetychnykh obitsyanok.
- **Pershodzherela:** Caples *Tested Advertising Methods* (CAT-10); Collier *The Robert Collier Letter Book* (CAT-10).
- **Antypatern:** Obitsyaty rozmyti pokrashchennya bez zafiksovanoho baseline.
- **Praktychne zastosuvannya:** Podavayte rezultaty benchmarkiv u vyhlyadi tablyts `Before -> After (Delta)`.
- **Koly NE zastosovuvaty:** Poshukovi filosofski ese (`Exploratory philosophy essays`).

---

### `ELQ-R070` — Vkhid u rozmovu, yaka vzhe tryvaye v holovi chytacha (Collier)
* **English Title:** Enter the Conversation Already Happening in the Reader's Mind
* **Slug:** `enter_conversation_already_in_mind` | **Severity:** `high` | **Check ID:** `jargon_budget_check`
* **Tsilovi poverkhni:** `email`, `website`, `social_media_post`, `article` | **Intenty:** `persuade_decide`, `inform_explain` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Zustrinte realnu potochnu problemu chytacha ranishe, nizh vvodyty terminolohiyu vashoho freymvorku.
- **Pershodzherela:** Collier *The Robert Collier Letter Book* (CAT-10); Bly *The Copywriter's Handbook* (CAT-10).
- **Antypatern:** Zmushuvaty chytacha vyvchyty 6 vnutrishnikh akronimiv, persh nizh stane zrozumilo, chomu tse vazhlyvo.
- **Praktychne zastosuvannya:** Nazvit znayomyy bil chytacha yoho vlasnymy slovamy u pershomu zh abzatsi.
- **Koly NE zastosovuvaty:** Vnutrishni spetsyfikatsiyi hlosariyiv (`Internal glossary specs`).

---

### `ELQ-R071` — Sotsialna valyuta i praktychna koryst STEPPS (Berger)
* **English Title:** Build Practical Utility and Concrete Triggers That Invite Sharing
* **Slug:** `stepps_contagious_practical_value` | **Severity:** `medium` | **Check ID:** `ai_slop_detected`
* **Tsilovi poverkhni:** `social_media_post`, `article`, `github_readme` | **Intenty:** `inspire_storytell`, `inform_explain` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Lyudy poshyryuyut kontent, yakyy robyt yikh obiznanishymy v ochakh inshykh (*Social Currency*), vyrishuye nahalnu zadachu (*Practical Value*) abo mistyt chitkyy mentalnyy tryher (*Triggers*).
- **Pershodzherela:** Berger *Contagious* (CAT-04/CAT-10).
- **Antypatern:** Publikuvaty zahalni pidsumky, yaki bud-khto mozhe zheneruvaty odnym promptom do LLM.
- **Praktychne zastosuvannya:** Dodavayte prynaymni odyn konkretnyy, prydatnyy do povtornoho vykorystannya cheklist, komandu abo kontrintuyityvnu znakhidku.
- **Koly NE zastosovuvaty:** Konfidentsiyni zvity pro intsydenty (`Confidential incident reports`).

---

### `ELQ-R072` — Rozdil 'Koly NE vykorystovuvaty' pidsylyuye doviru
* **English Title:** State Explicit Limitations and 'When NOT to Use' to Build Credibility
* **Slug:** `when_not_to_use_builds_trust` | **Severity:** `high` | **Check ID:** `when_not_to_use_present`
* **Tsilovi poverkhni:** `github_readme`, `docs_runbook`, `rfc_adr_memo`, `ai_chat_response` | **Intenty:** `inform_explain`, `persuade_decide` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Vidkryte vyznannya tochnykh mezh, za yakykh instrument abo arhument ne pratsyuye, znimaye sprotyv chytacha do reklamnoho perebilshennya (*hype resistance*).
- **Pershodzherela:** Bly *The Copywriter's Handbook* (CAT-10); Cialdini *Yes!* (CAT-04).
- **Antypatern:** Stverdzhuvaty, shcho rishennya ye universalnym dlya vsikh mozhlyvykh stsenariyiv.
- **Praktychne zastosuvannya:** Dodavayte chitkyy rozdil `When NOT to Use` u kozhen tekhnichnyy hayd, README ta RFC.
- **Koly NE zastosovuvaty:** Dvokhrechennyevi vidpovidi u Slack (`2-sentence Slack replies`).

---

## When NOT to Use

Pravyla naukovoho kopiraytynhu `RB-06` ne varto zastosovuvaty u takykh kontekstakh:
1. **Suto ekspresyvna abo doslidnytska proza:** Poeziya, osobysti notatky prykhylnosti ta poshukovi filosofski ese ne pidlyahayut vymoham chyslovykh benchmarkiv chy tablyts `Before -> After` (`ELQ-R061`, `ELQ-R069`).
2. **Vnutrishni operatsiyni ta mashynni formaty:** Skhemy konfihuratsiy, SRE-ranbuky intsydentiv, konfidentsiyni zvity ta korotki 2-rechennyevi vidpovidi u Slack ne potrebuyut kalibruvannya za stadiyamy usvidomlennya chy STEPPS-tryheriv (`ELQ-R062`, `ELQ-R067`, `ELQ-R071`, `ELQ-R072`).
3. **Akademichni ta yurydychni dokumenty:** Yurydychni preambuly, akademichni ohlyady literatury y rukopysy dlya naukovoho retsenzuvannya dotrymuyutsya vlasnykh kanoniv strymanosti, a ne pryyomiv komertsiynoho perekonannya (`ELQ-R064`, `ELQ-R066`, `ELQ-R068`).

---

## References

1. Hopkins, C. C. (1923). *Scientific Advertising*. Lord & Thomas. (`CAT-10`)
2. Hopkins, C. C. (1927). *My Life in Advertising*. Harper & Brothers. (`CAT-10`)
3. Schwartz, E. M. (1966). *Breakthrough Advertising*. Prentice-Hall. (`CAT-10`)
4. Kennedy, J. E. (1905/2012). *Reason-Why Advertising*. (`CAT-10`)
5. Reeves, R. (1961). *Reality in Advertising*. Alfred A. Knopf. (`CAT-10`)
6. Tipper, H., et al. (1915). *Advertising: Its Principles and Practice*. Ronald Press. (`CAT-10`)
7. Ogilvy, D. (1963). *Confessions of an Advertising Man*. Atheneum. (`CAT-10`)
8. Ogilvy, D. (1983). *Ogilvy on Advertising*. Crown. (`CAT-10`)
9. Sugarman, J. (2006). *The Adweek Copywriting Handbook*. Wiley. (`CAT-10`)
10. Halbert, G. (1984). *The Boron Letters*. (`CAT-10`)
11. Caples, J. (1932/1997). *Tested Advertising Methods*. Prentice-Hall. (`CAT-10`)
12. Collier, R. (1931). *The Robert Collier Letter Book*. Prentice-Hall. (`CAT-10`)
13. Bly, R. W. (2005). *The Copywriter's Handbook*. Holt Paperbacks. (`CAT-10`)
14. Heath, C., & Heath, D. (2007). *Made to Stick: Why Some Ideas Survive and Others Die*. Random House. (`CAT-08/CAT-10`)
15. Goldstein, N. J., Martin, S. J., & Cialdini, R. B. (2008). *Yes! 50 Scientifically Proven Ways to Be Persuasive*. Free Press. (`CAT-04`)
16. Cialdini, R. B. (2006). *Influence: The Psychology of Persuasion*. Harper enterprise. (`CAT-04`)
17. Berger, J. (2013). *Contagious: Why Things Catch On*. Simon & Schuster. (`CAT-04/CAT-10`)
