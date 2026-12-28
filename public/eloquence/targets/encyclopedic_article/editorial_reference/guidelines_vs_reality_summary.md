---
type: Reference
title: "editorial_corpus Methodological Guidelines vs. 11-Year Portal Reality Summary"
description: "Empirical cross-tabulation of 73 editorial_corpus normative prescriptions against 86,584 XML NS0 + 18,688 live Docker MediaWiki pages."
tags: [eloquence, encyclopedic_editorial_corpus, editorial_corpus, guidelines, audit]
status: stable
generated: { by: "agent:rust-core-builder", at: "2026-12-09T22:20:00Z" }
ccm_layer: target-subsection
tqr_version: "2026.12.09"
---

# editorial_corpus Guidelines vs. Portal Reality Summary (`73` Prescriptions)

Full dual-ledger report: [`editorial_corpus_STYLE_GUIDELINES_VS_REALITY_REPORT.md`](file://${HOME}/src/editorial_corpus/docs/editorial/editorial_corpus_STYLE_GUIDELINES_VS_REALITY_REPORT.md).

## 1. Where 11-Year Portal Practice Surpassed 2015 Print Guidelines

- **H2 Section Architecture (`SYNT-06`)**: `100.0%` Gold compliance on articles `>= 2,000` chars.
- **Canonical Literature Section (`STR-01`)**: `99.9%` Gold compliance (`== Literatura ==`).
- **Internal Wikilinks (`STR-06`)**: `100.0%` Gold compliance.
- **DSTU 8302:2015 No-Dash Separators (`BIBL-08`)**: `98.8%` Gold compliance.
- **SMW Author Attribution (`STR-08`)**: `99.7%` Gold compliance (`+67.2%` era delta 2019–2026 vs 2015–2018).
- **En-Dash Ranges (`TYPO-02`)**: `83.9%` Gold compliance (`+60.9%` era delta).
- **Expanded Abbreviations (`ABBR-05`)**: `83.7%` Gold compliance (`rayon`, `oblast`, `imeni` online).

## 2. Persistent Portal Anti-Patterns Requiring Automated Guarding

- **Double Spaces (`TYPO-06`)**: `46.7%` Gold compliance (`14,446` hits).
- **ASCII Apostrophe (`TYPO-05`)**: `63.8%` Gold compliance (use `’` U+2019).
- **Pre-2019 orthography Drift (`PRAV-01`)**: `1,093` Gold hits for `proekt` instead of `proyekt`.
- **Active Participles & Calques (`NPOV-07`)**: `-uyuchyy/-ayuchyy` & calques (`547+150+130+114` hits).
- **Unexpanded `RF` (`ABBR-07`)**: `40.5%` Gold compliance (prefer `Rosiyska Federatsiya`).
- **Bibliography `URL:` Prefix (`BIBL-03`)**: `14.8%` Gold compliance.

## 3. Prescription Register Snapshot (Top 25)

| ID | Category | Rule | Gold % | Standard % | Era Delta |
| :--- | :--- | :--- | ---: | ---: | ---: |
| `LEAD-01` | `LEAD` | Naholos u zaholovnomu slovi (hasli) |  |  | 17.55 |
| `LEAD-02` | `LEAD` | Napivzhyrne vydilennya hasla ('''Haslo''') |  |  | -4.71 |
| `LEAD-03` | `LEAD` | Tyre pislya hasla zamist drukovanoyi komy |  |  | -2.08 |
| `LEAD-04` | `LEAD` | Kanonichna formula definitsiyi (Genus + Differentia) |  |  | -1.84 |
| `LEAD-05` | `LEAD` | Zaborona tavtolohichnykh pochatkiv definitsiyi |  |  | -0.01 |
| `LEAD-06` | `LEAD` | Inversovane biohrafichne haslo (Prizvyshche, Im'ya Po batkovi) |  |  | None |
| `LEAD-07` | `LEAD` | Biohrafichni daty u formati (DD.MM.YYYY — DD.MM.YYYY) |  |  | None |
| `LEAD-08` | `LEAD` | Etymolohichna abo latynska dovidka v duzhkakh odrazu pislya hasla |  |  | -3.76 |
| `LEAD-09` | `LEAD` | Vidsutnist «suchasnyy» / «diyach N st.» u biohrafichniy definitsiyi |  |  | None |
| `LEAD-10` | `LEAD` | Vkazivka movy tvorchosti u stattyakh pro pysmennykiv |  |  | None |
| `TYPO-01` | `TYPO` | Dovhe tyre (—) z probilamy mizh pidmetom i prysudkom |  |  | 21.78 |
| `TYPO-02` | `TYPO` | Korotke tyre (–) bez probiliv u chyslovykh i chasovykh promizhkakh |  |  | 60.88 |
| `TYPO-03` | `TYPO` | Zaborona defisa (-) zamist tyre u chyslovykh intervalakh |  |  | -4.84 |
| `TYPO-04` | `TYPO` | Typohrafski lapky-yalynky («...») zamist pryamykh ("...") |  |  | 3.76 |
| `TYPO-05` | `TYPO` | Drukarskyy apostrof (’) zamist pryamoho ASCII (') |  |  | -19.47 |
| `TYPO-06` | `TYPO` | Vidsutnist podviynykh probiliv (print-carryover) |  |  | -25.11 |
| `TYPO-07` | `TYPO` | Zaborona sumizhnykh duzhok )( |  |  | -2.47 |
| `TYPO-08` | `TYPO` | Vidsutnist artefaktiv perenosu sliv (m'yaki defisy z druku) |  |  | -4.45 |
| `ABBR-01` | `ABBR` | Zaborona skorochennya «r.» / «rr.» pislya roku tsyframy |  |  | -7.9 |
| `ABBR-02` | `ABBR` | Arabski tsyfry dlya stolit (18 st.) zamist rymskykh |  |  | 0.07 |
| `ABBR-03` | `ABBR` | Zaborona rymskykh tsyfr dlya stolit (XIX st., XX st.) |  |  | -1.38 |
| `ABBR-04` | `ABBR` | Chotyryznachni desyatylittya (1870-ti) bez «rr.» |  |  | 15.2 |
| `ABBR-05` | `ABBR` | Rozhortannya drukovanykh skorochen (r-n, obl., im.) v e-editorial_corpus |  |  | -7.14 |
| `ABBR-06` | `ABBR` | Vidmova vid initsial-skorochen hasla (A., B. p.) u portalniy versiyi |  |  | -12.04 |
| `ABBR-07` | `ABBR` | «Rosiyska Federatsiya» (portal) vs «RF» (druk) |  |  | None |
