---
type: Runbook
title: "Keynote & Speech Production Runbook (Inventio to Pronuntiatio)"
description: "Step-by-step operational runbook for producing, structuring, memorizing, rehearsing, and linting a 5-45 minute keynote or TED-style talk using 7-axis calibration, Sparkline/McKee turns, Method of Loci, and vocal prosody gates."
tags: [eloquence, runbook, keynote, speech, ted, sparkline, memoria, pronuntiatio, okf]
status: stable
generated: { by: "agent:elq-core-arch", at: "2026-12-15T10:30:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: domain
tqr_version: "2027.01.03"
---

# Ranbuk pidhotovky y vyholoshennya keynote-promovy (`speech` × `presentation`)

**Meta:** Za 6 vidtvoryuvanykh etapiv proyty shlyakh vid syroho bryfu do vidrepetyruvanoho vystupu tryvalistyu 5–45 khvylyn z odniyeyu naskriznoyu nytkoyu, zhyvym rytmom, Assertion-Evidence slaydamy y perevirkoyu cherez `eloquence-engine v2.5.0`.

---

## Peredumovy (Stage 0)

1. Zafiksovano tsilovyy slot chasu (`5`, `12`, `18` abo `30–45` khv) i bazovyy temp movlennya **`125–145` sliv/khv** (tobto dlya 18-khv TED-promovy byudzhet stanovyt **`2,250–2,600` sliv**).
2. Vyznacheno 7-osovyy kortezh (`Axis 1–4`): zazvychay `Audience = conference_audience`, `Surface = speech` (+ parnyy `presentation`), `Intent = inspire_storytell` abo `persuade_decide`.
3. Dostupni instrumenty: `tqr eloquence`, `domains/eloquence/scripts/target_linter.py`, `domains/eloquence/scripts/ted_story_linter.py`, `orthography` (dlya `UK`).

---

## Krok 1. *Inventio* — Naskrizna nytka y 5-sekundnyy povorot

1. Sformulyuyte **Throughline (`<= 15` sliv):** odne rechennya, yake slukhach maye povtoryty kolezi nastupnoho ranku.
2. Zadayte **test Diksa (Pochatok $\neq$ Kinets):** zapyshit stan heroya do povorotu y protylezhnyy stan pislya «5-sekundnoho momentu».
3. Zberit 2–3 perevireni fakty/metryky z `worldview/` abo korporatyvnoho korpusu (`tqr_eloquence_library_search`); use, shcho ne pratsyuye na naskriznu nytku, vidsichit.

```bash
tqr eloquence plan --surface speech --audience conference_audience --intent inspire_storytell --language uk
```

## Krok 2. *Dispositio* — Karkas Sparkline × Makki

1. Rozkladit promovu na **4–6 blokiv** za skhemoyu Nensi Duarte (*What Is* $\leftrightarrow$ *What Could Be* $\rightarrow$ *New Bliss*) z oporoyu na 5 chastyn klasychnoyi dyspozytsiyi (*Exordium, Narratio, Confirmatio, Refutatio, Peroratio*).
2. Perevirte **pravylo Makki:** u kozhnomu syuzhetnomu blotsi maye vidbutysya zmina tsinnisnoho zaryadu (`+` $\rightarrow$ `-` abo `-` $\rightarrow$ `+`). Blok bez zminy zaryadu — tse prykhovana lektsiya; ob'yednayte abo vydalit yoho.
3. Zaplanuyte tochku **Refutatio (vyperedzhennya skeptyka):** dayte slovo naysylnishomu zaperechennyu zaly shche do finalnoho zaklyku.

## Krok 3. *Elocutio* — Zhyve movlennya, rytm i nulovyy AI-slop

1. Perepyshit «knyzhkovi» rechennya pid usne dykhannya: korotki udarni frazy (`4–8` sliv) na povorotakh, seredni opovidni (`14–22` slova) u stseni, tsilove vidkhylennya dovzhyny rechen **`stddev >= 3.0`**.
2. Dlya ukrayinskoyi promovy zastosuyte pravyla mylozvuchnosti (`u/v`, `i/y/ta`) ta diyeslivnoho syntaksysu O. Kurylo (`RB-09`), pryberit diyeprykmetnykovi kalky y rozshchepleni prysudky.
3. Synkhronizuyte slaydy za standartom **Assertion-Evidence (M. Alley, `RB-07`):**
   - Zaholovok slaydu = **povne tverdzhennya (`<= 12` sliv)**, a ne yarlyk («Arkhitektura»).
   - Tilo slaydu = **1 vizualnyy dokaz** (skhema, hrafik, kontrastne chyslo), nul spyskiv iz 6+ bulitiv.

## Krok 4. Determinovanyy audyt chernetky (Gate L4)

Zapustit paket perevirok (dlya ukrayinskoho tekstu — obov'yazkovo u pari z `orthography`):

```bash
python3 ${TQR_PACKS_ROOT}/eloquence/scripts/target_linter.py --target speech --file <draft.md>
python3 ${TQR_PACKS_ROOT}/eloquence/scripts/ted_story_linter.py --file <draft.md>
tqr eloquence audit --surface speech --file <draft.md>
```

**Porih prokhodzhennya:** 0 blokuvalnykh AI-klishe (`RB-10`), `stddev >= 3.0`, vidsutnist orfohrafichnykh defektiv Pravopysu 2026 (`orthography`), slova v mezhakh chasovoho byudzhetu.

## Krok 5. *Memoria* — Palats pam'yati ta nytka promovy

1. Ne zauchuyte tekst doslivno (okrim pershykh 2 rechen, kulminatsiynoyi formuly y finalnoyi frazy).
2. Zakripit 5–7 opornykh blokiv na znayomomu marshruti **Method of Loci** (F. Yeyts / *Ad Herennium*) z yaskravymy vizualnymy obrazamy (*imagines agentes*) i styslymy yakoryamy `AAAK` (`domains/eloquence/memory/README.md`).
3. Vynesit 1-storinkovu **kartu perekhodiv** (kinets bloku $N$ $\rightarrow$ persha fraza bloku $N+1$ za metodom G. Shtauba).

## Krok 6. *Pronuntiatio / Actio* — Partytura pauz i 3 prohony

1. Nanesit u robochomu stsenariyi 4 typy pauz (`domains/eloquence/delivery/README.md`):
   - `[|]` (`0.5 s`) — syntaksychnyy podil smyslovykh hrup;
   - `[||]` (`1.5 s`) — pered klyuchovym chyslom abo povorotom (*Peripeteia*);
   - `[|||]` (`2.5–3.0 s`) — pislya rytorychnoho zapytannya chy udarnoho insaytu;
   - `[BREATH]` — marker diafrahmalnoho vdykhu pered dovhoyu frazoyu.
2. Provedit 3 repetytsiyi:
   - **Prohin 1 (tayminh):** stoyachy, iz taymerom; vidkhylennya vid slotu ne bilshe $\pm 5\%$.
   - **Prohin 2 (tilo y pohlyad / *Chironomia*):** vidkryta pozytsiya, zazemlena stiyka, kontakt pohlyadom iz 3 sektoramy zaly (abo linzoyu kamery).
   - **Prohin 3 (stres-test Q&A):** 5 nezruchnykh zapytan u rezhymi `debate_qa` (1 rechennya-teza + 1 perevirenyy fakt $\le 45$ s na vidpovid).

---

## Vorota zavershennya (Exit Gates)

- Naskrizna nytka sformulovana u $\le 15$ sliv i pidtverdzhena finalom.
- `target_linter.py --target speech` ta `tqr eloquence audit` povertayut 0 krytychnykh pomylok.
- Slaydy prokhodyat pravylo Assertion-Evidence (`<= 12` sliv u zaholovku, bez tekstovykh stin).
- Proydeno shchonaymenshe 2 povni prohony z kontrolem tempu `125–145` WPM.

---

## Dzherela

- Anderson, Chris. *TED Talks: The Official TED Guide to Public Speaking* — [TED Speaker Guide](https://www.ted.com/participate/organize-a-local-tedx-event/tedx-organizer-guide/speakers-program/prepare-your-speaker).
- Alley, Michael. *The Craft of Scientific Presentations* — [Penn State Assertion-Evidence Approach](https://www.assertion-evidence.com/design-templates.html).
- Duarte, Nancy. *Resonate* — [Duarte Sparkline methodology](https://www.duarte.com/resources/books/resonate/).
