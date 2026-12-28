---
type: Runbook
title: "Forensic Linguistic & Argument Audit Runbook"
description: "Operational runbook for conducting forensic linguistic examinations, argument-map audits, Status Causae framing, Walton scheme verification, fallacy detection, and legal-forensic brief validation."
tags: [eloquence, runbook, forensic-linguistics, argumentation, status-causae, logic, legal, okf]
status: stable
generated: { by: "agent:elq-core-arch", at: "2026-12-15T10:30:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: domain
tqr_version: "2027.01.03"
---

# Ranbuk linhvistychnoyi ekspertyzy y audytu arhumentatsiyi (`legal_forensic_brief`)

**Meta:** Determinovano rozklasty spirnyy tekst, pravovyy vysnovok abo polemichnyy dokument na tverdzhennya, presupozytsiyi, dokazy y lohichni khyby, sformuvaty obgruntovanyy ekspertnyy vysnovok abo kontrarhumentatsiyu (*Refutatio*).

---

## Peredumovy (Stage 0)

1. Otrymano nezminnyy oryhinal doslidzhuvanoho tekstu (zi zberezhennyam tochnoyi orfohrafiyi, punktuatsiyi, metadanykh i dat).
2. Vyznacheno yurysdyktsiynyy abo analitychnyy mandat: **linhvistychna ekspertyza tekstu** (metodyka O. Baranova) abo **audyt arhumentatsiyi / pidhotovka pravovoyi pozytsiyi** (Povarnin × *Status Causae* × ISO 24495-2:2025).
3. Aktyvni zasterezhennya: zhodnykh personalnykh danykh u publichnykh lohakh (`[REDACTED_*]`); finalni yurydychni rishennya ta podannya do sudu mayut status `ONE_WAY_DOOR -> WAITING_HUMAN`.

---

## Krok 1. Izolyatsiya predmeta sporu (*Status Causae*)

Za antychnym i klasychnym sudovym kanonom (`RB-01`, `RB-02`) zafiksuyte, na yakomu same rivni lezhyt spir, shchob ne atakuvaty khybnu tsil:

1. **Status Coniecturalis (Fakt):** Chy mala podiya/diya mistse vzahali i khto yiyi vchynyv?
2. **Status Definitivus (Kvalifikatsiya):** Pid yake tochne vyznachennya chy normu pidpadaye vstanovlenyy fakt?
3. **Status Qualitatis (Otsinka/Obstavyny):** Chy bula diya vypravdanoyu, spivmirnoyu, zdiysnenoyu bez umyslu?
4. **Status Translationis (Protsedura/Yurysdyktsiya):** Chy nalezhnyy orhan, protsedura i dopustymist dokaziv?

## Krok 2. Dekompozytsiya vyslovlennya (Linhvistychna ekspertyza za O. Baranovym)

Rozpodilit klyuchovi frahmenty spirnoho tekstu za 4 diahnostychnymy katehoriyamy (nikoly ne zmishuyte yikh):

| Katehoriya | Diahnostychne pytannya | Mozhlyvist veryfikatsiyi na istynnist |
| :--- | :--- | :---: |
| **1. Tverdzhennya pro fakt** | Opysuye pereviryuvanu podiyu chy diyu v mynulomu/teperishnomu? | Tak (istynno / khybno) |
| **2. Otsinne sudzhennya / dumka** | Vyrazhaye sub'yektyvnu otsinku, smak abo interpretatsiyu bez faktolohichnoyi veryfikatsiyi? | Ni (pereviryayetsya lyshe forma i mezha dopustymosty) |
| **3. Presupozytsiya ta implikatura** | Yakyy prykhovanyy fakt podayetsya yak «samoochevydnyy» (Hrays / CDA)? | Tak — pidlyahaye eksplikatsiyi v ekspertnomu zviti |
| **4. Performatyv / zaklyk / pohroza** | Chy stvoryuye vyslovlennya pryame sponukannya do diyi chy pravove zobov'yazannya? | Otsinyuyetsya za prahmatychnym kontekstom (*Kairos*) |

## Krok 3. Karta dovedennya (S. Povarnin × Skhemy D. Voltona)

1. Vypyshit **holovnu tezu** ($T$) bez emotsiynoyi obhortky (perevirka za **Zakonom totozhnosty**: chy ne pidminyayetsya $T$ u seredyni tekstu?).
2. Pobuduyte derevo arhumentiv ($A_1, A_2, \dots, A_n$) i dlya kozhnoho zv'yazku vyznachte **arhumentatsiynu skhemu Voltona** (posylannya na eksperta, prychyna $\rightarrow$ naslidok, analohiya, pretsedent, naslidky).
3. Postavte **krytychni zapytannya skhemy** (napryklad, dlya arhumentu vid eksperta: *chy ekspert fakhovyy same v tsiy pidhaluzi? chy ye konsensus? chy isnuye konflikt interesiv?*).
4. Proskanuyte tekst za reyestrom **20 lohichnykh khyb i sofizmiv** (`domains/eloquence/logic/README.md`, `RB-03`): *ad hominem*, pidmina tezy, *post hoc*, khybna dylema, *petitio principii*, apelyatsiya do neznannya, manipulyatyvna statystyka.

## Krok 4. Konstruyuvannya vysnovku abo kontrarhumentatsiyi (`legal_forensic_brief`)

Strukturuyte pidsumkovyy dokument vidpovidno do **ISO 24495-2:2025 (Plain Language for Legal Communication)** ta kanonu *Dispositio*:

1. **Executive Verdict / BLUF:** 2–4 rechennya z pryamoyu vidpoviddyu na kozhne postavlene zapytannya.
2. **Vykhidni dani ta mezhi analizu:** Tochna tsytata doslidzhuvanykh frahmentiv i perelik dokumentiv.
3. **Tablytsya rozboru:** `Frahment -> Status (Fakt/Otsinka/Presupozytsiya) -> Skhema arhumentatsiyi -> Vyyavlenyy defekt abo dokaz`.
4. **Refutatio (dlya spirnykh pozytsiy):** Spochatku sformulyuyte **Steelman** pozytsiyi oponenta, potim nadayte tochkove sprostuvannya po kozhniy lantsi dokazu.
5. **Yurydychna yasnist (ISO 24495-2):** Unykayte latynskykh i kantselyarskykh nahromadzhen tam, de isnuye tochnyy ekvivalent zhyvoyu movoyu bez vtraty yurydychnoyi syly; kozhen obov'yazok maye yavnoho sub'yekta diyi (*khto* same i *v yakyy strok*).

## Krok 5. Determinovana perevirka ta korpusnyy perekhresnyy poshuk

```bash
python3 ${TQR_PACKS_ROOT}/eloquence/scripts/target_linter.py --target legal_forensic_brief --file <brief.md>
python3 ${TQR_PACKS_ROOT}/eloquence/scripts/eloquence_knowledge_engine.py search-library --query "status spravy ekspertyza arhumentatsiya" --category CAT-14 --limit 10
```

Dlya vysokoryzykovykh sporiv zapustit nezalezhnu kros-ekzamenatsiyu cherez `rostra` (`skills/rostra-debate/SKILL.md`) abo `eloquence-forensic-debate`.

---

## Vorota zavershennya (Exit Gates)

- Kozhen proanalizovanyy frahment klasyfikovanyy bez zmishuvannya faktu, otsinky y presupozytsiyi.
- Vyyavleni lohichni khyby pryv'yazani do konkretnykh tsytat iz nomeratsiyeyu ryadkiv/abzatsiv (0 holoslivnykh yarlykiv).
- Dokument proyshov `target_linter.py --target legal_forensic_brief` ta perevirku yasnosti za ISO 24495-2:2025.
- Usi vysnovky z pravovymy naslidkamy poznacheni yak ekspertnyy proyekt do zatverdzhennya lyudynoyu (`WAITING_HUMAN`).

---

## Dzherela

- ISO 24495-2:2025 — *Plain language — Part 2: Legal communication* — [ISO Standard 85774](https://www.iso.org/standard/85774.html).
- Walton, Douglas, Reed, Chris & Macagno, Fabrizio. *Argumentation Schemes* (Cambridge University Press, 2008) — [Cambridge Core](https://www.cambridge.org/core/books/argumentation-schemes/D58A17A9949F4A5923476831B164F013).
- Stanford Encyclopedia of Philosophy — [Fallacies](https://plato.stanford.edu/entries/fallacies/).
- Dung, Phan Minh. "On the acceptability of arguments and its fundamental role in nonmonotonic reasoning" (*Artificial Intelligence*, 1995) — [ScienceDirect DOI](https://www.sciencedirect.com/science/article/pii/000437029400041X).
