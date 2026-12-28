---
type: Reference
title: "CCM — Eloquence, Rhetoric & Human Presentation Domain Router (v3.5.0)"
description: "L1 Cascade Context Mapping router for domain:eloquence v3.5.0: final human-presentation layer across 7 axes, 17 catalog surfaces + book, 168 ELQ rules, 7-facet FTS5 text corpus (video/audio ignored), ISO 24495, Ukrainian orthography 2026, 11 MCP Tools (eloquence-engine v2.5.0) + 2 TQR Library MCP Tools."
tags: [tqr, ccm, domain, eloquence, human-presentation, rhetoric, iso24495, faceted-ia, orthography]
status: stable
generated: { by: "agent:elq-core-arch", at: "2026-12-15T10:30:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: domain
tqr_version: "2027.01.07"
---

# Router domenu krasnomovstva (`domain:eloquence` v3.5.0 / `eloquence-engine` v2.5.0)

**Stryzhen:** Odna yasna naskrizna nytka (`<= 15` sliv) + kalibruvannya za 7 osyamy + zhyvyy rytm movlennya + Plain Language (`ISO 24495`) + perevirena Rust-yadrom i Pravopysom 2026 proza bez AI-shabloniv.

> **Misiya domenu:** Fundamentalnyy shar finalnoho predstavlennya (human presentation & representation) usikh tekstiv, vystupiv, rezultativ i vysnovkiv, yaki AI/LLM/ML ta ahentni konveyery stvoryuyut dlya lyudey — vid osobystykh notatok i lystiv do kerivnytstva, naukovtsiv, pravnykiv, chytachiv vebsaytiv, sotsmerezh, dokumentatsiyi ta knyzhok. Mashynni formaty (`.quipu`, `.qloom`, `.convergence_engine`, `JSON-RPC`, `Protobuf`, syra telemetriya) **nikoly** ne prokhodyat cherez `eloquence`.

> **Instrumentalna poverkhnya v3.5.0:** **11 MCP Tools (`eloquence-engine v2.5.0`) + 2 TQR Library MCP Tools** (`tqr_eloquence_library_search`, `tqr_eloquence_check_freshness`) · **17 katalohovykh poverkhon + `book`** (`17` dyrektoriy/alias-profiliv u `targets/`) · **168 veryfikovanykh pravyl** (`ELQ-R001..R168`, `RB-01..RB-14`) · **tekstovyy korpus FTS5 (`CAT-01..CAT-16`, 7 fasetiv)**, u yakomu video- y audiofayly povnistyu ihnoruyutsya.

---

## 🧭 Matrytsya JIT-marshrutyzatsiyi (`Zadacha ↔ Fayl`)

| Hrupa / Zadacha | Chytaty (JIT) | Shar | Klyuchovyy fokus |
| :--- | :--- | :---: | :--- |
| **Standart lyudskoho predstavlennya ta povne pravylo v3.5.0** | [`../../../okf/standards/human-presentation-eloquence.md`](../../../okf/standards/human-presentation-eloquence.md) · [`rules_full/eloquence-governance-full.md`](rules_full/eloquence-governance-full.md) | L3 | Obov’yazkovyy finalnyy shar dlya lyudskykh tekstiv, mezha mashynnykh formativ, ISO 24495, `EditionAndFreshnessGuard`, orthography 2026 i 168 pravyl. |
| **L3 standarty domenu (`v3.5.0`, 5 standartiv)** | [`standards/README.md`](standards/README.md) | L3 | Kompaktni L3 normy (`<= 84` ryadkiv): ISO 24495, fasetna IA × DITA 2.0, dramaturhiya y arky, obchyslyuvalna arhumentatsiya, svizhist vydan. |
| **Kanonichna metodolohiya ta instruktsiyi ahenta** | [`../methodologies/agent_instructions_eloquence.md`](../methodologies/agent_instructions_eloquence.md) · [`../skills/eloquence-methodology/SKILL.md`](../skills/eloquence-methodology/SKILL.md) | L2 | 8-sektsiyna metodolohiya: Diátaxis, Williams *Clarity & Grace*, 6 pravyl Orvella, syntaksys Kurylo, 5 kanoniv Kvintiliana, Sparkline Duarte, v3.5.0 invarianty. |
| **Arkhitektura 7 osey i fasetna IA (`v3.5.0`)** | [`../architecture/README.md`](../architecture/README.md) · [`../architecture/v3_5_faceted_ia_and_corpus_architecture.md`](../architecture/v3_5_faceted_ia_and_corpus_architecture.md) | L1/L2 | 8 domeniv, 8 audytoriy, 8 intentiv, **17 katalohovykh poverkhon + `book`**, `11+2` MCP Tools, 7-fasetna IA, kontekstnyy `ASD-STE100`. |
| **Yedyna tekstova biblioteka FTS5 (`CAT-01..CAT-16`)** | [`../library/README.md`](../library/README.md) · [`../references/communication_science_corpus_registry.md`](../references/communication_science_corpus_registry.md) | L1/L3 | `var/indexes/eloquence_library_fts.db`, podviynyy reyestr, `tqr_eloquence_library_search`, `tqr_eloquence_check_freshness`; video- y audiofayly ihnoruyutsya. |
| **Doslidzhennya 2026: rytoryka, IA ta standarty** | [`../references/deep_research_2026_rhetoric_ia_practices.md`](../references/deep_research_2026_rhetoric_ia_practices.md) | L3 | Pershodzherela 2023–2026: `ISO 24495-1/2/3`, WCAG 2.2, DITA 2.0, ArgBench, skhemy Voltona, Dunh, storitelinh ta ukrayinska rytorychna tradytsiya. |
| **Komunikatsiya: systemy, semiotyka y dialoh** | [`../communication/README.md`](../communication/README.md) | L1/L2 | N. Luman (systemy y mediakody), semiotyka y CDA (Losyev, Hrynov-Hrynevych, Fillips i Yorhensen, Prokhorov), dialoh (Buber, Bom, Rodzhers, Hrays). |
| **Teoriya rytoryky, «Sens ⇔ Tekst», dramaturhiya y hermenevtyka** | [`../theory/README.md`](../theory/README.md) | L1/L2 | Metaboly Hrupy μ, ~60 leksychnykh funktsiy I. Melchuka, dramaturhiya (Aristotel, Makki, Snayder, Chabbak, Diks), de Man i Bakhtin. |
| **Operatsiyni ranbuky (`runbooks/`)** | [`../runbooks/README.md`](../runbooks/README.md) | L2 | 5 pokrokovykh protsedur: keynote-promovy, knyzhky/monohrafiyi, forenzyka, Diátaxis × ISO 24495 i flagship-monohrafiyi OSS + render ilyustratsiy. |
| **Stratehichni pleybuky (`playbooks/`)** | [`../playbooks/README.md`](../playbooks/README.md) | L2 | Matrytsya vyboru dramaturhichnoyi modeli + pleybuk bahatopoverkhnevoyi kampaniyi navkolo odniyeyi naskriznoyi nytky. |
| **Naskrizni konveyery (`workflows/`)** | [`../workflows/README.md`](../workflows/README.md) | L2 | Vkhidna 67-pozytsiyna voronka, parlamentskyy 9-rushiynyy krusibl (`ideation` + `decision_making`), storitelinh/promovy y forenzyka. |
| **Tsilovi poverkhni vyvodu (`targets/`)** | [`../targets/README.md`](../targets/README.md) · [`../targets/encyclopedic_article/editorial_corpus/README.md`](../targets/encyclopedic_article/editorial_corpus/README.md) | L1/L2 | **17 katalohovykh poverkhon + `book`** (`17` dyrektoriy/alias-profiliv, zokrema `personal_note`, `executive_brief`, `legal_forensic_brief`, `editorial_corpus/`), pre-2022 pryklady y PDF. |
| **14 knyzhok pravyl (`168` aksiom `ELQ-R001..R168`)** | [`../rules/README.md`](../rules/README.md) · [`../standards/overview.md`](../standards/overview.md) · [`../rules/living-speech-and-persuasion.md`](../rules/living-speech-and-persuasion.md) | L2/L3 | `RB-01..RB-14` (`RB-13` dramaturhiya, `RB-14` ISO 24495 i fasetna IA), `eloquence_rules_catalog.json`, Throughline Law, Gift Over Pitch. |
| **Kanony rytoryky (5+3, antychnist, ispanska y Kyyevo-Mohylyanka)** | [`../rhetoric_canons/README.md`](../rhetoric_canons/README.md) | L1/L2 | *Inventio..Pronuntiatio* + 3 metakanony, 68 terminiv `LA↔UK↔EN`, attychni oratory, Hrasian (*Agudeza*), Prokopovych i Dovhalevskyy. |
| **Vyholoshennya (`Pronuntiatio / Actio`)** | [`../delivery/README.md`](../delivery/README.md) | L1/L2 | Dykhannya, temp `125–145` sliv/khv, 4 typy pauz, rozmitka vystupu, kinesyka y *Chironomia*. |
| **Pam’yat (`Ars Memoriae` × `MemPalace`)** | [`../memory/README.md`](../memory/README.md) | L1/L2 | Metod lokusiv (F. Yeyts), *Imagines Agentes*, nytka promovy (G. Shtaub), ratsionalne chytannya (Povarnin, Adler), `AAAK`. |
| **Ukrayinske movoznavstvo, pereklad i mylozvuchnist** | [`../linguistics/README.md`](../linguistics/README.md) | L1/L2 | 47 vydan Izbornyka, mylozvuchnist (`u/v`, `i/y/ta`), antykalky, pidhotovka perekladacha y leksychni funktsiyi Melchuka. |
| **Universalnyy svitohlyad (editorial_corpus + TRH)** | [`../worldview/README.md`](../worldview/README.md) | L1/L2 | `editorial_corpus_corpus_xml` > `SLOVNYK editorial_corpus` > `26` TRH = **`165,033`** unikalnykh zapysiv u FTS5 + mist ponyatiynoho zazemlennya korpusu. |
| **Redahuvannya, tekstolohiya, korektura y retsenzuvannya** | [`../editing/README.md`](../editing/README.md) | L1/L2 | 31 posibnyk, tekstolohiya y paleohrafiya (Reyser), linhvistychna ekspertyza (Baranov), `Audit Diff Matrix`, rezhymy `proofread / edit / review`. |
| **Formalna lohika, erystyka y arhumentatsiya** | [`../logic/README.md`](../logic/README.md) | L1/L2 | 20 pidruchnykiv, mystetstvo sporu (S. Povarnin), 4 zakony lohiky, MECE-podil, 20 khyb i karty dovedennya. |
| **Metodolohiyi, pryklady (`EX-01..12`) i laby** | [`../practices_and_examples/README.md`](../practices_and_examples/README.md) | L1/L2 | Zhyvi pre-2022 pryklady + forenzyka, 5-sekundnyy povorot, ISO 24495, perefrazuvannya Melchuka y 10 dvomovnykh labiv (`UK`/`EN`). |
| **Skily krasnomovstva ta subskily** | [`../../../skills/eloquence-architect/SKILL.md`](../../../skills/eloquence-architect/SKILL.md) · [`../skills/README.md`](../skills/README.md) | L2 | Unifikovanyy skil + profilni subskily (naukovi rukopysy, BLUF-memo, Voice-DNA, kopiraytynh, forenzyka, peremovyny, mylozvuchnist, kontekstnyy `asd-ste100`). |
| **Persony ta Voice-DNA reyestry (`contributor`)** | [`../personas/contributor/contributor_style_registry.json`](../personas/contributor/contributor_style_registry.json) · [`../../../src/tqr/eloquence/personas.py`](../../../src/tqr/eloquence/personas.py) | L2 | 6-rehistrovyy Voice-DNA reyestr (`blog_social`, `popular`, `pop_science`, `scientific_research`, `scientific_academic`, `encyclopedic_editorial_corpus`), `pause-effect`, `orthography`, `rostra`. |
| **Chynnyy ukrayinskyy orthography 2026 (`orthography`)** | [`../../../skills/ukrainian-orthography/SKILL.md`](../../../skills/ukrainian-orthography/SKILL.md) · [`../../../skills/editorial_corpus-orthography/SKILL.md`](../../../skills/editorial_corpus-orthography/SKILL.md) | L2 | Determinovanyy linter i formater `§§ 1–168` (`TqrClient().orthography`), obov’yazkovo parnyy do `eloquence_audit` dlya ukrayinskykh tekstiv. |

---

## 🔗 Kros-domenni zv’yazky (Semantic Tunnels)

1. **`domain:linguistics` (Keruvannya CNL / ASD-STE100, morfolohiya ta orthography 2026):** [`../../linguistics/ccm/README.md`](../../linguistics/ccm/README.md)
2. **`domain:ideation` (Obrazy, metafory, *Agudeza* ta inventsiya ideation_core):** [`../../ideation/ccm/README.md`](../../ideation/ccm/README.md)
3. **`domain:decision_making` & `parliamentary-debate` (Dual-Register `ASD-STE100` Wire $\to$ `Eloquence v3.5 + orthography` Human Hansard):** [`../../decision_making/ccm/README.md`](../../decision_making/ccm/README.md) · [`../../../skills/parliamentary-debate/SKILL.md`](../../../skills/parliamentary-debate/SKILL.md) · [`../../../docs/PARLIAMENTARY_DEBATE_ARCHITECTURE.md`](../../../docs/PARLIAMENTARY_DEBATE_ARCHITECTURE.md)
4. **`domain:enterprise` (Produktovi teksty, kopiraytynh, peremovyny y tsinnisni propozytsiyi):** [`../../enterprise/ccm/README.md`](../../enterprise/ccm/README.md)
5. **`domain:editorial_corpus` (Entsyklopedychnyy faktazh, editorial_corpus-kanon i naukove redahuvannya):** [`../../editorial_corpus/ccm/README.md`](../../editorial_corpus/ccm/README.md)
6. **`domain:leadership` (Inbound-pozytsionuvannya, CV/Djinni y treker publikatsiy):** [`../../leadership/ccm/README.md`](../../leadership/ccm/README.md) · [`../../leadership/playbooks/publication_progress_tracker.md`](../../leadership/playbooks/publication_progress_tracker.md)
