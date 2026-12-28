---
type: Reference
title: "Niklas Luhmann: Systems Theory of Communication & Media Codes"
description: "Operational synthesis of Niklas Luhmann's autopoietic communication theory: three-part selection (information, utterance, understanding), symbolically generalized communication media, functional differentiation, and social evolution."
tags: [eloquence, communication, luhmann, systems-theory, media-codes, autopoiesis, okf]
status: stable
generated: { by: "agent:elq-core-arch", at: "2026-12-15T10:30:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: domain
tqr_version: "2027.01.03"
---

# Systemna teoriya komunikatsiyi Niklasa Lumana y mediakody

**Stryzhen:** Komunikatsiya vidbuvayetsya lyshe todi, koly adresat (Ego) rozriznyaye *informatsiyu* y *povidomlennya* (Alter) i pryymaye chy vidkhylyaye propozytsiyu sensu yak osnovu dlya nastupnoyi komunikatsiyi.

U klasychniy «metafori peredachi» tekst uyavlyayut yak pakunok, yakyy vidpravnyk peresylaye otrymuvachevi. Niklas Luman (*Soziale Systeme*, 1984; *Die Gesellschaft der Gesellschaft*, 1997) vidkydaye tsyu metaforu: svidomosti operatsiyno zamkneni. Sotsialni systemy skladayutsya ne z lyudey i ne z dumok, a z **komunikatsiy**, yaki avtopoetychno porodzhuyut novi komunikatsiyi.

---

## 1. Trykomponentnyy syntez selektsiy

Kozhen komunikatyvnyy akt skladayetsya z trokh nezalezhnykh selektsiy. Zbiy na bud-yakiy iz nykh lamaye akt komunikatsiyi, ale diahnostuyetsya po-riznomu:

| Selektsiya | Sub'yekt vyboru | Zapytannya analityka | Typovyy defekt v AI-tekstakh |
| :--- | :---: | :--- | :--- |
| **1. Informatsiya (*Information*)** | Alter (vidbir iz repertuaru faktiv) | Shcho same vidriznyayetsya vid reshty mozhlyvykh staniv? | «Voda» bez novyzny y riznytsi: uzahalnennya na kshtalt «suchasni tekhnolohiyi aktyvno rozvyvayutsya». |
| **2. Povidomlennya (*Mitteilung / Utterance*)** | Alter (vybir formy, motyvu y kanalu) | Chomu i yak same tse skazano zaraz? | Nevidpovidnyy rehistr (kantselyaryt u druzhnomu lysti abo reklamna patetyka v naukoviy dovidtsi). |
| **3. Rozuminnya (*Verstehen / Understanding*)** | Ego (rozriznennya mizh *shcho* skazano y *navishcho* skazano) | Chy pobachyv chytach riznytsyu mizh faktom i namirom avtora? | Prykhovanyy pitch pid vyhlyadom analityky: Ego fiksuye manipulyatsiyu y blokuye podalshu komunikatsiyu. |

```mermaid
flowchart LR
    I["1. Information (Selection of difference)"] --> U["2. Utterance (Selection of form & intent)"]
    U --> V["3. Understanding (Ego distinguishes I vs U)"]
    V --> A["Acceptance (Follow-up communication)"]
    V --> R["Rejection (Counter-communication / Refutatio)"]
```

**Operatsiyne pravylo dlya `eloquence`:** Chetvertyy etap — **pryynyattya abo vidkhylennya** (*Annahme / Ablehnung*) — uzhe nalezhyt do nastupnoyi komunikatsiyi. Zavdannya avtora — zrobyty mezhu mizh *informatsiyeyu* (fakt, metryka, dokaz) i *povidomlennyam* (rekomendatsiya, prokhannya, interpretatsiya) prozoroyu. Prozorist tsiyeyi mezhi znyzhuye kohnityvnyy opir chytacha.

---

## 2. Try neymovirnosti komunikatsiyi ta media yikh podolannya

Luman formulyuye komunikatsiyu yak strukturno neymovirnu podiyu. Suspilstvo evolyutsiyno vynayshlo try klasy media, shchob peretvoryuvaty neymovirnist na rutynu:

1. **Neymovirnist rozuminnya** (zamknenist svidomostey) $\rightarrow$ dolayetsya **movoyu** (semantyka, syntaksys, stabilni znaky).
2. **Neymovirnist dosyahnennya adresata** (prostorovo-chasovi mezhi usnoyi prysutnosti) $\rightarrow$ dolayetsya **media poshyrennya** (pysmo, knyhodrukuvannya, radio, internet, API-platformy).
3. **Neymovirnist uspikhu / pryynyattya selektsiyi** (chomu Ego maye poklasty chuzhu propozytsiyu v osnovu vlasnykh diy?) $\rightarrow$ dolayetsya **symvolichno heneralizovanymy media komunikatsiyi (SHMK)**.

### Matrytsya symvolichno heneralizovanykh media ta binarnykh kodiv

Kozhna funktsionalna pidsystema suspilstva operuye vlasnym binarnym kodom i prohramamy (kryteriyamy korektnoho prysvoyennya kodu):

| Pidsystema | Symvolichne media | Binarnyy kod (`+` / `-`) | Prohramy veryfikatsiyi | Vidpovidna poverkhnya v `eloquence` |
| :--- | :--- | :--- | :--- | :--- |
| **Nauka** | Istyna (*Wahrheit*) | Istynno / Khybno | Metody, vidtvoryuvani eksperymenty, teoriyi | `research`, `encyclopedic_article` |
| **Pravo** | Pravo (*Recht*) | Pravomirno / Nepravomirno | Zakony, pretsedenty, protsedury dovedennya | `legal_forensic_brief` |
| **Ekonomika** | Hroshi (*Geld*) | Platizh / Neplatizh | Tsiny, byudzhety, ROI, yunit-ekonomika | `executive_brief`, biznes-memo |
| **Polityka** | Vlada (*Macht*) | Uryad / Opozytsiya | Politychni prohramy, mandaty, holosuvannya | `speech`, publichni debaty |
| **Masmedia** | Informatsiya / Novyna | Informatsiya / Ne-informatsiya | Novynni kryteriyi, konflikt, lokalnist, chysla | `article`, `social_media_post`, `website` |
| **Osvita** | Kar'yera / Kvalifikatsiya | Skladeno / Ne skladeno | Navchalni prohramy, rubryky otsinyuvannya | `book`, `docs_runbook`, treninhy |

**Antypatern «mizhsystemnoyi hlukhoty» (kodova dedyferentsiatsiya):** Yakshcho tekhnichnyy zvit dlya `executive_board` napysanyy vyklyuchno v kodi nauky (`istynno/khybno`) bez perekladu v kod ekonomiky (`ryzyk/vartist/termin`), pidsystema upravlinnya ne rezonuye z tekstom. U `eloquence` za tsey pereklad vidpovidaye kalibruvannya osey 1–3 (`Domain`, `Audience`, `Intent`).

---

## 3. Podviyna kontynhentnist, dyferentsiatsiya y evolyutsiya

- **Podviyna kontynhentnist (*Doppelte Kontingenz*):** «Ya roblyu te, shcho ty khochesh, yakshcho ty robysh te, shcho ya khochu». Oskilky obydvi storony bachat vzayemnu nevyznachenist, vynykayut stabilni **ochikuvannya ochikuvan** — zhanrovi kontrakty (format RFC, naukovoyi retsenziyi, sudovoyi promovy). Porushennya zhanrovoho kontraktu zmushuye chytacha vytrachaty resurs na rozshyfrovku pravyl hry zamist zmistu.
- **Funktsionalna dyferentsiatsiya ta strukturne spryazhennya (*Strukturelle Kopplung*):** Systemy ne keruyut odna odnoyu napryamu, a lyshe podraznyuyut (*Irritation*). Konstytutsiya spryahaye pravo y polityku; kontrakt — pravo y ekonomiku; tekhnichna spetsyfikatsiya — inzheneriyu y biznes. Yakisnyy `rfc_adr_memo` pratsyuye yak interfeys strukturnoho spryazhennya.
- **Evolyutsiya komunikatsiyi (Variatsiya $\rightarrow$ Selektsiya $\rightarrow$ Restabilizatsiya):**
  1. *Variatsiya* — poyava nespodivanoho formulyuvannya, metafory chy zaperechennya.
  2. *Selektsiya* — pidkhoplennya termina abo arhumentu v podalshykh tekstakh chy rishennyakh.
  3. *Restabilizatsiya* — zakriplennya v standartakh, slovnykakh i navchalnykh kanonakh (yak u `domain:eloquence/rules/` ta OKF-reyestrakh).

---

## 4. Cheklist zastosuvannya Lumana do tekstu

1. **Perevirte informatsiynu riznytsyu:** Vydalit rechennya, zaperechennya yakykh ne zminyuye zhodnoho faktu chy rishennya.
2. **Uzhodte binarnyy kod iz pidsystemoyu adresata:** Dlya rady dyrektoriv — ekonomika y ryzyk; dlya retsenzenta — falsyfikovanist i metod; dlya sudu — norma y sklad dokazu.
3. **Zakhystit mezhu *Information* / *Utterance*:** Vidokremlyuyte perevireni dani vid avtorskoyi rekomendatsiyi (`Evidence -> Mechanism -> Decision`).
4. **Proyektuyte nastupnyy khid (*Anschlussfähigkeit*):** Zakinchuyte dokument tochkoyu prodovzhennya komunikatsiyi (konkretne rishennya, pytannya, data rev'yu).

---

## Dzherela

- Luhmann, Niklas. *Social Systems* (Stanford University Press, 1995) — [Stanford University Press catalog](https://www.sup.org/books/sociology/social-systems).
- Luhmann, Niklas. *Theory of Society, Volume 1* (Stanford University Press, 2012) — [Stanford University Press catalog](https://www.sup.org/books/sociology/theory-society-volume-1).
- Britannica overview of Niklas Luhmann and sociological systems theory — [Niklas Luhmann | Britannica](https://www.britannica.com/biography/Niklas-Luhmann).
- Seidl, David. "Luhmann's Theory of Autopoietic Social Systems" (Munich enterprise Research) — [LMU Munich Systems Theory reference](https://epub.ub.uni-muenchen.de/1661/).
