---
type: Rule
title: "Laws of Formal Logic, Concept Operations & Proof Architectures"
description: "Normative rules for the 4 fundamental laws of logic, rigorous definition and MECE heading division, and proof architectures mapped across all 13 output targets."
tags: [eloquence, logic, rules, mece, definition, proof-architecture, mill-methods]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T20:52:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T20:52:00Z" }
stale_after: "2027-05-29"
ccm_layer: rules
tqr_version: "2026.11.29"
---

# Laws of Formal Logic, Concept Operations & Proof Architectures

**Rule:** Every expository, technical, persuasive, or analytical artifact MUST preserve term identity, internal consistency, sufficient reason, and single-basis MECE structure, and MUST select the proof architecture dictated by its output target.

---

## 1. The Four Fundamental Laws of Logic

Za kanonom A. Ye. Konverskoho, L. Kravchuka ta yurydychnoyi lohiky (dyv. [`_index.md`](_index.md)), korektne mirkuvannya spyrayetsya na chotyry bazovi zakony:

| # | Zakon / Law | Formula | Normatyvna vymoha do tekstu | Typove porushennya |
| :---: | :--- | :---: | :--- | :--- |
| 1 | **Zakon totozhnosti** (*Law of Identity*) | $A \equiv A$ | Kozhen klyuchovyy termin zberihaye yedynyy, zafiksovanyy obsyah i zmist uprodovzh usoho tekstu. | Pidmina ponyat (*equivocation*): «systema» na pochatku = API, u vysnovku = usya kompaniya. |
| 2 | **Zakon nesuperechnosti** (*Law of Non-Contradiction*) | $\neg(A \land \neg A)$ | Dva nesumisni tverdzhennya pro odyn predmet u toy samyy chas i v tomu samomu vidnoshenni ne mozhut buty razom istynnymy. | Vstup obitsyaye «nulovyy dauntaym», a rozdil mihratsiyi vymahaye «15 khv zupynky». |
| 3 | **Zakon vyklyuchenoho tretoho** (*Law of Excluded Middle*) | $A \lor \neg A$ | Dlya binarnoyi tezy u fiksovanomu konteksti istynnym ye abo tverdzhennya, abo yoho lohichne zaperechennya (tretoho ne dano). | Rozmyti psevdo-rishennya u finali RFC/ADR zamist chitkoho `Accept` / `Reject`. |
| 4 | **Zakon dostatnoyi pidstavy** (*Law of Sufficient Reason*) | $B \vdash A$ | Kozhna teza $A$ musyt buty obgruntovana perevirenymy arhumentamy $B$ i demonstratyvnym zv'yazkom ($\text{Teza} \leftarrow \text{Arhumenty} \leftarrow \text{Demonstratsiya}$). | Holoslivne tverdzhennya («tsya arkhitektura krashcha») bez benchmarkiv, prykladiv chy deduktsiyi. |

> **Prymitka pro kontekst:** Zakon vyklyuchenoho tretoho ne poshyryuyetsya na promizhni hradatsiyi nechitkykh, imovirnisnykh chy bahatoznachnykh otsinok — u takykh vypadkakh spershu zadayte shkalu abo porih binaryzatsiyi (dyv. [`a152_19.md`](archive/a152_19.md)).

---

## 2. Concept Operations: Definition & MECE Division

### 2.1. Rigorous Definition (*Definitio*)

Dlya zaprovadzhennya novoho termina vykorystovuyte klasychnu formulu **$Dfd = Dfn$** cherez nayblyzhchyy rid i vydovu vidminnist (**genus proximum + differentia specifica**):

1. **Proportsiynist (spivmirnist):** Obsyah oznachuvanoho ($Dfd$) dorivnyuye obsyahu oznachuyuchoho ($Dfn$) — zhodnykh nadto shyrokykh abo nadto vuzkykh formulyuvan.
2. **Vidsutnist kola (*non-circularity*):** $Dfn$ ne mistyt $Dfd$ i ne vyznachayetsya cherez pokhidne vid $Dfd$ (*idem per idem*).
3. **Yasnist i pozytyvnist:** Vyznachayte cherez suttyevi pozytyvni oznaky, a ne lyshe cherez zaperechennya (krim suto nehatyvnykh ponyat) chy metafory.

### 2.2. MECE Taxonomic Division of Headings (*Divisio*)

Bud-yaka iyerarkhiya zaholovkiv, klasyfikatsiy abo spyskiv u dokumenti pidporyadkovuyetsya pravylam **lohichnoho podilu ponyat** (dilene ponyattya $\to$ chleny podilu za yedynoyu pidstavoyu podilu):

1. **Yedyna pidstava podilu (*Single Basis*):** Na odnomu rivni iyerarkhiyi dilit obsyah lyshe za odniyeyu oznakoyu (napryklad, za etapom zhyttyevoho tsyklu, abo za rollyu, ale ne zmishuyte «studenty dennoyi formy, zaochnoyi ta vidminnyky»).
2. **Vzayemovyklyuchnist i vycherpnist (*MECE — Mutually Exclusive, Collectively Exhaustive*):** Chleny podilu ne peretynayutsya, a yikhnya suma dorivnyuye obsyahu dilenoho ponyattya.
3. **Ne menshe dvokh pidpunktiv (`>= 2` children):** Yakshcho rodove ponyattya podilyayetsya, vono musyt maty shchonaymenshe 2 vydy; yedynyy pidzaholovok («1.1» bez «1.2») ye lohichno defektnym — abo zhornit yoho v batkivskyy rozdil, abo vydilit druhyy chlen podilu.
4. **Zaborona strybkiv u podili (*No Level-Skipping*):** Perekhodte poslidovno vid rodu do nayblyzhchykh vydiv, ne zmishuyuchy vydy riznykh rivniv uzahalnennya.
5. **Ne plutayte podil ponyattya z podilom tsiloho na chastyny (*Mereology*):** «Krayina $\to$ respublika, monarkhiya» — tse rodo-vydovyy podil (kozhen chlen ye krayinoyu). «Krayina $\to$ oblast, rayon» — tse mereolohichne chlenuvannya (oblast ne ye krayinoyu). U taksonomiyakh i zaholovkakh yavno rozriznyayte typy (vydy) i komponenty (chastyny).

---

## 3. Proof & Exposition Architectures Mapped Across 13 `targets/`

Obyrayte strukturu dovedennya vidpovidno do komunikatyvnoyi poverkhni ([`../targets/README.md`](../targets/README.md)):

| Arkhitektura dovedennya | Lohichnyy mekhanizm | Koly zastosovuvaty | Tsilovi `targets/` |
| :--- | :--- | :--- | :--- |
| **Deductive Pyramid / BLUF** | Teza (vysnovok) u pershomu abzatsi $\to$ hrupovani MECE-arhumenty $\to$ fakty y dani. | Kerivni rishennya, operatyvni zapyty, arkhitekturni kompromisy. | [`email`](../targets/email/rules.md), [`slack_messengers`](../targets/slack_messengers/rules.md), [`rfc_adr_memo`](../targets/rfc_adr_memo/rules.md), [`presentation`](../targets/presentation/rules.md), [`ai_chat_response`](../targets/ai_chat_response/rules.md) |
| **Inductive / Detective Arc** | Konkretne sposterezhennya abo paradoks $\to$ poslidovni dokazy $\to$ insayt / throughline. | Zaluchennya audytoriyi, pereosmyslennya, vystupy y veb-ese. | [`social_media_post`](../targets/social_media_post/rules.md), [`speech`](../targets/speech/rules.md), [`website`](../targets/website/rules.md) |
| **Hypothetico-Deductive (IMRaD)** | Pytannya y hipoteza $\to$ metodolohiya y veryfikatsiya $\to$ rezultaty $\to$ obmezhennya y vysnovok. | Doslidzhennya, analitychni statti, naukovi ta tekhnichni zvity. | [`article`](../targets/article/rules.md), [`research`](../targets/research/rules.md) |
| **Constructive Concrete-to-Abstract** | Minimalnyy pratsyuyuchyy pryklad / zadacha $\to$ pokrokove uzahalnennya $\to$ formalna model. | Navchannya, onbordynh, inzhenerna dokumentatsiya y knyhy. | [`book`](../targets/book/rules.md), [`github_readme`](../targets/github_readme/rules.md), [`docs_runbook`](../targets/docs_runbook/rules.md) |

### 3.1. Mill's Causal Methods (dlya prychynno-naslidkovykh tverdzhen)

Koly tekst stverdzhuye prychynu intsydentu, rehresiyi chy efektu (osoblyvo u [`research`](../targets/research/rules.md), [`rfc_adr_memo`](../targets/rfc_adr_memo/rules.md), [`docs_runbook`](../targets/docs_runbook/rules.md) ta [`ai_chat_response`](../targets/ai_chat_response/rules.md)), veryfikuyte prychynnist za metodamy Dzh. S. Millya:

1. **Metod podibnosti (*Agreement*):** U vsikh vypadkakh poyavy yavyshcha $E$ prysutniy lyshe odyn spilnyy poperedniy faktor $C$.
2. **Metod vidminnosti (*Difference*):** Dva vypadky identychni za vsima umovamy, krim faktora $C$; tam, de ye $C$, vynykaye $E$, de nemaye $C$ — nemaye $E$ (zolotyy standart A/B i root-cause bisektsiyi).
3. **Ob'yednanyy metod (*Joint Method*):** Poyednannya podibnosti (hrupa z efektom) i vidminnosti (kontrolna hrupa bez efektu).
4. **Metod suputnikh zmin (*Concomitant Variations*):** Zmina intensyvnosti $C$ zakonomirno zminyuye intensyvnist $E$ (vazhlyvo dlya navantazhuvalnykh testiv i korelyatsiynykh trendiv).
5. **Metod zalyshkiv (*Residues*):** Vidnimannya vidomykh prychyn zalyshaye zalyshkovyy efekt, zumovlenyy shche ne vrakhovanym faktorom.

---

## When NOT to Use

Ne zastosovuyte zhorstku sylohistychnu abo BLUF-strukturu tam, de vona ruynuye zhanrovyy efekt abo superechyt seredovyshchu:
- **Khudozhniy storitelinh i osobysti istoriyi** bez analitychnoyi tezy — nadmirna deduktsiya vbyvaye napruhu (vykorystovuyte induktyvnu duhu, zberihayuchy lyshe zakon nesuperechnosti).
- **Empatychna kryzova pidtrymka abo deeskalatsiya konfliktu** — formalne sprostuvannya pomylok spivrozmovnyka pered emotsiynym vyznannyam pohirshuye kontakt.
- **Poetychni, aforystychni chy metaforychni zaholovky**, de bahatoznachnist ye navmysnym khudozhnim pryyomom, a ne lohichnym terminom.
- **Domeny neklasychnykh imovirnisnykh otsinok**, de zakon vyklyuchenoho tretoho $A \lor \neg A$ bez kvantyfikatsiyi porohu stvoryuye khybnu dylemu.

---

## Pre-Send Quality Checklist

- [ ] **Identity:** Chy mayut usi klyuchovi terminy odnakove znachennya vid pershoho do ostannoho abzatsu?
- [ ] **Non-Contradiction:** Chy nemaye vzayemovyklyuchnykh tverdzhen mizh zaholovkom, tezoyu, prykladamy y vysnovkamy?
- [ ] **Sufficient Reason:** Chy pidkriplena kozhna teza relevantnymy, istynnymy arhumentamy ta yavnym vysnovkom?
- [ ] **Definitions & MECE:** Chy oznacheni novi terminy bez kola, i chy maye kozhen podilenyy rozdil `>= 2` vzayemovyklyuchnykh pidpunkty za yedynoyu pidstavoyu?
- [ ] **Target Architecture:** Chy vidpovidaye obrana skhema dovedennya (Pyramid, Detective Arc, IMRaD, Concrete-to-Abstract) tsilovomu `target/`?

## References

- [`README.md`](README.md) — L1 router for `domain:eloquence/logic`.
- [`_index.md`](_index.md) — Annotated catalog of the 20 archived logic textbooks.
- [`logical_fallacies_and_proof_audit.md`](logical_fallacies_and_proof_audit.md) — Diagnostic guide for 20 fallacies and proof auditing.
- [`../targets/README.md`](../targets/README.md) — Routing matrix for all 13 output targets.
