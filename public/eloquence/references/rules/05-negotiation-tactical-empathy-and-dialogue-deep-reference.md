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

## Detalnyy opys pravyl

### `ELQ-R049` — Taktychna empatiya pered arhumentatsiyeyu (Voss)
* **English Title:** Demonstrate Tactical Empathy Before Attempting Persuasion
* **Slug:** `tactical_empathy_before_persuasion` | **Severity:** `high` | **Check ID:** `calibrated_empathy_check`
* **Tsilovi poverkhni:** `email`, `slack_messengers`, `personal_note` | **Intenty:** `negotiate_align` | **Movy:** `en`, `uk`, `ru`

- **Aksioma:** Rozuminnya y tochne verbalizuvannya perspektyvy spivrozmovnyka (Understanding and articulating the counterpart's perspective) znyzhuye reaktsiyu zahrozy (threat response) ta vidkryvaye prostir dlya ratsionalnykh kompromisiv.
- **Pershodzherela:** Voss *Never Split the Difference* (2016, CAT-03); Kohlrieser *Hostage at the Table* (CAT-03).
- **Antypatern:** Tysnuty vlasnoyu lohikoyu shche sylnishe, koly insha storona pochuvayetsya nepochutoyu.
- **Praktychne zastosuvannya:** U pershomu abzatsi tochno pidsumuyte obmezhennya y priorytety inshoyi storony, persh nizh proponuvaty vlasni umovy chy tekhnichne rishennya.
- **Koly NE zastosovuvaty:** Avtomatyzovani CI/CD-spovishchennya (`Automated CI/CD notifications`).

---

### `ELQ-R050` — Viddzerkalennya (Mirroring) 1–3 klyuchovykh sliv + pauza
* **English Title:** Mirror 1-3 Critical Words Followed by Silence
* **Slug:** `mirroring_last_words` | **Severity:** `medium` | **Check ID:** `concise_turn_check`
* **Tsilovi poverkhni:** `slack_messengers`, `personal_note`, `ai_chat_response` | **Intenty:** `negotiate_align` | **Movy:** `en`, `uk`, `ru`

- **Aksioma:** Povtorennya ostannikh 1–3 klyuchovykh sliv spivrozmovnyka z pytalnoyu intonatsiyeyu sponukaye yoho rozhornuty dumku bez konfrontatsiyi.
- **Pershodzherela:** Voss *Never Split the Difference* (CAT-03).
- **Antypatern:** Perebyvaty kontrarhumentamy shche do toho, yak na poverkhnyu vyyshlo spravzhnye obmezhennya.
- **Praktychne zastosuvannya:** Vykorystovuyte stysle viddzerkalennya (mirroring) u zhyvomu discovery ta pysmovykh utochnyuvalnykh hilkakh.
- **Koly NE zastosovuvaty:** Ofitsiyni sudovi ta yurydychni podannya (`Formal legal filings`).

---

### `ELQ-R051` — Neytralne markuvannya emotsiy ('Skhozhe, shcho...')
* **English Title:** Label Emotions Neutrally ('It Seems Like / It Sounds As If')
* **Slug:** `emotional_labeling_neutral` | **Severity:** `high` | **Check ID:** `calibrated_empathy_check`
* **Tsilovi poverkhni:** `email`, `slack_messengers`, `personal_note` | **Intenty:** `negotiate_align`, `defend_rebut` | **Movy:** `en`, `uk`, `ru`

- **Aksioma:** Nazyvannya nevyslovlenoho strakhu chy frustratsiyi u neytralniy bezosoboviy ramtsi («Skhozhe, shcho...» / *It seems like...*) neytralizuye vorozhist.
- **Pershodzherela:** Voss *Never Split the Difference* (CAT-03); Goulston *Just Listen* (CAT-05).
- **Antypatern:** Kazaty «Vy zanadto emotsiyno reahuyete / zakhyshchayetes» abo paternalistske «Ya rozumiyu, shcho vy vidchuvayete».
- **Praktychne zastosuvannya:** Pochynayte skladni povidomlennya pro uzhodzhennya frazamy na kshtalt: «Skhozhe, holovnym blokerom zaraz ye ryzyk zryvu dedlaynu».
- **Koly NE zastosovuvaty:** Akademichni rozdily Methods u formati IMRaD (`Academic IMRaD methods sections`).

---

### `ELQ-R052` — Audyt zvynuvachen na starti (Accusation Audit)
* **English Title:** Surface Negative Assumptions Upfront via Accusation Audit
* **Slug:** `accusation_audit_upfront` | **Severity:** `high` | **Check ID:** `steelman_concession_check`
* **Tsilovi poverkhni:** `email`, `rfc_adr_memo`, `executive_brief` | **Intenty:** `negotiate_align`, `persuade_decide` | **Movy:** `en`, `uk`, `ru`

- **Aksioma:** Perelichit kozhne zhorstke chy nehatyvne prypushchennya, yake spivrozmovnyk mozhe maty shchodo vashoyi propozytsiyi, persh nizh vin ozvuchyt yoho sam.
- **Pershodzherela:** Voss *Never Split the Difference* (CAT-03).
- **Antypatern:** Spodivatysya, shcho insha storona ne pomityt ryzykiv byudzhetu, bezpeky chy hrafika.
- **Praktychne zastosuvannya:** Vidkryvayte chutlyvi propozytsiyi neytralnym prohovorennyam nayhirshoho stsenariyu abo ochikuvanoyi krytyky.
- **Koly NE zastosovuvaty:** Prosti faktolohichni dovidky (`Simple factual lookups`).

---

### `ELQ-R053` — Kalibrovani zapytannya 'Yak/Shcho' zamist zakhysnoho 'Chomu'
* **English Title:** Replace Defensive 'Why' with Calibrated 'How' and 'What' Questions
* **Slug:** `calibrated_how_what_never_why` | **Severity:** `high` | **Check ID:** `why_accusatory_question`
* **Tsilovi poverkhni:** `email`, `slack_messengers`, `personal_note`, `ai_chat_response` | **Intenty:** `negotiate_align`, `review_critique` | **Movy:** `en`, `uk`, `ru`

- **Aksioma:** Zapytannya «Chomu» (*Why*) zapuskaye vidchuttya provyny y samozakhyst; kalibrovani zapytannya «Yak» i «Shcho» (*How/What*) zaluchayut spivrozmovnyka do spilnoho rozv'yazannya vashoho obmezhennya.
- **Pershodzherela:** Voss *Never Split the Difference* (CAT-03); Bungay Stanier *The Coaching Habit* (CAT-05).
- **Antypatern:** Pysaty u Slack chy email: «Chomu vy ne zadeployily patch vchasno?».
- **Praktychne zastosuvannya:** Perepysuyte zvynuvachuvalni «Chomu» na «Shcho zavadylo vykonaty X?» abo «Yak nam bezpechno vypustyty Y?».
- **Koly NE zastosovuvaty:** Inzhenerni shablony postmortemiv dlya poshuku pershoprychyn `5-Whys` (`Root-cause '5-Whys' engineering postmortem templates`).

---

### `ELQ-R054` — Prahny 'Same tak' i bezpechnoho 'Ni' zamist falshyvoho 'Tak'
* **English Title:** Aim for 'That's Right' and Safe 'No' Over Counterfeit 'Yes'
* **Slug:** `seek_thats_right_and_invite_no` | **Severity:** `medium` | **Check ID:** `calibrated_empathy_check`
* **Tsilovi poverkhni:** `email`, `slack_messengers` | **Intenty:** `negotiate_align` | **Movy:** `en`, `uk`, `ru`

- **Aksioma:** Rezyume, yake vyklykaye shchyre «Same tak» (*That's right*), stvoryuye realne uzhodzhennya; natomist zaproshennya do bezpechnoho «Ni» («Zaraz nezruchnyy chas?») zberihaye avtonomiyu spivrozmovnyka.
- **Pershodzherela:** Voss *Never Split the Difference* (CAT-03); Camp *Start with No* (CAT-03).
- **Antypatern:** Zatyskaty steykkholderiv manipulyatyvnym «Vy zh pohodzhuyetes, shcho tse chudovo?».
- **Praktychne zastosuvannya:** Vykorystovuyte «Vy vzhe vidmovylysya vid tsoho maylstounu?» zamist «Vam tse dosi tsikavo?».
- **Koly NE zastosovuvaty:** Binarni zapyty pidtverdzhennya u CLI (`Binary CLI confirmation prompts`).

---

### `ELQ-R055` — Aktyvne slukhannya y parafraz Rodzhersa pered vidpoviddyu
* **English Title:** Paraphrase the Interlocutor's Core Meaning Before Replying
* **Slug:** `rogerian_active_listening_paraphrase` | **Severity:** `high` | **Check ID:** `steelman_concession_check`
* **Tsilovi poverkhni:** `slack_messengers`, `email`, `ai_chat_response`, `personal_note` | **Intenty:** `negotiate_align`, `review_critique` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Perekaz klyuchovoyi dumky movtsya do yoho povnoho skhvalennya usuvaye 80% vzayemnoho nerozuminnya (cross-talk) ta fiktyvnykh superechok.
- **Pershodzherela:** Rogers & Farson *Active Listening* (1957, CAT-05); Patterson *Crucial Conversations* (CAT-05).
- **Antypatern:** Vidpovidaty na vlasni domysly pro te, shcho lyudyna nibyto mala na uvazi.
- **Praktychne zastosuvannya:** Pochynayte vidpovidi na skladni rev'yu z odnoho rechennya parafrazu namiru avtora.
- **Koly NE zastosovuvaty:** Odnostoronni shyrokomovni oholoshennya (`One-way broadcast announcements`).

---

### `ELQ-R056` — Pidvishuvannya prypushchen u dialozi (David Bohm)
* **English Title:** Suspend Defensive Certainties for Joint Inspection
* **Slug:** `bohm_suspension_of_assumptions` | **Severity:** `medium` | **Check ID:** `hedging_precision_check`
* **Tsilovi poverkhni:** `rfc_adr_memo`, `slack_messengers`, `personal_note` | **Intenty:** `negotiate_align`, `synthesise_research` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** U dialozi trymayte vlasni prypushchennya «pidvishenymy» pered hrupoyu dlya spilnoho doslidzhennya, zamist toho shchob zakhyshchaty svoyu pozytsiyu yak terytoriyu.
- **Pershodzherela:** Bohm *On Dialogue* (1991, CAT-05); Isaacs *Dialogue and the Art of Thinking Together* (CAT-05).
- **Antypatern:** Peretvoryuvaty arkhitekturni design review na borotbu eho z nulovoyu sumoyu.
- **Praktychne zastosuvannya:** Yavno poznachayte poperedni prypushchennya yak falsyfikovani hipotezy (`falsifiable hypotheses`).
- **Koly NE zastosovuvaty:** Avariyni intsydentni komandy, de potribna yedyna dyrektyva vid odnoho vlasnyka (`Emergency incident commands needing single-owner directives`).

---

### `ELQ-R057` — Prysutnist 'Ya — Ty' zamist instrumentalnoho 'Ya — Vono'
* **English Title:** Treat the Reader as a Subject (I-Thou), Never a Target (I-It)
* **Slug:** `buber_i_thou_presence` | **Severity:** `high` | **Check ID:** `ai_slop_detected`
* **Tsilovi poverkhni:** `personal_note`, `email`, `social_media_post`, `speech` | **Intenty:** `negotiate_align`, `inspire_storytell` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Povaha do intelektu ta sub'yektnosti chytacha («Ya — Ty», *I-Thou*) porodzhuye teplishu prozu z vyshchoyu doviroyu, nizh instrumentalna manipulyatsiya («Ya — Vono», *I-It*).
- **Pershodzherela:** Buber *I and Thou* (CAT-05); Carnegie *How to Win Friends and Influence People* (1936, CAT-05).
- **Antypatern:** Zastosovuvaty temni paterny shtuchnoyi terminovosti abo zverkhni shablonni zvernennya.
- **Praktychne zastosuvannya:** Pyshit bezposeredno do odniyeyi realnoyi lyudyny, zvazhayuchy na yiyi spravzhniy kontekst i hidnist.
- **Koly NE zastosovuvaty:** Mashynni lohy (`Machine logs`).

---

### `ELQ-R058` — Chotyry maksymy kooperatsiyi Hraysa
* **English Title:** Obey Grice's Maxims: Quantity, Quality, Relation, Manner
* **Slug:** `grice_cooperative_maxims` | **Severity:** `critical` | **Check ID:** `rlhf_throat_clearing`
* **Tsilovi poverkhni:** `ai_chat_response`, `slack_messengers`, `email`, `docs_runbook` | **Intenty:** `inform_explain`, `instruct_guide` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Davay ni bilshe, ni menshe informatsiyi, nizh potribno (*Quantity*), hovory perevirenu pravdu (*Quality*), trymaysya suti (*Relation*) i unykay tumannosti (*Manner*).
- **Pershodzherela:** Grice *Logic and Conversation* (CAT-05); Pinker *The Sense of Style* (CAT-12).
- **Antypatern:** Rozduvaty prosti vidpovidi nerelevantnymy dyskleymeramy, vstupnym «rozkachuvannyam» i perekazom pidruchnyka.
- **Praktychne zastosuvannya:** Skorochuyte vidpovidi AI-chatu ta povidomlennya u Slack suvoro do toho, shcho bezposeredno vidpovidaye na zapytannya korystuvacha.
- **Koly NE zastosovuvaty:** Navmysna detektyvna abo zahadkova khudozhnya proza (`Deliberate mystery fiction`).

---

### `ELQ-R059` — Opora na ob'yektyvni kryteriyi ta BATNA (Harvard)
* **English Title:** Anchor Deadlocks on Objective Criteria Instead of Willpower
* **Slug:** `objective_criteria_batna_fisher_ury` | **Severity:** `high` | **Check ID:** `evidence_mechanism_takeaway`
* **Tsilovi poverkhni:** `email`, `rfc_adr_memo`, `executive_brief` | **Intenty:** `negotiate_align`, `persuade_decide` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Vidokremlyuyte lyudey vid problemy, fokusuytes na hlybynnykh interesakh i rozv'yazuyte superechky cherez zovnishni ob'yektyvni benchmarky ta BATNA.
- **Pershodzherela:** Fisher & Ury *Getting to Yes* (CAT-03); Stone *Difficult Conversations* (CAT-05).
- **Antypatern:** Peretvoryuvaty perehovory pro obsyah robit (scope) abo kompensatsiyu na zmahannya vpertosti.
- **Praktychne zastosuvannya:** Posylaytesya na rynkovi benchmarky, SLO abo opublikovani standarty yak na neytralnyy arbitrazh.
- **Koly NE zastosovuvaty:** Suto osobysti emotsiyni vybachennya (`Purely personal emotional apologies`).

---

### `ELQ-R060` — Etyket NoHello i zavershenoho zapytu v odnomu povidomlenni
* **English Title:** Put Context and Ask in One Self-Contained Message
* **Slug:** `no_hello_single_message_respect` | **Severity:** `high` | **Check ID:** `single_message_ask_check`
* **Tsilovi poverkhni:** `slack_messengers`, `email` | **Intenty:** `inform_explain`, `instruct_guide`, `negotiate_align` | **Movy:** `en`, `uk`, `multilingual`

- **Aksioma:** Nadsylannya holoho «Pryvit» chy «Ye khvylyna?» krade asynkhronnu uvahu spivrozmovnyka; pakuyte vitannya, kontekst i tochnyy zapyt okhayno v odne samodostatnye povidomlennya.
- **Pershodzherela:** Carnegie (CAT-05); Remote Async Craft.
- **Antypatern:** Rozbyvaty odne zvernennya na 4 poslidovni pinhy u Slack («Pryvit», «Ty tut?», «Mayu shvydke pytannya...»).
- **Praktychne zastosuvannya:** Poyednuyte korotkyy kontekst, konkretne zapytannya ta zaproponovanyy variant za zamovchuvannyam (proposed default) v odnomu povidomlenni.
- **Koly NE zastosovuvaty:** Zhyvi holosovi dzvinky (`Live voice calls`).

---

## When NOT to Use

Ne zastosovuyte pravyla `RB-05` mekhanistychno tam, de format komunikatsiyi vymahaye inshoyi pryrody vzayemodiyi:
1. **Mashynni ta systemni interfeysy:** Avtomatyzovani CI/CD-spovishchennya, binarni CLI-pidtverdzhennya ta mashynni lohy ne potrebuyut taktychnoyi empatiyi chy markuvannya emotsiy (`ELQ-R049`, `ELQ-R054`, `ELQ-R057`).
2. **Avariyni intsydenty ta suvori yurydychni formy:** Pid chas krytychnykh intsydentiv (de potribni chitki dyrektyvy odnoho vlasnyka) ne varto pidvishuvaty prypushchennya (`ELQ-R056`), a v ofitsiynykh sudovykh podannyakh chy inzhenernykh postmortemakh `5-Whys` kalibruvannya «Chomu»/viddzerkalennya diyut za vlasnymy rehlamentamy (`ELQ-R050`, `ELQ-R053`).
3. **Odnostoronni ta nedialohovi formaty:** Shyrokomovni oholoshennya, akademichni rozdily `Methods`, khudozhnya intryha abo zhyvi holosovi rozmovy vykhodyat za mezhi asynkhronnykh pravyl dialohu (`ELQ-R055`, `ELQ-R058`, `ELQ-R060`).

---

## References

1. Voss, C., & Raz, T. (2016). *Never Split the Difference: Negotiating As If Your Life Depended On It*. Harper enterprise. (`CAT-03`)
2. Kohlrieser, G. (2006). *Hostage at the Table: How Leaders Can Overcome Conflict, Influence Others, and Raise Performance*. Jossey-Bass. (`CAT-03`)
3. Fisher, R., Ury, W., & Patton, B. (2011). *Getting to Yes: Negotiating Agreement Without Giving In*. Penguin. (`CAT-03`)
4. Camp, J. (2002). *Start with No: The Negotiating Tools that the Pros Don't Want You to Know*. Crown enterprise. (`CAT-03`)
5. Rogers, C. R., & Farson, R. E. (1957). *Active Listening*. Industrial Relations Center, University of Chicago. (`CAT-05`)
6. Bohm, D. (1996/1991). *On Dialogue*. Routledge. (`CAT-05`)
7. Isaacs, W. (1999). *Dialogue and the Art of Thinking Together*. Currency. (`CAT-05`)
8. Buber, M. (1923/1970). *I and Thou*. Touchstone. (`CAT-05`)
9. Grice, H. P. (1975). *Logic and Conversation*. Syntax and Semantics, Vol. 3. (`CAT-05`)
10. Patterson, K., Grenny, J., McMillan, R., & Switzler, A. (2011). *Crucial Conversations*. McGraw-Hill. (`CAT-05`)
11. Stone, D., Patton, B., & Heen, S. (2010). *Difficult Conversations*. Penguin. (`CAT-05`)
12. Goulston, M. (2010). *Just Listen*. AMACOM. (`CAT-05`)
13. Bungay Stanier, M. (2016). *The Coaching Habit*. Box of Crayons Press. (`CAT-05`)
14. Carnegie, D. (1936). *How to Win Friends and Influence People*. Simon & Schuster. (`CAT-05`)
15. Pinker, S. (2014). *The Sense of Style*. Viking. (`CAT-12`)
