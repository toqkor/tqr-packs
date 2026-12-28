---
type: Rule
title: "RB-08: Mekhanika prozy, koheziya Old->New, ekonomika myslennya i kadentsiya (Prose Mechanics, Old->New Cohesion, Mental Economy & Cadence)"
description: "12 kanonichnykh pravyl mekhaniky prozy, koheziyi Old->New, ekonomiky rozumovoyi enerhiyi, rytmu rechen i klasychnoho stylyu (ELQ-R085..ELQ-R096)."
tags: [eloquence, rules, prose-mechanics, cohesion, cadence, classic-style, cat-08, cat-12]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-30T08:55:00Z" }
verified:
  - { by: "agent:antigravity", at: "2026-11-30T08:55:00Z" }
stale_after: "2027-05-30"
ccm_layer: rules
tqr_version: "2026.11.29"
---

# RB-08: Mekhanika prozy, koheziya Old->New, ekonomika myslennya i kadentsiya

**Spine:** Zmenshuy kohnityvne tertya chytacha: vykreslyuy zayvi slova, povertay diyovykh osib u pidmety y diyi u diyeslova, zshyvay rechennya za pryntsypom `Old -> New` i trymay zhyvu kadentsiyu zamist monotonnoho kantselyarytu.

- **Katehoriyi:** `CAT-12`, `CAT-08`
- **Pidporyadkovanyy skil:** `eloquence-story-keynote`
- **Diapazon pravyl:** `ELQ-R085` .. `ELQ-R096`

---

## Zvedena tablytsya pravyl (`ELQ-R085` – `ELQ-R096`)

| ID | Nazva | Aksioma | Antypatern | Perevirka |
| :--- | :--- | :--- | :--- | :--- |
| `ELQ-R085` | Ekonomika rozumovoyi enerhiyi chytacha (Herbert Spencer) | Kozhen zayvyy sklad chy zaplutane pidryadne rechennya krade mentalnu enerhiyu vid rozuminnya samoyi dumky. | Pokhovannya prostykh prychynnykh tverdzhen pid 40-slivnymy vkladenymy pidryadnymy rechennyamy. | `cognitive_load_index` |
| `ELQ-R086` | Vykreslyuy zayvi slova (Strunk & White) | Enerhiyne pysmo lakonichne; kozhne slovo maye pratsyuvaty. | Napovnyuvachi na kshtalt «toy fakt, shcho», «z metoyu», «na danyy moment chasu», «u zv'yazku z tym faktom, shcho». | `bureaucratic_jargon` |
| `ELQ-R087` | Personazhi — pidmety, diyi — diyeslova (Joseph Williams) | «Zombi-nominalizatsiyi» («zdiysnennya implementatsiyi mihratsiyi bulo provedeno») khovayut sub'yekta diyi y rozduvayut konstruktsiyi. | Peretvorennya diyesliv na viddiyeslivni imennyky («zdiysnennya perevirky», «vykorystannya», *utilization of*). | `bureaucratic_jargon` |
| `ELQ-R088` | Zv'yaznist rechen Old -> New (Topic -> Stress) | Chytach vidchuvaye lehkyy potik, koly pochatok kozhnoho rechennya spyrayetsya na kinets poperednoho. | Rizki nepov'yazani strybky temy na pochatku susidnikh rechen. | `old_new_cohesion_check` |
| `ELQ-R089` | Variatyvnist dovzhyny rechen i muzychna kadentsiya (Provost) | Odnomanitni rechennya po 15–18 sliv zakolysuyut i vydayut AI-slop; cherhuyte korotki udary iz serednimy ta periodychnymy pobudovamy. | 6 pospil rechen dovzhynoyu rivno 14–18 sliv. | `low_sentence_cadence_variance` |
| `ELQ-R090` | Shist pravyl Orvella: zhyvi metafory, korotki slova, aktyvnyy stan | Svizhi fizychni obrazy probudzhuyut uvahu; zaterti metafory y pasyvnyy stan prytuplyayut dumku. | Frazy na kshtalt «zapryahty hobelen innovatsiy» abo «pomylky buly dopushcheni servisom». | `passive_voice_overload` |
| `ELQ-R091` | Zhyvi perekhidni diyeslova y zaborona 'Jargon' (Quiller-Couch) | Abstraktni imennyky-prokladky («u vypadku», «stosovno», «u pryrodi chohos») zatumanyuyut prozu. | Napysannya «U vypadku taymautiv povertayetsya pomylka». | `bureaucratic_jargon` |
| `ELQ-R092` | Yasnist dumky yak peredumova stylyu (Schopenhauer) | Tumannist u prozi mayzhe zavzhdy svidchyt pro neyasnist samoyi dumky; pyshit zvychaynymy slovamy z nezvychaynoyu tochnistyu. | Pyshnomovne psevdofilosofske frazuvannya dlya maskuvannya neperevirenoyi tezy. | `cognitive_load_index` |
| `ELQ-R093` | Pyshy tak, yak hovorysh rozumnomu druhu (Paul Graham) | Chytayte chernetku vholos: bud-yaku frazu, yaku vy nikoly b ne skazaly rozumnomu druhu za kavoyu, varto sprostyty. | Peremykannya u zadubilyy «holos korporatyvnoho memo» shchoyno vidkryvayetsya redaktor. | `ai_slop_detected` |
| `ELQ-R094` | Klasychnyy styl Pinkera: spilnyy pohlyad u vikno bez samorefleksiyi | Stavtesya do chytacha yak do rivnoho partnera, shcho dyvytsya na toy samyy svit; prybyrayte zakhysni meta-komentari («varto zaznachyty»). | Pochatok abzatsiv iz «Slid pidkreslyty, shcho...» abo «Zayve kazaty...». | `rlhf_throat_clearing` |
| `ELQ-R095` | Zakon sylnoyi pozytsiyi kintsya ta pravohilkovykh rechen (Roy Peter Clark) | Stavte pidmet i prysudok rano, rozhaluzhuytes pravoruch oznachennyamy; berezhit kinets rechennya dlya naysylnishoho slova. | Nakopychennya 25 sliv obstavyn i zasterezhen pered holovnym diyeslovom. | `clausula_stress_check` |
| `ELQ-R096` | Mezha abzatsu <= 95 sliv dlya ekrannoho chytannya | Shchilni bloky na 180 sliv vidlyakuyut ekrannykh chytachiv i prykhovuyut lohichni perekhody. | Publikatsiya sutsilnykh 15-ryadkovykh abzatsiv u Markdown abo email. | `wall_of_text_paragraph` |

---

## Detalnyy opys pravyl

### `ELQ-R085` — Ekonomika rozumovoyi enerhiyi chytacha (Herbert Spencer)
* **English Title:** Minimize Reader Cognitive Friction per Unit of Meaning
* **Slug:** `spencer_economy_of_mental_energy` | **Severity:** `high` | **Check ID:** `cognitive_load_index`
* **Tsilovi poverkhni:** `article`, `research`, `rfc_adr_memo`, `email`, `docs_runbook` | **Intenty:** `inform_explain`, `instruct_guide` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Kozhen zayvyy sklad abo zaplutane pidryadne rechennya zabyraye rozumovu enerhiyu chytacha vid osyahnennya samoyi dumky.
- **Pershodzherela:** Spencer *The Philosophy of Style* (1852, CAT-12).
- **Antypatern:** Khovaty prosti prychynno-naslidkovi tverdzhennya vseredyni 40-slivnykh vkladenykh pidryadnykh rechen.
- **Praktychne zastosuvannya:** Vynoste konkretni imennyky ta diyeslova na pochatok rechennya; prybyrayte nesuttyevi obmezhuvachi.
- **Koly NE zastosovuvaty:** Navmysna lirychna kadentsiya v poeziyi (`Intentional lyrical cadence in poetry`).

---

### `ELQ-R086` — Vykreslyuy zayvi slova (Strunk & White)
* **English Title:** Omit Needless Words
* **Slug:** `strunk_omit_needless_words` | **Severity:** `critical` | **Check ID:** `bureaucratic_jargon`
* **Tsilovi poverkhni:** `email`, `slack_messengers`, `rfc_adr_memo`, `docs_runbook`, `article` | **Intenty:** `inform_explain`, `instruct_guide`, `persuade_decide` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Sylne pysmo — stysle; kozhne slovo v rechenni maye nesty navantazhennya.
- **Pershodzherela:** Strunk *The Elements of Style* (1918, CAT-12); Zinsser *On Writing Well* (CAT-12).
- **Antypatern:** Slovesna vata na kshtalt `the fact that`, `in order to`, `at this point in time`, `due to the fact that` («toy fakt, shcho», «z metoyu», «na danyy moment chasu»).
- **Praktychne zastosuvannya:** Zaminyuyte bahatoslivni kantselyarski zvoroty odnym pryamym pryymennykom abo diyeslovom.
- **Koly NE zastosovuvaty:** Doslivni yurydychni tsytaty (`Verbatim legal quotes`).

---

### `ELQ-R087` — Personazhi — pidmety, diyi — diyeslova (Joseph Williams)
* **English Title:** Make Real Actors Grammatical Subjects and Actions Finite Verbs
* **Slug:** `williams_characters_subjects_actions_verbs` | **Severity:** `critical` | **Check ID:** `bureaucratic_jargon`
* **Tsilovi poverkhni:** `article`, `research`, `rfc_adr_memo`, `book`, `email` | **Intenty:** `inform_explain`, `persuade_decide` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Nominalizatsiyi-zombi (`the implementation of the migration was performed`) prykhovuyut vykonavtsya diyi ta shtuchno rozduvayut rechennya.
- **Pershodzherela:** Williams *Style: Lessons in Clarity and Grace* (2016, CAT-12).
- **Antypatern:** Peretvoryuvaty diyeslova na imennyky z sufiksamy `-tion/-ment` abo viddiyeslivni konstruktsiyi («zdiysnennya perevirky», `facilitation of`, `utilization of`).
- **Praktychne zastosuvannya:** Povertayte realnykh lyudey abo systemy v hramatychnyy pidmet, a nominalizatsiyi — nazad u zhyvi diyeslova.
- **Koly NE zastosovuvaty:** Navmysni yurydychni vyznachennya abstraktnykh ponyat (`Intentional legal definitions of abstract nouns`).

---

### `ELQ-R088` — Zv'yaznist rechen Old -> New (Topic -> Stress)
* **English Title:** Open Sentences with Familiar Context (Old) and End with New Payload (Stress)
* **Slug:** `williams_old_to_new_cohesion` | **Severity:** `medium` | **Check ID:** `old_new_cohesion_check`
* **Tsilovi poverkhni:** `article`, `book`, `research`, `rfc_adr_memo` | **Intenty:** `inform_explain`, `synthesise_research` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Chytach vidchuvaye pryrodnu plynnist tekstu, koly pochatok kozhnoho rechennya (`Topic` / `Old`) pidkhoplyuye zavershennya poperednoho (`Stress` / `New`).
- **Pershodzherela:** Williams *Style: Lessons in Clarity and Grace* (2016, CAT-12).
- **Antypatern:** Rizki nepov'yazani strybky temy na pochatku poslidovnykh rechen.
- **Praktychne zastosuvannya:** Pereviryayte pershi 4–6 sliv kozhnoho rechennya v abzatsi na tematychnu spadkoyemnist iz poperednim.
- **Koly NE zastosovuvaty:** Rozrizneni cheklisty z bulitiv (`Disconnected bullet checklists`).

---

### `ELQ-R089` — Variatyvnist dovzhyny rechen i muzychna kadentsiya (Provost)
* **English Title:** Vary Sentence Length Deliberately (Provost Sigma >= 2.8)
* **Slug:** `provost_sentence_burstiness_sigma` | **Severity:** `high` | **Check ID:** `low_sentence_cadence_variance`
* **Tsilovi poverkhni:** `article`, `book`, `speech`, `social_media_post`, `website` | **Intenty:** `inspire_storytell`, `inform_explain` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Odnomanitni 15–18-slivni rechennya prysyplyayut chytacha y vydayut shablonnyy AI-tekst; cherhuyte korotki udarni rechennya iz serednimy ta rozhornutymy periodamy (Sigma ≥ 2.8).
- **Pershodzherela:** Provost *100 Ways to Improve Your Writing* (CAT-12); Klinkenborg *Several Short Sentences About Writing* (CAT-12).
- **Antypatern:** Napysannya 6 rechen pospil dovzhynoyu vid 14 do 18 sliv kozhne.
- **Praktychne zastosuvannya:** Stavte korotkyy 4–6-slivnyy verdykt odrazu pislya 25-slivnoho poyasnennya.
- **Koly NE zastosovuvaty:** Suvori protsedurni instruktsiyi standartu `ASD-STE100` (`ASD-STE100 strict procedural instructions`).

---

### `ELQ-R090` — Shist pravyl Orvella: zhyvi metafory, korotki slova, aktyvnyy stan
* **English Title:** Never Use Dying Metaphors, Long Words Where Short Hold, or Needless Passive
* **Slug:** `orwell_concrete_and_fresh_metaphors` | **Severity:** `high` | **Check ID:** `passive_voice_overload`
* **Tsilovi poverkhni:** `article`, `book`, `email`, `speech`, `website` | **Intenty:** `inform_explain`, `persuade_decide`, `inspire_storytell` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Svizhi fizychni obrazy probudzhuyut uvahu; mertvi metafory, zayvi dovhi slova y nepotribnyy pasyvnyy stan prytuplyayut dumku.
- **Pershodzherela:** Orwell *Politics and the English Language* (1946, CAT-12); Fowler *The King's English* (1906, CAT-12).
- **Antypatern:** Pysaty «vykorystaty hobelen innovatsiy» (*harness the tapestry of innovation*) abo «servisom bulo dopushcheno pomylky».
- **Praktychne zastosuvannya:** Vzhyvayte aktyvnyy stan i konkretni fizychni diyeslova.
- **Koly NE zastosovuvaty:** Naukovyy pasyv, de vykonavets diyi spravdi neistotnyy (`Scientific passive where actor is genuinely irrelevant`).

---

### `ELQ-R091` — Zhyvi perekhidni diyeslova y zaborona 'Jargon' (Quiller-Couch)
* **English Title:** Prefer Concrete Transitive Verbs Over Abstract Case-Nouns
* **Slug:** `quiller_couch_murder_darlings_and_jargon` | **Severity:** `high` | **Check ID:** `bureaucratic_jargon`
* **Tsilovi poverkhni:** `docs_runbook`, `rfc_adr_memo`, `article`, `book` | **Intenty:** `inform_explain`, `instruct_guide` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Abstraktni imennyky-parazyty (`in the case of`, `with respect to`, `in the nature of`) zatumanyuyut prozu y kradut tochnist.
- **Pershodzherela:** Quiller-Couch *On the Art of Writing* (1916, CAT-12); Gowers *The Complete Plain Words* (CAT-12).
- **Antypatern:** Pysaty «U vypadku vynyknennya taymautiv povertayetsya pomylka».
- **Praktychne zastosuvannya:** Pyshit pryamo: «Koly zapyt perevyshchuye taymaut, shlyuz povertaye 504» (`When a request times out, the gateway returns 504`).
- **Koly NE zastosovuvaty:** Normatyvno-pravovi tsytaty (`Statutory citations`).

---

### `ELQ-R092` — Yasnist dumky yak peredumova stylyu (Schopenhauer)
* **English Title:** Think Clear Concepts First; Never Mask Fog with Bombast
* **Slug:** `schopenhauer_clarity_before_ink` | **Severity:** `medium` | **Check ID:** `cognitive_load_index`
* **Tsilovi poverkhni:** `article`, `research`, `book`, `rfc_adr_memo` | **Intenty:** `inform_explain`, `synthesise_research` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Neyasnist stylyu mayzhe zavzhdy oznachaye neyasnist samoyi dumky; vzhyvayte zvychayni slova, shchob vyrazyty nezvychaynu tochnist.
- **Pershodzherela:** Schopenhauer *On Style / The Art of Literature* (1851, CAT-12).
- **Antypatern:** Zastosovuvaty naduti psevdofilosofski zvoroty, shchob prykryty neperevirenu abo slabku tezu.
- **Praktychne zastosuvannya:** Pereviryayte kozhen skladnyy abzats, spershu perekazavshy yoho nayprostishymy slovamy.
- **Koly NE zastosovuvaty:** Doslivni arkhivni stenohramy (`Verbatim archival transcripts`).

---

### `ELQ-R093` — Pyshy tak, yak hovorysh rozumnomu druhu (Paul Graham)
* **English Title:** Write Conversational, Unpretentious Prose (Dinner-Table Test)
* **Slug:** `paul_graham_write_like_you_talk` | **Severity:** `high` | **Check ID:** `ai_slop_detected`
* **Tsilovi poverkhni:** `social_media_post`, `article`, `email`, `personal_note`, `website` | **Intenty:** `inform_explain`, `inspire_storytell` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Chytayte chernetky vholos: bud-yaku frazu, yaku vy nikoly ne skazaly b kmitlyvomu druhu za kavoyu, treba sprostyty.
- **Pershodzherela:** Graham *Essays on Writing* (2022, CAT-12); Living Speech Rules.
- **Antypatern:** Peremykatys na nadutyy «holos korporatyvnoho memorandumu» shchoyno vidkryvayetsya tekstovyy redaktor.
- **Praktychne zastosuvannya:** Prochytuyte vholos kozhen vazhlyvyy lyst, ese chy post pered vidpravlennyam.
- **Koly NE zastosovuvaty:** Ofitsiyni sudovi protsesualni dokumenty (`Formal courtroom pleadings`).

---

### `ELQ-R094` — Klasychnyy styl Pinkera: spilnyy pohlyad u vikno bez samorefleksiyi
* **English Title:** Use Classic Style: Point Out Concrete Reality Without Hedging Clutter
* **Slug:** `pinker_classic_style_window` | **Severity:** `high` | **Check ID:** `rlhf_throat_clearing`
* **Tsilovi poverkhni:** `article`, `book`, `research`, `website` | **Intenty:** `inform_explain`, `synthesise_research` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Stavtesya do chytacha yak do rivnopravnoho spivrozmovnyka, shcho dyvytsya u te same vikno na realnist; prybyrayte zakhysnyy meta-komentar (`it is important to note`).
- **Pershodzherela:** Pinker *The Sense of Style* (CAT-12).
- **Antypatern:** Vidkryvaty abzatsy frazamy «Slid osoblyvo naholosyty, shcho...» abo «Zayve kazaty, shcho...».
- **Praktychne zastosuvannya:** Vydalyayte vstupne meta-prokashlyuvannya y odrazu nazyvayte sposterezhuvanyy fakt.
- **Koly NE zastosovuvaty:** Obov'yazkovi rehulyatorni zasterezhennya pro ryzyky (`Required regulatory risk disclaimers`).

---

### `ELQ-R095` — Zakon sylnoyi pozytsiyi kintsya ta pravohilkovykh rechen (Roy Peter Clark)
* **English Title:** Put Emphatic Words at Clause Ends and Branch Right on Long Sentences
* **Slug:** `clark_branch_right_and_strong_ends` | **Severity:** `medium` | **Check ID:** `clausula_stress_check`
* **Tsilovi poverkhni:** `article`, `book`, `speech` | **Intenty:** `inform_explain`, `inspire_storytell` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Stavte pidmet i prysudok na pochatku, a dali rozhaluzhuytes pravoruch oznachennyamy (`branch right`); berezhit final rechennya dlya nayudarnishoho slova.
- **Pershodzherela:** Clark *Writing Tools* (CAT-12); Le Guin *Steering the Craft* (CAT-12).
- **Antypatern:** Navantazhuvaty 25 sliv zasterezhen ta obstavyn pered tym, yak distatysya do holovnoho diyeslova.
- **Praktychne zastosuvannya:** Perenoste dovhi pidryadni zvoroty (`Although/Because/When`) pislya holovnoyi chastyny, yakshcho tse pidsylyuye yasnist.
- **Koly NE zastosovuvaty:** Korotki spovishchennya (`Short alerts`).

---

### `ELQ-R096` — Mezha abzatsu <= 95 sliv dlya ekrannoho chytannya
* **English Title:** Cap Paragraphs at <= 95 Words for Effortless Scanning
* **Slug:** `paragraph_ceiling_95_words` | **Severity:** `high` | **Check ID:** `wall_of_text_paragraph`
* **Tsilovi poverkhni:** `email`, `website`, `article`, `github_readme`, `rfc_adr_memo`, `ai_chat_response` | **Intenty:** `inform_explain`, `persuade_decide`, `instruct_guide` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Shchilni 180-slivni bloky vidlyakuyut ekrannykh chytachiv i maskuyut lohichni perekhody.
- **Pershodzherela:** Domain Eloquence Formatting Laws; Zinsser *On Writing Well* (CAT-12).
- **Antypatern:** Publikuvaty sutsilni 15-ryadkovi abzatsy v Markdown abo elektronniy poshti.
- **Praktychne zastosuvannya:** Rozbyvayte dovhi abzatsy v mistsyakh pryrodnoyi zminy pidtemy.
- **Koly NE zastosovuvaty:** Sutsilni pryami tsytaty z pershodzherel (`Continuous blockquotes from primary sources`).

---

## When NOT to Use

Pravyla mekhaniky prozy `RB-08` ne slid zastosovuvaty mekhanichno vsuperech vymoham konkretnoho zhanru chy standartu:
1. **Yurydychni ta rehulyatorni teksty:** Doslivni yurydychni tsytaty, normatyvno-pravovi posylannya, sudovi podannya, rehulyatorni dyskleymery y arkhivni stenohramy ne mozhna perepysuvaty rozmovnoyu movoyu chy skorochuvaty (`ELQ-R086`, `ELQ-R087`, `ELQ-R091`, `ELQ-R092`, `ELQ-R093`, `ELQ-R094`).
2. **Poeziya, pershodzherela ta spetsyfichni standarty:** Navmysna lirychna kadentsiya poeziyi, sutsilni blok-tsytaty z pershodzherel i suvori protsedurni instruktsiyi `ASD-STE100` mayut vlasni pravyla rytmu y dovzhyny (`ELQ-R085`, `ELQ-R089`, `ELQ-R096`).
3. **Naukovyy pasyv, spysky y korotki alerty:** U naukovykh opysakh, de sub'yekt diyi neistotnyy, u rozriznenykh cheklistakh i korotkykh systemnykh alertakh ne varto shtuchno nav'yazuvaty aktyvnyy stan chy `Old -> New` zshyvannya (`ELQ-R088`, `ELQ-R090`, `ELQ-R095`).

---

## References

1. Spencer, H. (1852). *The Philosophy of Style*. (`CAT-12`)
2. Strunk, W., Jr., & White, E. B. (1918/1959). *The Elements of Style*. Macmillan. (`CAT-12`)
3. Zinsser, W. (2006). *On Writing Well*. Harper Perennial. (`CAT-12`)
4. Williams, J. M., & Bizup, J. (2016). *Style: Lessons in Clarity and Grace*. Pearson. (`CAT-12`)
5. Provost, G. (1985). *100 Ways to Improve Your Writing*. Mentor. (`CAT-12`)
6. Klinkenborg, V. (2012). *Several Short Sentences About Writing*. Knopf. (`CAT-12`)
7. Orwell, G. (1946). *Politics and the English Language*. Horizon. (`CAT-12`)
8. Fowler, H. W., & Fowler, F. G. (1906). *The King's English*. Clarendon Press. (`CAT-12`)
9. Quiller-Couch, A. (1916). *On the Art of Writing*. Cambridge University Press. (`CAT-12`)
10. Gowers, E. (1954). *The Complete Plain Words*. HMSO. (`CAT-12`)
11. Schopenhauer, A. (1851). *On Style* (*The Art of Literature*). (`CAT-12`)
12. Graham, P. (2022). *Essays on Writing*. (`CAT-12`)
13. Pinker, S. (2014). *The Sense of Style: The Thinking Person's Guide to Writing in the 21st Century*. Viking. (`CAT-12`)
14. Clark, R. P. (2006). *Writing Tools: 50 Essential Strategies for Every Writer*. Little, Brown. (`CAT-12`)
15. Le Guin, U. K. (1998/2015). *Steering the Craft*. Mariner Books. (`CAT-12`)
