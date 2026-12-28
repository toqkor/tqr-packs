---
type: Reference
title: "Logical Fallacies & Proof Audit Guide (UK & EN)"
description: "Diagnostic and rewrite reference for 20 formal and informal logical fallacies in Ukrainian and English, plus a pre-send logical proof audit checklist."
tags: [eloquence, logic, fallacies, critical-thinking, proof-audit, uk, en]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T20:52:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T20:52:00Z" }
stale_after: "2027-05-29"
ccm_layer: domain
tqr_version: "2026.11.29"
---

# Logical Fallacies & Proof Audit Guide (UK & EN)

**Purpose:** Diahnostuvaty y usuvaty typovi formalni ta neformalni lohichni pomylky v ukrayinskykh i anhliyskykh tekstakh do publikatsiyi abo vidpravlennya. Kozhen zapys mistyt lohichnyy defekt, khybnyy pryklad i vypravlenu formulu.

---

## 1. Fallacies of Thesis & Relevance (Pomylky shchodo tezy y relevantnosti)

### 1. *Ignoratio elenchi* (Pidmina tezy / Straw-target shift)
- **Defect:** Zamist dovedennya vykhidnoyi tezy $T$ dovodytsya insha, prostisha abo skhozha teza $T'$.
- **Bad (UK):** «Nam ne varto mihruvaty BD — podyvitsya, skilky bahiv u frontendi».
- **Fix (UK):** «Mihratsiya BD potrebuye 3 tyzhniv zamorozhuvannya skhemy; otsinimo ryzyk prostoyu porivnyano z potochnym SLA».
- **Bad (EN):** "We shouldn't refactor the billing service—look how messy the frontend CSS is."
- **Fix (EN):** "Refactoring the billing service freezes schema changes for three weeks; let's weigh that downtime risk against our SLA."

### 2. Straw Man (Solom'yane opudalo / Spotvorennya pozytsiyi oponenta)
- **Defect:** Pozytsiyu oponenta sproshchuyut abo perebilshuyut do absurdu, a potim lehko sprostovuyut.
- **Bad (UK):** «Vony prosyat kod-rev'yu, tobto khochut paralizuvaty relizy byurokratiyeyu».
- **Fix (UK):** «Vony proponuyut obov'yazkove kod-rev'yu dlya zmin u yadri; perevirmo, yak tse vplyne na lead time».
- **Bad (EN):** "They want mandatory code review, which means they want to halt all shipping with bureaucracy."
- **Fix (EN):** "They propose mandatory review on core modules; let's measure its impact on our deployment lead time."

### 3. Red Herring (Vidvolikayuchyy manevr)
- **Defect:** U dyskusiyu vvodyat emotsiynu chy storonnyu temu, shchob vidvesty uvahu vid osnovnoho pytannya.
- **Bad (UK):** «Navishcho obhovoryuvaty vartist khmary, yakshcho konkurenty vzahali porushuyut GDPR?»
- **Fix (UK):** «Komplayens konkurentiv — okrema tema; zaraz zafiksuymo byudzhet nashoho klastera na Q3».
- **Bad (EN):** "Why audit our cloud bill when our competitors aren't even GDPR-compliant?"
- **Fix (EN):** "Competitor compliance is a separate issue; right now let's cap our Q3 cluster spend."

### 4. *Ad hominem* (Perekhid na osobystosti)
- **Defect:** Otsinyuyut avtora arhumentu zamist istynnosti y dokazovosti samoho arhumentu.
- **Bad (UK):** «Tsey zvit pro bezpeku ne vartyy uvahy, bo yoho napysav dzhunior».
- **Fix (UK):** «Perevirmo try vrazlyvosti zi zvitu na testovomu stendi nezalezhno vid avtorstva».
- **Bad (EN):** "Ignore this security audit—it was written by a junior engineer."
- **Fix (EN):** "Let's reproduce the three reported vulnerabilities in staging regardless of who filed them."

### 5. *Tu quoque* («Ty sam takyy» / Apelyatsiya do lytsemirstva)
- **Defect:** Vidkydayut krytyku tym, shcho krytyk sam ranishe robyv podibnu pomylku.
- **Bad (UK):** «Vy krytykuyete nashi zatrymky, khocha torik sami zirvaly dva dedlayny».
- **Fix (UK):** «Torishni zatrymky my rozibraly v postmortemi; zaraz usunmo potochnyy bloker u CI».
- **Bad (EN):** "You criticize our release delays, yet your team missed two deadlines last year."
- **Fix (EN):** "We addressed last year's delays in a postmortem; right now let's unblock the current CI bottleneck."

---

## 2. Fallacies of Ground & Circularity (Pomylky shchodo pidstavy y kola)

### 6. *Petitio principii* (Peredbachennya pidstavy / Begging the Question)
- **Defect:** Tezu obgruntovuyut arhumentom, istynnist yakoho sama zalezhyt vid tsiyeyi tezy abo shche ne dovedena.
- **Bad (UK):** «Tsey freymvork nayshvydshyy, bo vin pobudovanyy na nayproduktyvnishomu rushiyi».
- **Fix (UK):** «U testi na 10k RPS freymvork pokazav p99 = 14 ms proty 38 ms u bazovoyi realizatsiyi».
- **Bad (EN):** "This framework is the fastest because it runs on the highest-performance engine."
- **Fix (EN):** "At 10k RPS, this framework recorded p99 = 14 ms versus 38 ms for the baseline."

### 7. Circular Definition (*Idem per idem* / Tavtolohichne vyznachennya)
- **Defect:** Ponyattya vyznachayetsya cherez sebe abo cherez synonim bez rozkryttya rodu y vydovoyi vidminnosti.
- **Bad (UK):** «Lohichna ekspozytsiya — tse takyy vyklad, yakyy pobudovano za pravylamy lohiky».
- **Fix (UK):** «Lohichna ekspozytsiya — tse poslidovnyy vyklad dumky (*genus*), u yakomu kozhna teza zberihaye totozhnist terminiv i spyrayetsya na dostatnyu pidstavu (*differentia*)».
- **Bad (EN):** "Coherent exposition is writing that is structured coherently."
- **Fix (EN):** "Coherent exposition is prose (*genus*) in which every claim preserves term identity and rests on sufficient, verifiable grounds (*differentia*)."

### 8. Appeal to Vague Authority (*Ad verecundiam* bez dzherela)
- **Defect:** Posylannya na bezimennykh «ekspertiv», «doslidzhennya» abo avtorytet poza yoho kompetentsiyeyu.
- **Bad (UK):** «Naukovtsi davno dovely, shcho mikroservisy zavzhdy krashchi za monolit».
- **Fix (UK):** «Za danymy zvitu DORA (2023), nezalezhne rozhortannya daye perevahu komandam ponad 25 inzheneriv za umovy avtomatyzovanykh testiv».
- **Bad (EN):** "Experts agree that microservices are always superior to monoliths."
- **Fix (EN):** "Per the 2023 DORA report, independent deployments pay off mainly for teams above 25 engineers with automated test suites."

### 9. Motte-and-Bailey (Pidmina smilyvoyi tezy bezpechnoyu banalnistyu)
- **Defect:** Avtor vysuvaye radykalnu tezu (*bailey*), a pid chas krytyky vidstupaye do tryvialnoyi (*motte*), niby same yiyi y mav na uvazi.
- **Bad (UK):** «AI povnistyu zaminyt inzheneriv za rik!» $\to$ (pislya krytyky): «Ya lyshe mav na uvazi, shcho AI pryskoryt avtodopovnennya kodu».
- **Fix (UK):** Odrazu zafiksuyte tochnu, falsyfikovanu tezu: «AI-asystenty skorochuyut chas napysannya shablonnoho kodu na 20–30%, ale ne zaminyuyut arkhitekturnoyi vidpovidalnosti».
- **Bad (EN):** "AI will replace all engineers in a year!" $\to$ "I only meant AI speeds up boilerplate."
- **Fix (EN):** State the falsifiable claim upfront: "AI assistants cut boilerplate time by 20–30% while leaving architectural ownership with engineers."

---

## 3. Fallacies of Ambiguity & Formal Structure (Dvoznachnist i formalni khyby)

### 10. Equivocation (Pidmina znachennya termina / Amfiboliya)
- **Defect:** Porushennya zakonu totozhnosti: odyn i toy samyy termin u zasnovkakh i vysnovku vzhyto v riznykh znachennyakh.
- **Bad (UK):** «Zakon vymahaye vykonannya; zakon Oma — tse zakon; otzhe, zakon Oma mozhe skasuvaty parlament».
- **Fix (UK):** Rozmezhuyte yurydychnyy zakon (normatyvnyy akt) i fizychnyy zakon (empirychna zakonomirnist).
- **Bad (EN):** "All laws require enforcement; Moore's Law is a law; therefore, Moore's Law needs a regulator."
- **Fix (EN):** Distinguish statutory laws (enforced rules) from empirical laws (observed regularities).

### 11. *Non sequitur* (Vysnovok ne vyplyvaye iz zasnovkiv)
- **Defect:** Mizh zasnovkamy ta vysnovkom vidsutniy lohichnyy abo prychynnyy zv'yazok.
- **Bad (UK):** «U nas vysoke pokryttya yunit-testamy, tomu systema ne vpade pid pikovym navantazhennyam».
- **Fix (UK):** «Yunit-testy pereviryayut izolovanu lohiku; dlya stiykosti pid pikom potribni navantazhuvalni testy y backpressure».
- **Bad (EN):** "We have 95% unit-test coverage, so the service won't crash under peak load."
- **Fix (EN):** "Unit tests verify isolated logic; peak resilience requires load testing and backpressure."

### 12. Affirming the Consequent (Stverdzhennya naslidku: $(P \to Q) \land Q \vdash P$)
- **Defect:** Formalna pomylka implikatsiyi: yakshcho $P$ sprychynyaye $Q$, to nayavnist $Q$ shche ne dovodyt $P$ (mozhlyva insha prychyna $R$).
- **Bad (UK):** «Yakshcho baza perevantazhena, API vidpovidaye 504. API povernuv 504, otzhe baza perevantazhena».
- **Fix (UK):** «504 mozhe svidchyty pro perevantazhennya BD abo pro taymaut DNS/balansuvalnyka; perevirmo metryky obokh shariv».
- **Bad (EN):** "If the database is overloaded, the API returns 504. We got a 504, so the database is overloaded."
- **Fix (EN):** "A 504 can come from DB saturation or an upstream DNS timeout; check metrics on both layers."

### 13. Denying the Antecedent (Zaperechennya pidstavy: $(P \to Q) \land \neg P \vdash \neg Q$)
- **Defect:** Formalna pomylka: vidsutnist dostatnoyi umovy $P$ ne harantuye vidsutnosti naslidku $Q$.
- **Bad (UK):** «Yakshcho my ne minyayemo konfih, intsydentiv ne bude. Konfih ne zminyuvaly, otzhe intsydent nemozhlyvyy».
- **Fix (UK):** «Konfih ne zminyuvavsya, ale intsydent mih vynyknuty cherez zovnishniy trafik abo dehradatsiyu dyska».
- **Bad (EN):** "If we don't touch the config, we won't have an outage. We didn't touch it, so an outage is impossible."
- **Fix (EN):** "The config stayed unchanged, yet traffic spikes or disk degradation can still trigger an outage."

### 14. Composition (Pomylka kompozytsiyi: chastyna $\to$ tsile)
- **Defect:** Vlastyvist okremykh elementiv bezpidstavno perenosytsya na vsyu systemu v tsilomu.
- **Bad (UK):** «Kozhen servis vidpovidaye za 5 ms, tozh uves lantsyuzhok zapytu vkladetsya v 5 ms».
- **Fix (UK):** «Poslidovnyy vyklyk 12 servisiv po 5 ms plyus merezhevi vytraty dast ponad 60 ms zatrymky».
- **Bad (EN):** "Each microservice responds in 5 ms, so the entire request path will finish in 5 ms."
- **Fix (EN):** "Twelve sequential 5 ms calls plus network overhead will exceed 60 ms end-to-end."

### 15. Division (Pomylka dyviziyi: tsile $\to$ chastyna)
- **Defect:** Vlastyvist tsiloho bezpidstavno prypysuyetsya kozhnomu yoho elementu okremo.
- **Bad (UK):** «Komanda zakryvaye 100 tiketiv za sprynt, otzhe kozhen iz 10 inzheneriv zakryvaye po 10».
- **Fix (UK):** «Komanda zakryvaye 100 tiketiv za sprynt (mediana — 8, interkvartylnyy rozmakh — 4–14 zalezhno vid skladnosti zadach)».
- **Bad (EN):** "The team closes 100 tickets per sprint, so each of the 10 engineers closes 10."
- **Fix (EN):** "The team closes 100 tickets per sprint, with individual throughput varying by task complexity."

---

## 4. Fallacies of Causality, Induction & Framing (Prychynnist, induktsiya ta freyminh)

### 16. *Post hoc ergo propter hoc* (Pislya tsoho — znachyt unaslidok tsoho)
- **Defect:** Khronolohichnu poslidovnist podiy vydayut za prychynno-naslidkovyy zv'yazok bez perevirky metodamy Millya.
- **Bad (UK):** «My onovyly UI u vivtorok, a v seredu vpaly prodazhi — otzhe vynen novyy dyzayn».
- **Fix (UK):** «Prodazhi vpaly nastupnoho dnya pislya relizu UI; perevirmo konversiyu na kontrolniy hrupi ta status platizhnoho shlyuzu».
- **Bad (EN):** "We shipped the new UI on Tuesday and sales dropped on Wednesday, so the UI broke conversion."
- **Fix (EN):** "Sales dipped the day after the UI launch; isolate the effect using A/B cohorts and payment-gateway error logs."

### 17. False Dilemma (Khybna dylema / Shtuchna binaryzatsiya)
- **Defect:** Z bezlichi realnykh alternatyv zalyshayut lyshe dvi kraynoshchi, stvoryuyuchy ilyuziyu vymushenoho vyboru.
- **Bad (UK):** «Abo my perepysuyemo vse na Rust zavtra, abo produkt pomre vid tekhborhu».
- **Fix (UK):** «Mayemo try varianty: vynesty haryachyy shlyakh u Rust-modul, profilyuvaty potochnyy Python-servis abo vidklasty refaktorynh do Q4».
- **Bad (EN):** "Either we rewrite everything in Rust tomorrow, or the product dies under tech debt."
- **Fix (EN):** "We have three paths: extract the hot path to Rust, profile the current Python service, or defer the rewrite to Q4."

### 18. Hasty Generalization (*Secundum quid* / Pospishne uzahalnennya)
- **Defect:** Zahalnyy vysnovok roblyat na osnovi zamaloyi abo nereprezentatyvnoyi vybirky.
- **Bad (UK):** «Dvoye kliyentiv poskarzhylysya na knopku — znachyt, 100% korystuvachiv yiyi ne rozumiyut».
- **Fix (UK):** «Dvoye kliyentiv povidomyly pro problemu z knopkoyu; perevirmo telemetriyu klikiv za ostanni 14 dniv».
- **Bad (EN):** "Two customers complained about the button, so nobody understands our UX."
- **Fix (EN):** "Two customers flagged the button; let's check click-through telemetry across the last 14 days."

### 19. Survivorship Bias (Pomylka vyzhyloho)
- **Defect:** Vysnovky buduyut lyshe na vydymykh uspishnykh keysakh, ihnoruyuchy nevydymi provaly z tymy samymy oznakamy.
- **Bad (UK):** «Usi try «yedynorohy» vidmovylysya vid testiv na starti — znachyt, testy halmuyut uspikh».
- **Fix (UK):** «Porivnyaymo chastku startapiv, shcho vyzhyly bez testiv, iz tymy, khto zbankrutuvav cherez rehresiyi v prodaksheni».
- **Bad (EN):** "Three unicorns skipped automated tests early on, so skipping tests accelerates growth."
- **Fix (EN):** "Compare survival rates of startups without tests against those that failed due to production regressions."

### 20. Slippery Slope (Slyzkyy skhyl)
- **Defect:** Stverdzhuyut, shcho odyn pomirnyy krok nemynuche pryzvede do lantsyuha katastrofichnykh naslidkiv bez dovedennya kozhnoho perekhodu.
- **Bad (UK):** «Yakshcho dozvolyty odyn vynyatok u linteri, za misyats usya kodova baza peretvorytsya na nepidtrymuvanyy khaos».
- **Fix (UK):** «Vynyatok u linteri dopustymyy lyshe z komentarem-obgruntuvannyam i terminom diyi, shchob zapobihty bezkontrolnomu nakopychennyu».
- **Bad (EN):** "If we allow one linter exception today, the entire codebase will collapse into unmaintainable chaos next month."
- **Fix (EN):** "Allow a linter exception only with an inline rationale and expiration issue so exceptions stay bounded."

---

## Pre-Send Quality Checklist

Pered vidpravlennyam abo publikatsiyeyu bud-yakoho tekstu perevirte arhumentatsiyu za 6 punktamy:

- [ ] **Teza sformulovana yavno:** Chytach za 10 sekund rozumiye, shcho same dovodytsya, bez *ignoratio elenchi* ta *motte-and-bailey*.
- [ ] **Terminy ne zminyuyut znachennya:** Zhodnoho *equivocation*; klyuchovi ponyattya oznacheni cherez *genus + differentia*.
- [ ] **Pidstavy nezalezhni ta veryfikovani:** Nemaye *petitio principii* chy bezimennykh «ekspertiv»; kozhne prychynne tverdzhennya perevireno za metodamy Millya (ne *post hoc*).
- [ ] **Formalna validnist zberezhena:** Nemaye *non sequitur*, *affirming the consequent*, *composition* chy *division*.
- [ ] **Vybirka y alternatyvy chesni:** Nemaye pospishnoho uzahalnennya, *survivorship bias* abo shtuchnoyi *false dilemma*.
- [ ] **Kontrarhumenty rozibrani chesno:** Oponent predstavlenyy u naysylnishiy interpretatsiyi (bez *straw man*, *ad hominem* chy *tu quoque*).

## References

- [`README.md`](README.md) — L1 router for `domain:eloquence/logic`.
- [`laws_of_logic_and_exposition.md`](laws_of_logic_and_exposition.md) — Normative laws of logic, MECE division, and 13-target proof architectures.
- [`_index.md`](_index.md) — Annotated catalog of the 20 archived logic textbooks.
