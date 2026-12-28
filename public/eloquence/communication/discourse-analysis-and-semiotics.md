---
type: Reference
title: "Semiotics, Sign-Symbol-Myth & Discourse Analysis"
description: "Structured synthesis of Alexei Losev's Sign/Symbol/Myth triad, S. Grinev-Grinevich's terminological semiotics, Phillips & Jorgensen's three schools of discourse analysis, and Yu. Prokhorov's communicative discourse framework."
tags: [eloquence, communication, semiotics, discourse-analysis, losev, phillips-jorgensen, okf]
status: stable
generated: { by: "agent:elq-core-arch", at: "2026-12-15T10:30:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: domain
tqr_version: "2027.01.03"
---

# Semiotyka y dyskurs-analiz: vid znaka ta termina do freymiv vlady

**Stryzhen:** Kozhen tekst konstruyuye kartynu realnosti cherez vybir znakiv, terminolohichnoyi sitky y dyskursyvnykh presupozytsiy; svidomyy avtor i redaktor keruyut usima troma rivnyamy.

Tsey dovidnyk ob'yednuye chotyry vzayemodopovnyuvalni shkoly analizu znachen — filosofsku semiotyku (O. Losyev), prykladne terminoznavstvo (S. Hrynov-Hrynevych), sotsialnyy konstruktsionizm dyskurs-analizu (L. Fillips i M. Yorhensen) i linhvokulturolohichnu teoriyu dyskursu (Yu. Prokhorov).

---

## 1. Triada O. Losyeva: Znak — Symvol — Mif

U pratsyakh *«Problema symvola y realystycheskoe yskusstvo»* ta *«Znak. Symvol. Myf»* Oleksiy Losyev rozriznyaye try rezhymy smyslotvorennya, yaki ne mozhna zmishuvaty v mezhakh odnoho zhanru:

| Katehoriya | Strukturna vlastyvist | Vidnoshennya planu vyrazhennya y zmistu | Relevantni zhanry v `eloquence` |
| :--- | :--- | :--- | :--- |
| **Znak (Termin)** | Odnoznachna konventsiyna vkazivka na denotat | Instrumentalne, zhorstko fiksovane | `docs_runbook`, `rfc_adr_memo`, `legal_forensic_brief`, `ASD-STE100` |
| **Symvol** | Porodzhuvalna model: neskinchennyy ryad interpretatsiy u skinchennomu obrazi | Zmist i obraz vzayemno rozkryvayut odne odnoho | `speech`, `book`, `article`, *Agudeza*-metafory |
| **Mif** | Symvol, pryynyatyy audytoriyeyu yak bezposerednya, nezaperechna zhyttyeva realnist | Povne ototozhnennya obrazu y buttya | Politychna rytoryka, brendova mifolohiya, kulturna identychnist |

**Redaktorske pravylo:** V inzhenerniy spetsyfikatsiyi chy entsyklopedychniy statti *mifolohizatsiya* (pidmina vymiryuvanoho ponyattya emotsiynym mifom na kshtalt «revolyutsiynyy ShI-intelekt») ye defektom. Natomist u `speech` abo `social_media_post` zhyvyy *symvol* (konkretna detal-obraz) utrymuye uvahu krashche za sukhyy nabir terminiv.

---

## 2. Prykladna terminolohichna semiotyka (S. Hrynov-Hrynevych)

Semiotychnyy analiz terminosystem (S. V. Hrynov-Hrynevych, *«Vvedenye v termynovedenye»*, *«Osnovy semyotyky»*) zadaye vymohy do naukovykh i tekhnichnykh tekstiv:

1. **Systemnist i monosemiya v mezhakh domenu:** Odyn termin maye poznachaty odne ponyattya v odniy terminosystemi (vidpovidaye pravylu ASD-STE100 «odne slovo — odne znachennya»).
2. **Vmotyvovanist i prozorist vnutrishnoyi formy:** Termin ne maye superechyty vlasniy etymolohiyi chy rodo-vydoviy iyerarkhiyi (*Genus + Differentia*).
3. **Semantychna evolyutsiya znakiv (3 shary):**
   - *Syntaktyka* — pravyla poyednannya znakiv u vyslovlennya ta skhemy.
   - *Semantyka* — zv'yazok znaka z ponyattyam i denotatom.
   - *Prahmatyka* — vplyv znaka na adresata v konkretniy sytuatsiyi diyi.
4. **Terminolohichna deryvatsiya:** Pereviryayte, chy ne stvoryuye novyy lokalnyy zharhon dubletiv do ustalenykh standartiv (`DSTU`, `ISO`, `editorial_corpus`, `tqr.lexicon`).

---

## 3. Try pidkhody dyskurs-analizu (L. Fillips i M. Yorhensen)

U kanonichnomu pidruchnyku *Discourse Analysis as Theory and Method* (Sage, 2002) Luyiza Fillips i Marianne Yorhensen systematyzuyut try shkoly analizu movy yak sotsialnoyi praktyky:

| Shkola | Klyuchovi avtory | Tsentralni analitychni instrumenty | Praktychne zastosuvannya v audyti tekstiv |
| :--- | :--- | :--- | :--- |
| **1. Teoriya dyskursu** | E. Laklo, Sh. Muff | *Vuzlovi tochky* (nodal points), *plavayuchi oznachnyky*, *lantsyuhy ekvivalentnosti*, *hehemoniya* | Vyyavlennya «porozhnikh» modnykh sliv (plavayuchykh oznachnykiv), navkolo yakykh konkuruyut rizni traktuvannya. |
| **2. Krytychnyy dyskurs-analiz (CDA)** | N. Ferklaf | Tryvymirna model: **Tekst** (hramatyka, modalnist, nominalizatsiya) $\leftrightarrow$ **Dyskursyvna praktyka** (vyrobnytstvo/spozhyvannya, intertekstualnist) $\leftrightarrow$ **Sotsialna praktyka** | Vykryttya prykhovanoho znyattya vidpovidalnosti cherez pasyvnyy stan i nominalizatsiyi («bulo pryynyato rishennya shchodo optymizatsiyi vytrat»). |
| **3. Dyskursyvna psykholohiya** | Dzh. Potter, M. Veterell | *Interpretatyvni repertuary*, pozytsiyuvannya sub'yekta, rytorychne konstruyuvannya «faktiv» | Analiz samozakhysnoyi rytoryky v postmortemakh, peremovynakh i publichnykh vypravdannyakh. |

### Tekhnichnyy audyt CDA za Ferklafom (3 markery)

1. **Tranzytyvnist (khto ye aktorom?):** Zamina «Komitet vidkhylyv byudzhet» na «Vidbulosya vidkhylennya byudzhetu» styraye sub'yekta diyi. U `eloquence` aktor zavzhdy vidnovlyuyetsya.
2. **Modalnist (riven upevnenosti):** Rozriznyayte *epistemichnu* modalnist («dani vkazuyut na imovirnist») i *deontychnu* («systema zobov'yazana blokuvaty»). AI-teksty chasto bezpidstavno zavyshchuyut katehorychnist.
3. **Interdyskursyvnist:** Zmishuvannya reklamnoho y naukovoho dyskursiv v odnomu abzatsi ruynuye doviru retsenzenta (porushennya kanonu *Vir Bonus*).

---

## 4. Komunikatyvnyy dyskurs i linhvokulturni stereotypy (Yu. Prokhorov)

Yuriy Prokhorov (*«Deystvytelnost. Tekst. Dyskurs»*) rozvodyt try sutnosti, yaki redaktory chasto plutayut:

- **Diysnist** — pozamovna sukupnist podiy i sotsialnykh roley.
- **Tekst** — zafiksovana liniyna poslidovnist znakiv (artefakt).
- **Dyskurs** — tekst, zanurenyy u sytuatsiyu spilkuvannya, fonovi znannya, pretsedentni fenomeny y ochikuvannya komunikantiv.

Dlya tochnoho perekladu y mizhkulturnoyi redaktury (`UK` $\leftrightarrow$ `EN`) pereviryayte try typy **pretsedentnykh odynyts**:
1. *Pretsedentni imena y teksty* — chy zrozumiye adresat alyuziyu bez vynosky? (Alyuziya na *Kyyevo-Mohylyanskyy barokovyy dysput* pratsyuye dlya ukrayinskoho humanitariya, ale potrebuye 1-ryadkovoho poyasnennya dlya inzhenera v SShA).
2. *Komunikatyvni stereotypy* — formuly vvichlyvosti, pryamota vidmovy, dopustymyy riven ironiyi.
3. *Prahmatychni presupozytsiyi* — shcho tekst vvazhaye «samoochevydnym», ne dovodyachy tsoho.

---

## 5. Protokol semiotychno-dyskursyvnoho audytu

1. **Karta znakiv:** Vydilit 5–8 klyuchovykh terminiv tekstu; perevirte odnoznachnist i nayavnist vyznachen (Hrynov-Hrynevych).
2. **Perevirka rehistru Losyeva:** Chy ne prosochyvsya *mif* u zonu *znaka* (tekhnichna abo yurydychna sektsiya)?
3. **CDA-skanuvannya Ferklafa:** Znaydit usi bezosobovi pasyvy, nominalizatsiyi bez aktora y zavyshchenu modalnist.
4. **Filtr pretsedentnosti Prokhorova:** Poznachte kulturno-spetsyfichni vidsylannya y adaptuyte abo rozkryyte yikh pid tsilovu audytoriyu.

---

## Dzherela

- Phillips, Louise & Jørgensen, Marianne. *Discourse Analysis as Theory and Method* (SAGE Publications, 2002) — [SAGE Research Methods](https://methods.sagepub.com/book/mono/discourse-analysis-as-theory-and-method/toc).
- Fairclough, Norman. *Critical Discourse Analysis: The Critical Study of Language* (Routledge, 2nd ed., 2010) — [Routledge catalog](https://www.routledge.com/Critical-Discourse-Analysis-The-Critical-Study-of-Language/Fairclough/p/book/9781405858229).
- Chandler, Daniel. *Semiotics: The Basics* (Routledge, 4th ed., 2022) — [Routledge catalog](https://www.routledge.com/Semiotics-The-Basics/Chandler/p/book/9780367726546).
- Stanford Encyclopedia of Philosophy — [Peirce's Theory of Signs](https://plato.stanford.edu/entries/peirce-semiotics/).
