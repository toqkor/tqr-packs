---
type: Runbook
title: "Modular Diataxis & ISO 24495 Documentation Migration Runbook"
description: "Step-by-step operational runbook for migrating monolithic or bureaucratic documentation into modular Diataxis x OASIS DITA 2.0 topic types compliant with ISO 24495-1:2023, ISO 24495-2:2025, WCAG 2.2, and context-gated ASD-STE100 Issue 9."
tags: [eloquence, runbook, diataxis, dita, iso24495, ste100, wcag, documentation, okf]
status: stable
generated: { by: "agent:elq-core-arch", at: "2026-12-15T10:30:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: domain
tqr_version: "2027.01.03"
---

# Ranbuk mihratsiyi dokumentatsiyi na modulnu model Diátaxis × ISO 24495

**Meta:** Rozshchepyty monolitnu abo byurokratychnu dokumentatsiyu na atomarni, bahatorazovo vykorystovuvani topiky za 4 kvadrantamy Diátaxis × DITA 2.0, pryvesty movu u vidpovidnist do **ISO 24495-1:2023 / 24495-2:2025** ta aktyvuvaty **ASD-STE100 Issue 9** lyshe na dozvolenykh anhlomovnykh tekhnichnykh poverkhnyakh.

---

## Peredumovy (Stage 0)

1. Vyznacheno nabir vykhidnykh dokumentiv i tsilovu poverkhnyu (`docs_runbook`, `rfc_adr_memo`, `website`, `legal_forensic_brief` abo `github_readme`).
2. Perevireno movu y oblast zastosuvannya `ASD-STE100`:
   - `language == "en"` i poverkhnya `docs_runbook` / `rfc_adr_memo` / protsedurnyy tekhnichnyy rehlament $\rightarrow$ uvimknuty `ASD-STE100 Issue 9` (`resolve_ste100_policy`).
   - `language == "uk"` abo naratyvno-publichni poverkhni (`speech`, `article`, `social_media_post`, `book`) $\rightarrow$ `ASD-STE100` **VYMKNENO**; zastosovuvaty ISO 24495 + ukrayinsku prozovu normu (`RB-09`, orthography 2026).
3. Zapushcheno perevirku aktualnosty tsytovanykh standartiv cherez `tqr_eloquence_check_freshness`.

---

## Krok 1. Audyt i rozshcheplennya za matrytseyu Diátaxis × DITA 2.0

Klasyfikuyte kozhen rozdil staroho dokumenta y roznesit zmishani frahmenty v okremi fayly:

| Kvadrant Diátaxis | Vidpovidnyy topik DITA 2.0 | Pytannya chytacha | Suvora zaborona (antyzmishuvannya) |
| :--- | :--- | :--- | :--- |
| **Tutorial** (navchannya) | `<learningContent>` / pokrokovyy urok | «Provedy mene vid nulya do pershoho rezultatu» | Ne vstavlyayte povnyy spysok usikh praportsiv CLI |
| **How-to Guide** (instruktsiya) | `<task>` / `<troubleshooting>` | «Yak meni vyrishyty konkretnu zadachu X?» | Ne chytayte lektsiyu z istoriyi protokolu |
| **Reference** (dovidnyk) | `<reference>` | «Yaki tochni parametry, typy, kody y mezhi?» | Ne dodavayte avtorskykh mirkuvan i porad |
| **Explanation** (poyasnennya) | `<concept>` | «Chomu tse sproyektovano same tak?» | Ne khovayte vseredyni krytychni komandy deployu |

## Krok 2. Mikrorytorychnyy kontrakt `<shortdesc>` i prohresyvne rozkryttya

1. Na pochatku kozhnoho topika dodayte **1–2 rechennya-stryzhen** (analoh DITA `<shortdesc>` i `**Stryzhen:**` u TQR): chytach maye za 5 sekund zrozumity, chy vidkryv pravylnyy fayl.
2. Dodayte sektsiyu **«Koly NE zastosovuvaty» (`When NOT to Use`)** iz vkazivkoyu alternatyvnoho dokumenta.
3. Prysvoyte OKF v0.3 frontmatter (`type`, `title`, `description`, `tags`, `status`, `generated`, `verified: []`, `stale_after`) i 7-fasetni metadani dlya indeksatsiyi, yakshcho dokument vkhodyt u domennyy korpus.

## Krok 3. Redaktura za 4 pryntsypamy ISO 24495-1:2023

Perevirte kozhen topik za 4 obov'yazkovymy pryntsypamy standartu:

1. **Relevant (Relevantnist):** Chytach bachyt lyshe te, shcho potribne dlya yoho zadachi. Vydalit sluzhbovu peredistoriyu ta «dyskleymery zarady dyskleymeriv».
2. **Findable (Znakhidnist):** Informatyvni zaholovky-diyi («Yak nalashtuvaty taymaut», a ne «Zahalni polozhennya»), tablytsi dlya paralelnykh porivnyan, korotki abzatsy (`<= 95` sliv).
3. **Understandable (Zrozumilist):**
   - Aktyvnyy stan iz nazvanym aktorom («Server povertaye 429», a ne «Mozhe buty otrymano pomylku»).
   - Odne rechennya — odna instruktsiya (osoblyvo u protsedurakh `<task>`).
   - Umovy pereduyut diyi («Yakshcho port zaynyatyy, vykonayte X», a ne «Vykonayte X, yakshcho port zaynyatyy»).
4. **Usable (Prydatnist do diyi):** Kozhen krok maye pereviryuvanyy ochikuvanyy rezultat i chitkyy shlyakh vidnovlennya pry pomyltsi (dostupnist za **WCAG 2.2 AA** — zrozumili posylannya bez «natysnit tut», kontrastna struktura tablyts i spyskiv).

## Krok 4. Profilne posylennya (Pravo abo Nauka abo STE-100)

- **Dlya yurydychnoyi komunikatsiyi (ISO 24495-2:2025):** Zaminit lantsyuzhky posylan «vidpovidno do punktu 3.4 vyshchezaznachenoho» na pryamyy perekaz normy + tochne posylannya v duzhkakh; vidokremte prava, obov'yazky y sanktsiyi v rizni kolonky tablytsi.
- **Dlya naukovoyi komunikatsiyi (ISO/DIS 24495-3):** Zberihayte tochni epistemichni obmezhennya (rozmir vybirky, dovirchi intervaly, mezhi uzahalnennya), sproshchuyuchy syntaksys, a ne tochnist faktu.
- **Dlya anhlomovnoyi tekhnichnoyi protsedury (ASD-STE100 Issue 9):** Maksymalna dovzhyna protsedurnoho rechennya `<= 20` sliv, opysovoho `<= 25` sliv, maksymum `3` imennyky v klasteri, odne slovo — odne znachennya.

## Krok 5. Determinovana veryfikatsiya mihratsiyi (Gate L4)

```bash
python3 ${TQR_PACKS_ROOT}/eloquence/scripts/target_linter.py --target docs_runbook --file <migrated_topic.md>
/usr/bin/python3 ~/src/tqr/harness/lint/okf_ccm_lint.py --root <target_dir>
tqr eloquence audit --surface docs_runbook --file <migrated_topic.md>
```

---

## Vorota zavershennya (Exit Gates)

- Zhoden topik ne zmishuye 2+ kvadranty Diátaxis.
- Usi 4 pryntsypy ISO 24495-1:2023 (relevant, findable, understandable, usable) pidtverdzheni kontrolnym chytannyam i linterom.
- `target_linter.py` ta `okf_ccm_lint.py` povertayut 0 blokuvalnykh pomylok.
- Posylannya na zastarili vydannya standartiv zamineni abo yavno markovani cherez `EditionAndFreshnessGuard`.

---

## Dzherela

- ISO 24495-1:2023 — *Plain language — Part 1: Governing principles and guidelines* — [ISO Standard 78907](https://www.iso.org/standard/78907.html).
- ISO 24495-2:2025 — *Plain language — Part 2: Legal communication* — [ISO Standard 85774](https://www.iso.org/standard/85774.html).
- ISO 24495-3:2026 — *Plain language — Part 3: Science writing* — [ISO Standard 86938](https://www.iso.org/standard/86938.html).
- Diátaxis Documentation Framework — [Diátaxis Compass](https://diataxis.fr/compass/).
- OASIS DITA Technical Committee — [OASIS DITA Specification](https://www.oasis-open.org/committees/tc_home.php?wg_abbrev=dita).
- ASD-STE100 Issue 9 — [Simplified Technical English Specification](https://www.asd-ste100.org/about.html).
- W3C — [Web Content Accessibility Guidelines (WCAG) 2.2](https://www.w3.org/TR/WCAG22/).
