---
type: Reference
title: "Meaning-Text Theory (Igor Mel'cuk): Deep Syntax & Lexical Functions"
description: "Operational reference to Igor Mel'cuk's Meaning-Text Theory (MTT): multi-stratal semantic-to-phonetic transduction, deep vs surface syntax, and ~60 standard Lexical Functions (Magn, Oper1, Func0, Real1, Anti) for semantic-invariant paraphrasing."
tags: [eloquence, theory, meaning-text, melchuk, lexical-functions, paraphrasing, syntax, okf]
status: stable
generated: { by: "agent:elq-core-arch", at: "2026-12-15T10:30:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: domain
tqr_version: "2027.01.03"
---

# Teoriya «Sens ⇔ Tekst» Ihorya Melchuka ta leksychni funktsiyi

**Stryzhen:** Odna semantychna struktura (Sens) mozhe buty vyrazhena desyatkamy hramatychno y stylistychno riznykh fraz (Tekstiv) bez vtraty faktiv, yakshcho keruvaty perefrazuvannyam cherez formalni **leksychni funktsiyi** zamist pryblyznykh synonimiv.

Teoriya «Sens ⇔ Tekst» (*Meaning-Text Theory*, MTT), stvorena Ihorem Melchukom ta Oleksandrom Zholkovskym (rozvynena v Monrealskomu universyteti / OLST), opysuye pryrodnu movu yak bahatorivnevyy **transduktor** mizh semantychnym hrafom (Sensom) i fonetychnym/hrafichnym lantsyuzhkom (Tekstom).

---

## 1. Bahatorivneva arkhitektura transduktsiyi (`SemR` $\leftrightarrow$ `PhonR`)

MTT rozkladaye porodzhennya y analiz tekstu na 7 rivniv predstavlennya (kozhen perekhid opysuyetsya yavnymy pravylamy):

```mermaid
flowchart TD
    SEM["1. Semantic Representation (SemR): predicate-argument graph + communicative theme/rheme"] --> DSYNT["2. Deep-Syntactic Representation (DSyntR): content lexemes + Lexical Functions + actants I..VI"]
    DSYNT --> SSYNT["3. Surface-Syntactic Representation (SSyntR): language-specific grammatical relations & function words"]
    SSYNT --> DMORPH["4. Deep-Morphological Representation (DMorphR): lexemes + inflectional values"]
    DMORPH --> SMORPH["5. Surface-Morphological Representation (SMorphR): actual morphs"]
    SMORPH --> PHON["6-7. Deep & Surface Phonological/Graphic Representation (PhonR): prosody, euphony, orthography"]
```

### Chomu rozriznennya `DSyntR` vs `SSyntR` krytychne dlya redahuvannya y perekladu

- Na **hlybynno-syntaksychnomu rivni (`DSyntR`)** diye universalna valentnist (aktanty `I, II, III...`) ta abstraktni leksychni funktsiyi, ochyshcheni vid idiomatyky konkretnoyi movy.
- Na **poverkhnevo-syntaksychnomu rivni (`SSyntR`)** rozkryvayutsya movno-spetsyfichni pryymennyky, vidminky, poryadok sliv i kolokatsiyi.
- **Zakhyst vid kalok (UK $\leftrightarrow$ EN / RU):** Poslivnyy pereklad na rivni `SSyntR` porodzhuye kantselyaryt i kalky («pryymaty rishennya», «zdiysnyuvaty vplyv», «vidihravaty rol» u perevantazhenomu vyhlyadi). Pidyom do `DSyntR` $\rightarrow$ vybir pryrodnoyi ukrayinskoyi realizatsiyi `Oper1` abo povnoho diyeslova daye zhyvu ukrayinsku prozu (*«ukhvalyty rishennya»*, *«vplyvaty»*).

---

## 2. Systema standartnykh leksychnykh funktsiy (~60 LF)

**Leksychna funktsiya $f(X) = Y$** zistavlyaye klyuchovomu slovu $X$ (arhumentu) idiomatychnyy vyraz $Y$ (znachennya), yakyy vyrazhaye standartnyy smysl $f$ same dlya tsoho slova $X$.

### A. Paradyhmatychni leksychni funktsiyi (zamina slova v konteksti)

| LF | Semantyka | Pryklad (UK) | Pryklad (EN) |
| :--- | :--- | :--- | :--- |
| `Syn(X)` | Tochnyy abo blyzhniy synonim | `Syn(vysnovok)` = *pidsumok* | `Syn(error)` = *mistake, fault* |
| `Anti(X)` | Antonim | `Anti(peremoha)` = *porazka* | `Anti(accept)` = *reject* |
| `Conv_{21}(X)` | Konversyv (obernennya aktantiv `I ↔ II`) | `Conv_{21}(kupuvaty)` = *prodavaty* | `Conv_{21}(precede)` = *follow* |
| `S_0(X)` | Nominalizatsiya (imennyk vid diyeslova) | `S_0(analizuvaty)` = *analiz* | `S_0(verify)` = *verification* |
| `V_0(X)` | Verbalizatsiya (diyeslovo vid imennyka) | `V_0(rishennya)` = *vyrishuvaty* | `V_0(audit)` = *to audit* |
| `S_1(X)` / `S_2(X)` | Typovyy aktant 1 (ahent) / aktant 2 (ob'yekt) | `S_1(redahuvaty)` = *redaktor* | `S_1(defend)` = *counsel / defender* |

### B. Syntahmatychni leksychni funktsiyi (tochni kolokatsiyi)

| LF | Semantyka | Pryklad (UK) | Pryklad (EN) |
| :--- | :--- | :--- | :--- |
| `Magn(X)` | Vysokyy stupin / intensyvnist («duzhe») | `Magn(doshch)` = *prolyvnyy*; `Magn(pomylka)` = *hruba / krychushcha* | `Magn(rain)` = *heavy*; `Magn(contrast)` = *stark* |
| `AntiMagn(X)` | Slabkyy stupin | `AntiMagn(vplyv)` = *mizernyy / neznachnyy* | `AntiMagn(chance)` = *slim* |
| `Oper_1(X)` | Napivdopomizhne diyeslovo: aktant 1 vykonuye `X` | `Oper_1(udar)` = *zavdavaty*; `Oper_1(rishennya)` = *ukhvalyuvaty* | `Oper_1(decision)` = *make*; `Oper_1(audit)` = *conduct* |
| `Oper_2(X)` | Aktant 2 zaznaye `X` | `Oper_2(udar)` = *zaznavaty*; `Oper_2(pidtrymka)` = *distavaty* | `Oper_2(pressure)` = *come under* |
| `Func_0(X)` | `X` maye mistse / vidbuvayetsya (sub'yekt = `X`) | `Func_0(snih)` = *ide*; `Func_0(zakon)` = *diye* | `Func_0(silence)` = *reigns*; `Func_0(rule)` = *applies* |
| `Real_1(X)` | Aktant 1 realizuye pryznachennya `X` | `Real_1(hipoteza)` = *pidtverdyty*; `Real_1(obitsyanka)` = *dotrymaty* | `Real_1(promise)` = *keep*; `Real_1(goal)` = *reach* |
| `IncepOper_1(X)` | Pochaty vykonuvaty `X` | `IncepOper_1(borotba)` = *rozpochaty / staty do* | `IncepOper_1(campaign)` = *launch* |
| `FinFunc_0(X)` | `X` prypynyayetsya | `FinFunc_0(diya)` = *vycherpuyetsya / prypynyayetsya* | `FinFunc_0(storm)` = *subsides* |
| `CausFunc_0(X)` | Sprychynyty isnuvannya `X` | `CausFunc_0(kryza)` = *sprovokuvaty* | `CausFunc_0(bug)` = *introduce* |
| `LiquFunc_0(X)` | Likviduvaty `X` | `LiquFunc_0(defitsyt)` = *podolaty / usunuty* | `LiquFunc_0(debt)` = *clear / erase* |

---

## 3. Semantychno invariantne perefrazuvannya ta antykantselyaryt

MTT dozvolyaye perepysuvaty frazy bez vykryvlennya faktiv i bez vtraty tochnosti za dopomohoyu **pravyl perefrazuvannya Melchuka**:

1. **Zhortannya rozshcheplenoho prysudka (`Oper_1 + S_0(V)` $\rightarrow$ `V`):**
   - Kantselyaryt: *«Komanda zdiysnyla provedennya audytu systemy»* (`Oper_1` + podviyna nominalizatsiya `S_0`).
   - Ochyshcheno cherez MTT: *«Komanda proaudiyuvala systemu»* (abo *«provela audyt systemy»* z tochnym `Oper_1`).
2. **Konversyvna perestanovka (`Conv_{21}`) dlya koheziyi Vilyamsa (Stare $\rightarrow$ Nove):**
   - Yakshcho poperednye rechennya zakinchylosya temoyu «mihratsiya», a nastupne pochynayetsya z novoho aktora, zastosuyte konversyv: *«Pomylka konfihuratsiyi zablokuvala mihratsiyu»* $\rightarrow$ *«Mihratsiya zupynylasya cherez pomylku konfihuratsiyi»* (zberezhennya invarianta `SemR`, pokrashchennya potoku *Old $\rightarrow$ New*).
3. **Anty-AI-klishe filtr dlya `Magn`:**
   - LLM skhylni zaminyuvaty tochnu `Magn(X)` universalnymy «plastykovymy» pidsylyuvachamy (*«krytychno vazhlyvyy»*, *«hlybokyy»*, *«masshtabnyy»*, *«robust»*, *«comprehensive»*).
   - Pravylo MTT: shukayte idiomatychnu, vuzku `Magn` dlya konkretnoho imennyka — abo vydalyayte pidsylyuvach i zaminyuyte yoho vymiryuvanym chyslom.

---

## Dzherela

- Mel'čuk, Igor. *Semantics: From Meaning to Text* (John Benjamins, Vols. 1–3, 2012–2015) — [John Benjamins catalog](https://benjamins.com/catalog/slcs.135).
- Mel'čuk, Igor. *Dependency Syntax: Theory and Practice* (SUNY Press, 1988) — [OLST Université de Montréal — Meaning-Text Theory](https://olst.ling.umontreal.ca/index.php/en/meaning-text-theory/).
- Kahane, Sylvain. "The Meaning-Text Theory" (Dependency and Valency Handbook, De Gruyter) — [HAL Open Science archive](https://hal.science/hal-00143284).
