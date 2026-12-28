---
type: Reference
title: "Tropes, Figures & Hermeneutics: Paul de Man & Mikhail Bakhtin"
description: "Scholarly operational reference on rhetorical reading and hermeneutics: Paul de Man's Allegories of Reading (grammar vs rhetoric, performative/constative aporia) and Mikhail Bakhtin's dialogism, heteroglossia, polyphony, chronotope, and speech genres."
tags: [eloquence, theory, tropes, hermeneutics, paul-de-man, bakhtin, dialogism, heteroglossia, okf]
status: stable
generated: { by: "agent:elq-core-arch", at: "2026-12-15T10:30:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: domain
tqr_version: "2027.01.03"
---

# Tropy, fihury y hermenevtyka: Pol de Man i Mykhaylo Bakhtin

**Stryzhen:** Hramatyka namahayetsya zafiksuvaty odne bukvalne znachennya, todi yak rytoryka y dialohichnist vidkryvayut napruhu mizh holosamy y tropamy; zrilyy redaktor i analityk chytaye obydva shary odnochasno.

Tsey dovidnyk dopovnyuye formalnu taksonomiyu Hrupy μ ([`general-rhetoric-groupe-mu-metaboles.md`](general-rhetoric-groupe-mu-metaboles.md)) dvoma hermenevtychnymy linzamy vysokoho rivnya — rytorychnoyu krytykoyu Polya de Mana ta filosofiyeyu dialohizmu Mykhayla Bakhtina.

---

## 1. Pol de Man (*Allegories of Reading*, 1979): hramatyka proty rytoryky

U pratsi *Allegories of Reading: Figural Language in Rousseau, Nietzsche, Rilke, and Proust* Pol de Man rozkryvaye nezdolannu napruhu mizh hramatychnoyu strukturoyu rechennya ta yoho rytorychnoyu diyeyu.

### Try operatsiyni instrumenty rytorychnoho chytannya

1. **Hramatyzatsiya rytoryky vs rytoryzatsiya hramatyky:**
   - Pryklad de Mana: rytorychne zapytannya *«Yaka riznytsya?»* hramatychno zbihayetsya z bukvalnym informatsiynym zapytannyam. Zhodna syntaksychna skhema sama po sobi ne vyrishuye, chy prosyt movets poyasnennya, chy vyslovlyuye bayduzhist — tse vyznachaye lyshe kontekst (*Kairos*).
   - **Praktychnyy vysnovok dlya `eloquence`:** U tekhnichnykh spetsyfikatsiyakh (`rfc_adr_memo`, `docs_runbook`) i pravovykh dokumentakh (`legal_forensic_brief`) zaboroneno vzhyvaty rytorychni zapytannya, yaki hramatychno maskuyutsya pid bukvalni vymohy chy vidkryti pytannya.
2. **Konstatyv proty performatyvu (aporiya diyi):**
   - *Konstatyv* opysuye stan rechey («Tsey servis harantuye 99,9% dostupnosti»); *performatyv* stvoryuye zobov'yazannya samym aktom vyslovlennya («My beremo na sebe SLA 99,9% iz kompensatsiyeyu»).
   - De Man pokazuye, shcho teksty chasto vydayut performatyvnyy akt perekonannya za neytralnyy konstatyv («yak ochevydno vyplyvaye z danykh»). Audytor-forenzyk musyt vykryvaty taki pidminy.
3. **Alehoriya y tropolohichna slipota:**
   - Bud-yaka metafora ne lyshe pidsvichuye podibnist, a y **prykhovuye vidminnist** (metafora «tekhnichnoho borhu» robyt inzhenernyy refaktorynh zrozumilym finansystam, ale maskuye neliniynist vidmov, yaki ne povodyatsya yak bankivski vidsotky).
   - **Pravylo hihiyeny tropiv:** Poruch iz sylnoyu analohiyeyu v arkhitekturnomu chy naukovomu teksti korotko zaznachte **mezhu analohiyi** (de metafora perestaye pratsyuvaty).

---

## 2. Mykhaylo Bakhtin: dialohizm, riznomovnist, polifoniya y movlennyevi zhanry

Pratsi Mykhayla Bakhtina (*«Problemy poetyky Dostoyevskoho»*, *«Slovo v romani»*, *«Problema movlennyevykh zhanriv»*) poyasnyuyut, chomu zhyvyy tekst nikoly ne isnuye u vakuumi.

| Kontsept Bakhtina | Zmist ponyattya | Operatsiyne pravylo v `domain:eloquence` |
| :--- | :--- | :--- |
| **Dialohizm i adresovanist** | Kozhne vyslovlennya ye replikoyu v lantsyuhu poperednikh i maybutnikh vyslovlen; vono napered vrakhovuye mozhlyve zaperechennya chytacha (*Refutatio*). | Ne pyshit u porozhnechu: yavno nazvit poperednye ochikuvannya abo naysylnishyy kontrarhument audytoriyi do toho, yak chytach sformulyuye yoho sam. |
| **Riznomovnist (*Heteroglossia*)** | Mova ye peretynom desyatkiv sotsialnykh, profesiynykh, vikovykh i zhanrovykh mov, shcho nesut rizni tsinnisni otsinky. | Svidomo keruyte peremykannyam rehistriv (`personas/contributor` 6 rehistriv); unykayte vypadkovoho zshyvannya kantselyarytu z rozmovnym slenhom. |
| **Polifoniya vs Monolohizm** | U monolohichnomu teksti avtor prydushuye chuzhi holosy; u polifonichnomu — kozhna pozytsiya (oponent, retsenzent, inzhener, kliyent) predstavlena z yiyi naykrashchymy dokazamy. | Zaboroneno «solom'yane opudalo»: v ADR-alternatyvakh i parlamentskykh debatakh (`rostra`) kozhen variant otrymuye rivnotsinnyy zakhyst (*Steelman*). |
| **Khronotop (*Chronotope*)** | Nerozryvnyy zv'yazok chasu y prostoru v naratyvi, shcho zadaye realistychnist stseny. | U storitelinhu y keysakh (`EX-01..12`) zakriplyuyte konkretnu datu/moment i fizychne chy operatsiyne mistse podiyi. |
| **Movlennyevi zhanry** | Vidnosno stiyki typy vyslovlen, sformovani sferoyu diyalnosti (pervynni — pobutovi; vtorynni — naukovi, yurydychni, publitsystychni). | 17 tsilovykh poverkhon + `book` u `targets/` ye formalizovanym katalohom vtorynnykh movlennyevykh zhanriv TQR. |

---

## 3. Hermenevtychne kolo y protokol podviynoho chytannya

Tradytsiyna hermenevtyka (F. Shlyayermakher, H.-G. Gadamer) opysuye rozuminnya yak **hermenevtychne kolo**: my rozumiyemo chastynu (rechennya, termin) cherez tsile (zhanr, namir, epokhu) i utochnyuyemo rozuminnya tsiloho cherez kozhnu detal.

### Protokol podviynoho chytannya pered publikatsiyeyu chy retsenzuvannyam

1. **Prokhid 1 — Konstatyvno-hramatychnyy (bukvalnyy):** Yaki fakty, zobov'yazannya, chysla y prychynno-naslidkovi tverdzhennya lyshayutsya, yakshcho prybraty vsi metafory ta intonatsiyni pidsylyuvachi?
2. **Prokhid 2 — Rytorychno-dialohichnyy (de Man × Bakhtin):**
   - Chy ne khovaye «neytralnyy» opys prykhovanoho performatyvnoho tysku?
   - Chy ne stvoryuye vykorystana metafora khybnykh lohichnykh vysnovkiv?
   - Yakyy nevyslovlenyy holos (skeptyk, korystuvach, rehulyator) zalyshyvsya za kadrom?
3. **Uzhodzhennya horyzontiv (*Horizontverschmelzung* za Gadamerom):** Dodayte 1–2 rechennya-mistky tam, de terminolohichnyy horyzont avtora rozkhodytsya z dosvidom tsilovoyi audytoriyi.

---

## Dzherela

- De Man, Paul. *Allegories of Reading: Figural Language in Rousseau, Nietzsche, Rilke, and Proust* (Yale University Press, 1979) — [Yale University Press catalog](https://yalebooks.yale.edu/book/9780300028454/allegories-of-reading/).
- Britannica overview — [Paul de Man | Britannica](https://www.britannica.com/biography/Paul-de-Man).
- Bakhtin, Mikhail. *The Dialogic Imagination: Four Essays* (University of Texas Press, 1981) — [University of Texas Press catalog](https://utpress.utexas.edu/9780292715349/).
- Britannica overview — [Mikhail Bakhtin | Britannica](https://www.britannica.com/biography/Mikhail-Bakhtin).
- Stanford Encyclopedia of Philosophy — [Hermeneutics](https://plato.stanford.edu/entries/hermeneutics/).
