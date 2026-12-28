---
type: Reference
title: "editorial_corpus Canonical Phrases & Collocations (11-Year Empirical Corpus)"
description: "Top empirical CANONICAL_STABLE and BRANCH_STANDARD turns of phrase, PMI/log-odds z scores, and left/right token neighborhoods across 9,992 Gold editorial_corpus articles."
tags: [eloquence, encyclopedic_editorial_corpus, editorial_corpus, canonical-phrases, corpus-stats]
status: stable
generated: { by: "agent:rust-core-builder", at: "2026-12-09T22:05:00Z" }
ccm_layer: target-subsection
tqr_version: "2026.12.09"
---

# editorial_corpus Canonical Phrases & Collocations (`CANONICAL_STABLE` & `BRANCH_STANDARD`)

**Corpus Basis:** `9,992` `COHORT_GOLD` articles (`5,536,013` tokens, `475,156` sentences) vs `3,925` `COHORT_STANDARD` articles (`5,320` total extracted patterns: `2612` `CANONICAL_STABLE`, `1913` `BRANCH_STANDARD`).

## 1. Top `CANONICAL_STABLE` Turns of Phrase (by Gold Log-Odds Z)

| Pattern | Prio | Doc Freq | Gold Z | PMI | Left Context (`prev_tokens`) | Right Context (`next_tokens`) |
| :--- | :---: | ---: | ---: | ---: | :--- | :--- |
| `CHRONO: Data-front (U YYYY ...)` | `P0` | 4324 | 15.11 | 103.33 | — | -kh, na, do |
| `ABBR: ustaleni skorochennya (r., rr., st., tys., mln, in.)` | `P0` | 9219 | 9.78 | 182.22 | — | st, na, dyv |
| `teper ukrayina` | `P0` | 1446 | 8.47 | 6.90 | kyyiv, lviv, oblasti | ta, 2022, arkhitektor |
| `stanom na` | `P0` | 800 | 7.98 | 5.82 | ukrayiny, ukrayini, naselennya | 2020, 2022, 2021 |
| `svitovoyi viyny` | `P0` | 1412 | 7.53 | 9.81 | druhoyi, pershoyi, novoyi | ta, buv, 1914 |
| `BIO: profesor / dotsent` | `P0` | 1215 | 7.52 | 60.31 | — | profesor, ukrayina, nauk |
| `SYNTAX: lantsyuzhok rodovoho vidminka <=3` | `P0` | 12090 | 7.31 | 95.16 | — | na, ta, do |
| `BIO: eliptychnyy lantsyuzhok bez pidmeta (Pratsyuvav / Ocholyuvav / Vykladav)` | `P0` | 1777 | 7.21 | 195.26 | — | prats, ta, na |
| `brav uchast` | `P0` | 1179 | 6.87 | 10.41 | 2022, 2014, viyny | stvorenni, antyterorystychniy, boyakh |
| `druhoyi svitovoyi viyny` | `P0` | 1133 | 6.40 | 20.89 | chas, pislya, roky | ta, okupovano, buv |
| `druhoyi svitovoyi` | `P0` | 1136 | 6.34 | 10.75 | chas, pislya, roky | viyny, viynypochalosya, voyen |
| `CHRONO: Z YYYY / Vid YYYY` | `P0` | 4953 | 6.33 | 126.58 | — | na, vid, do |
| `razom iz` | `P0` | 1547 | 6.20 | 6.97 | st, yaki, shcho | rodynoyu, druzhynoyu, nym |
| `tys osib` | `P0` | 427 | 6.09 | 8.34 | ponad, blyzko, naselennya | hustota, 2016, 2014 |
| `ponad tys` | `P0` | 440 | 5.76 | 7.67 | stanovyt, nalichuye, stanovylo | osib, ha, km |
| `povernuvsya do` | `P0` | 595 | 5.41 | 6.06 | viyny, zhodom, znovu | frantsiyi, ridnoho, roboty |
| `universytet imeni` | `P0` | 690 | 5.35 | 8.06 | natsionalnyy, derzhavnyy, pedahohichnyy | tarasa, ivana, yuriya |
| `pid kerivnytstvom` | `P0` | 729 | 5.12 | 8.34 | pratsyuvav, ukrayiny, vchenykh | arkhitektora, profesora, akademika |
| `natsionalnyy universytet` | `P0` | 805 | 5.05 | 9.40 | kyyivskyy, kharkivskyy, teper | imeni, budivnytstva, lvivska |
| `na pochatku` | `P0` | 1571 | 4.78 | 5.10 | naprykintsi, -kh, st | st, 1990, 1930 |
| `pochatku st` | `P0` | 1116 | 4.71 | 7.23 | na, do, vid | na, do, koly |
| `chas druhoyi` | `P0` | 504 | 4.67 | 7.34 | pid, na, ruynuvannya | svitovoyi, punichnoyi, hromadyanskoyi |
| `teper nimechchyna` | `P0` | 296 | 4.67 | 5.94 | berlin, obydva, st | ta, kotryy, pysmennyk |
| `vstupyv do` | `P0` | 435 | 4.59 | 5.91 | roku, dobrovilno, shkoly | lav, aspirantury, ordenu |
| `vyshchoyi osvity` | `P0` | 349 | 4.44 | 10.25 | zakladiv, zaklad, zaklady | ukrayiny, ta, zvo |

## 2. Top `BRANCH_STANDARD` Collocations (by PMI)

| Pattern | Prio | Doc Freq | Gold Z | PMI | Left Context | Right Context |
| :--- | :---: | ---: | ---: | ---: | :--- | :--- |
| `akademichna baza vydannya dnu entsyklopedychne vydavnytstvo` | `P2` | 59 | -1.12 | 68.84 | — | rik |
| `samoviddane sluzhinnya ukrayinskomu narodovi prysvoyeno zvannya` | `P1` | 114 | 1.89 | 66.31 | ukrayiny, derzhavy | heroya, heroy |
| `virnist viyskoviy prysyazi prysvoyeno zvannya heroya` | `P2` | 138 | 1.09 | 65.46 | ukrayiny, narodovi, derzhavy | ukrayiny |
| `osobystu muzhnist heroyizm vyyavleni zakhysti derzhavnoho` | `P1` | 258 | 2.00 | 65.35 | za, vynyatkovu, vyznachnu | suverenitetu |
| `baza vydannya dnu entsyklopedychne vydavnytstvo rik` | `P2` | 59 | -1.12 | 65.23 | akademichna | 2024, 2020, 2025 |
| `muzhnist heroyizm vyyavleni zakhysti derzhavnoho suverenitetu` | `P1` | 265 | 2.09 | 64.92 | osobystu, vynyatkovu, za | ta |
| `vydavets derzhavna naukova ustanova entsyklopedychne vydavnytstvo` | `P2` | 55 | -1.11 | 63.96 | monohrafiyi, rekomendatsiyi, kyrydon | rik, ukladachi |
| `sluzhinnya ukrayinskomu narodovi prysvoyeno zvannya heroya` | `P1` | 113 | 1.87 | 63.61 | samoviddane | ukrayiny |
| `tverdist za shkaloyu tverdosti mineraliv moosa` | `P2` | 207 | -4.85 | 63.41 | sm, doskonala, rakovystyy | hustyna, shchilnist, pytoma |
| `tsilisnosti ukrayiny samoviddane sluzhinnya ukrayinskomu narodovi` | `P1` | 118 | 1.95 | 62.46 | terytorialnoyi | prysvoyeno, virnist, ta |
| `terytorialnoyi tsilisnosti ukrayiny virnist viyskoviy prysyazi` | `P2` | 158 | 1.42 | 62.45 | ta | prysvoyeno, nahorodzheno, nahorodzhenyy |
| `tsilisnosti ukrayiny virnist viyskoviy prysyazi prysvoyeno` | `P2` | 142 | 0.85 | 62.39 | terytorialnoyi | zvannya |
| `ukrayiny samoviddane sluzhinnya ukrayinskomu narodovi prysvoyeno` | `P1` | 113 | 1.87 | 62.21 | tsilisnosti | zvannya |
| `ukrayiny virnist viyskoviy prysyazi prysvoyeno zvannya` | `P2` | 142 | 0.85 | 61.22 | tsilisnosti | heroya, heroy |
| `kyyiv derzhavna naukova ustanova entsyklopedychne vydavnytstvo` | `P2` | 62 | -17.12 | 61.10 | yurkova | 2024, 2025, 2022 |
| `derzhavna naukova ustanova entsyklopedychne vydavnytstvo rik` | `P2` | 58 | -1.12 | 60.64 | vydavets, vydavnytstvo | vydannya |
| `udostoyennyam ordena zolota zirka 2023 posmertno` | `P1` | 90 | 1.97 | 60.52 | ukrayiny | shturmovyk |
| `terytorialnoyi tsilisnosti ukrayiny samoviddane sluzhinnya ukrayinskomu` | `P1` | 123 | 2.02 | 60.28 | ta | narodovi, narodu |
| `naukova ustanova entsyklopedychne vydavnytstvo rik vydannya` | `P2` | 58 | -1.12 | 59.93 | derzhavna | 2024, 2020, 2025 |
| `prysyazi prysvoyeno zvannya heroya ukrayiny udostoyennyam` | `P2` | 138 | 1.09 | 59.44 | viyskoviy | ordena, ordenu |

## 3. Semantic Discourse Families (MX350 GPU `nomic-embed-text`, 5,203 Patterns)

| Family ID | Ukrainian Label | Gold Count | Query Count | Top Gold Exemplars |
| :--- | :--- | ---: | ---: | :--- |
| `causal_attribution` | Prychynno-naslidkovi zv'yazky | 645 | 115 | `svitovoyi viyny`, `druhoyi svitovoyi viyny`, `druhoyi svitovoyi` |
| `chronological_transition` | Khronolohichni perekhody ta periodyzatsiya | 329 | 48 | `ABBR: ustaleni skorochennya (r., rr., st., tys., mln, in.)`, `pid kerivnytstvom`, `tsey period` |
| `institutional_appointment` | Instytutsiyne zasnuvannya ta pryznachennya | 219 | 17 | `BIO: profesor / dotsent`, `za zasluhy`, `obiymav posadu` |
| `diplomatic_stance` | Dyplomatychna pozytsiya ta mizhnarodni vidnosyny | 459 | 86 | `universytet imeni`, `natsionalnyy universytet`, `natsionalnyy universytet imeni` |
| `taxonomic_definition` | Taksonomichna definitsiya ta klasyfikatsiya | 324 | 58 | `SYNTAX: lantsyuzhok rodovoho vidminka <=3`, `teper nimechchyna`, `litnikh olimpiyskykh` |
| `quantitative_bound` | Kilkisni mezhi ta vymiryuvannya | 252 | 25 | `tys osib`, `vyshchoyi osvity`, `mln osib` |
| `biographical_trajectory` | Biohrafichna trayektoriya ta osvita | 125 | 7 | `narodyvsya sim’yi`, `na bazi`, `teper bilorus` |
| `scholarly_legacy_contribution` | Naukovyy ta kulturnyy vnesok | 1040 | 116 | `brav uchast`, `ponad tys`, `povernuvsya do` |
| `geographic_spatial_context` | Heohrafichna lokalizatsiya ta prostir | 150 | 19 | `olimpiyskykh ihrakh`, `teper rosiya`, `do rokiv` |
| `legal_normative_reference` | Pravovi normy ta zakonodavstvo | 139 | 16 | `zahalna kilkist naselennya`, `zolota zirka`, `zdobuv stupin` |
| `comparative_contrastive` | Porivnyannya, protystavlennya ta utochnennya | 359 | 34 | `pislya zakinchennya`, `mizhnarodnoho prava`, `na vulytsi` |
| `encyclopedic_antipattern_filler` | Stylistychni shtampy, kalky ta filery | 484 | 137 | `CHRONO: Data-front (U YYYY ...)`, `teper ukrayina`, `stanom na` |
