---
type: Runbook
title: "Longform Book & Monograph Editing Runbook"
description: "Multi-pass operational runbook for developmental editing, structural verification, stylistic polish, Ukrainian orthography 2026 compliance, and textological proofing of books and monographs."
tags: [eloquence, runbook, book, monograph, editing, textology, orthography, okf]
status: stable
generated: { by: "agent:elq-core-arch", at: "2026-12-15T10:30:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: domain
tqr_version: "2027.01.03"
---

# Ranbuk redahuvannya y pidhotovky knyhy abo monohrafiyi (`book` × `research`)

**Meta:** Provesty rukopys velykoho obsyahu (`250–25,000` sliv na rozdil) cherez 5 poslidovnykh prokhodiv bez ruynuvannya avtorskoho holosu (*Voice-DNA*) i bez kovzannya v «kosmetychnu pasyvnist».

---

## Peredumovy (Stage 0)

1. Oryhinal rukopysu zberezheno v nezminnomu (read-only) znimku; usi pravky vedutsya na robochiy kopiyi z vidstezhennyam dyfu (`Audit Diff Matrix`).
2. Vyznacheno typ vydannya: **tekhnichna/naukova monohrafiya** (rezhym Two-Track: fakty y formuly nedotorkanni bez yavnoho pidtverdzhennya avtora) abo **non-fikshn / pidruchnyk** (`book`).
3. Skladeno **Protect-List** (avtorski terminy, idiomy, svidomi stylistychni markery, yaki redaktor ne maye prava «userednyuvaty»).
4. Uvimkneno **Edition & Freshness Guard:** dlya normatyvnykh posylan pereviryayetsya chynnist standartiv (`orthography 2026`, `ISO 24495`, `DSTU 8302:2015`, aktualni versiyi bibliotek).

---

## Prokhid 1. Arkhitekturno-kompozytsiyne redahuvannya (Developmental Edit)

Pereviryayetsya karkas knyhy *do* pravky okremykh rechen:
1. **Karta tez po rozdilakh:** Kozhen rozdil vypysuyetsya v 1 rechennya («Yaku model chytach opanuye na vykhodi?»). Perevirte vidsutnist povtoriv i lohichnykh provaliv mizh rozdilamy (MECE-podil).
2. **Kontrakt peredumov:** Chy ne vykorystovuye rozdil 2 terminiv, yaki vvodyatsya lyshe v rozdili 5?
3. **Balans teoriyi ta dokaziv:** Kozhna abstraktna teza maye oporu na konkretnyy keys, kontrpryklad abo pershodzherelo (`worldview/` abo bibliohrafichnyy reyestr).
4. **Dramaturhiya non-fikshn (Makki / Diks):** Pochatok kozhnoho rozdilu vidkryvayetsya napruhoyu, paradoksom abo konkretnoyu zadacheyu (Zakon tsikavosti pered vyznachennyam), a ne formalnym vstupom «U tsomu rozdili my rozhlyanemo…».

## Prokhid 2. Faktolohichno-tekstolohichna perevirka (Fact & Textology Gate)

1. **Veryfikatsiya faktiv i tsytat (S. Reyser / Two-Track):**
   - Kozhnu doslivnu tsytatu zvireno z pershodzherelom (avtor, vydannya, rik, storinka/parahraf).
   - Perevireno uzhodzhenist dat, vlasnykh nazv, abreviatur ta odynyts vymiryuvannya po vsomu rukopysu.
2. **Hlosariy terminiv (Hrynov-Hrynevych):**
   - Vytyahnit usi klyuchovi terminy rozdilu; perekonaytesya, shcho odne ponyattya ne nazyvayetsya troma riznymy synonimamy v susidnikh abzatsakh.
3. **Svizhist posylan:** Zapustit `tqr_eloquence_check_freshness` dlya vsikh tsytovanykh standartiv i posibnykiv.

## Prokhid 3. Liniyne stylistychne redahuvannya (Line Edit — Williams × Melchuk × Kurylo)

1. **Potik «Stare $\rightarrow$ Nove» (Dzh. Vilyams):** Pochatok rechennya pidkhoplyuye vidomu temu poperednoho; nove tverdzhennya perenosytsya v pozytsiyu naholosu naprykintsi rechennya.
2. **Antykantselyaryt i leksychni funktsiyi I. Melchuka:**
   - Zhortayte lantsyuzhky rodovykh vidminkiv i rozshchepleni prysudky (`Oper_1 + S_0(V)` $\rightarrow$ pryame diyeslovo).
   - Pereviryayte kolokatsiyi `Magn` ta `Oper_1` na kalky (`ukhvalyuvaty rishennya`, `braty uchast`, `zavdavaty shkody`).
3. **Kontrol rytmu y shchilnosty abzatsiv:**
   - Tsilova variatyvnist rechen dlya `book`: **`stddev >= 3.5`**.
   - Unykayte sutsilnykh «tsehlyn» ponad `95–120` sliv bez strukturnoho perepochynku (pidzaholovka, spysku, skhemy abo korotkoho abzatsu-pidsumku).
4. **Anty-AI-slop brandmauer (`RB-10`):** Vyluchayte syntetychni perekhody («u suchasnomu dynamichnomu sviti», «varto zaznachyty, shcho», «na zavershennya slid pidkreslyty»), zberihayuchy holos avtora z Protect-List.

## Prokhid 4. Korektura y typohrafika (Proofreading — orthography 2026)

1. **Ukrayinskyy orthography 2026 (`§§ 1–168`):** Perevirte cherhuvannya `u/v`, `i/y/ta`, `z/iz/zi`, feminityvy (za stylem vydannya), skladni slova, defisy, orthography inshomovnykh vlasnykh nazv.
2. **Typohrafika:**
   - Ukrayinski lapky «yalynky» (`«...»`), dovhe tyre (`—`) iz probilamy v teksti, korotke tyre (`–`) u chyslovykh diapazonakh (`2020–2026`), nerozryvni probily pered odynytsyamy vymiryuvannya y initsialamy.
   - Numeratsiya tablyts, rysunkiv, vynosok i spysku literatury (`DSTU 8302:2015` dlya naukovykh vydan) bez propuskiv i dublikativ.

## Prokhid 5. Avtomatyzovana perevirka y Audit Diff Matrix

```bash
python3 ${TQR_PACKS_ROOT}/eloquence/scripts/target_linter.py --target book --file <chapter.md>
tqr eloquence audit --surface book --file <chapter.md>
```

Sformuyte **Audit Diff Matrix** dlya kozhnoho rozdilu:

| Lokatsiya | Klas pravky | Bulo | Stalo | Obgruntuvannya (pravylo `ELQ-R*` / `§ Pravopysu`) |
| :--- | :--- | :--- | :--- | :--- |
| Rozd. 2, abz. 4 | Syntaksys / `ELQ-R097` | *...* | *...* | Usuneno nominalizatsiyu ta vidnovleno aktora |

---

## Vorota zavershennya (Exit Gates)

- Usi 5 prokhodiv vykonani poslidovno; zhodna faktychna teza ne zminena bez pidtverdzhennya avtora.
- `target_linter.py --target book` ta `orthography` povertayut 0 krytychnykh zauvazhen.
- Terminolohichnyy hlosariy uzhodzhenyy na rivni vsiyeyi knyhy (0 konfliktnykh synonimiv dlya klyuchovykh ponyat).
- Skladena povna `Audit Diff Matrix` iz klasyfikatsiyeyu pravok (`Sutnisna`, `Stylistychna`, `Pravopysna`).

---

## Dzherela

- Williams, Joseph M. & Bizup, Joseph. *Style: Lessons in Clarity and Grace* — [Pearson Higher Education](https://www.pearson.com/en-us/subject-catalog/p/style-lessons-in-clarity-and-grace/P200000002850).
- University of Chicago Press. *The Chicago Manual of Style (18th ed.)* — [CMOS Online](https://www.chicagomanualofstyle.org/home.html).
- Natsionalna komisiya zi standartiv derzhavnoyi movy — [Ukrayinskyy orthography (ofitsiyna baza)](https://mova.gov.ua/diyalnist/pravopis).
