---
type: Workflow
title: "Konveyer parlamentskykh debativ, kreatyvnoho storitelinhu y 9-rushiynoho holosuvannya"
description: "P'yatyetapnyy konveyer domain:eloquence dlya masshtabnoho onovlennya seriyi publikatsiy: pause-effect skelety, Agudeza y McKee/Snyder dramaturhiya, slipi Vestminsterski debaty tqr-enterprise, determinovane 9-rushiyne holosuvannya ta 1:1 synkhronizatsiya ilyustratsiy."
tags: [eloquence, workflow, parliament, ideation, agudeza, mckee, rostra, quipu, qloom, okf, ccm]
status: stable
generated: { by: "agent:antigravity", at: "2026-12-21T15:56:00Z" }
verified: []
stale_after: "2027-06-21"
ccm_layer: domain
tqr_version: "2027.01.07"
---

# Konveyer parlamentskykh debativ i kreatyvnoho storitelinhu (`domain:eloquence`)

**Stryzhen:** Koly seriya statey vtrachaye zhyvyy rytm, povtoryuye metafory abo rozkhodytsya z ilyustratsiyamy, odynychnyy linter tsoho ne bachyt. Tsey 5-etapnyy konveyer ob'yednuye `domain:ideation`, Vestminstersku palatu `tqr-enterprise` i determinovanyy **9-rushiynyy krusibl (`domain:decision_making`)**.

> **Pidtverdzhenyy etalon:** Zastosovano do 35 neopublikovanykh statey Medium (`medium-03..37`, 19 odnotemnykh flagship-monohrafiy) — odnoholosne rishennya **3–0 AYE**, `35/35 == 100.0/100` na `eloquence audit`, `18` onovlenykh dennykh obkladynok i kryptohrafichno zaplombovani pakety [`.qloom` / `.quipu`](../references/parliament_medium_35_crucible/README.md).

---

## 1. Skhema 5-etapnoho konveyera

```mermaid
flowchart TD
    S1["1. Skelety seriyi (pause-effect) + Stsenariyi S1–S3 (Agudeza · McKee · Snyder · Trade-Off Synthesis)"]
    S2["2. Slipi Vestminsterski debaty (tqr-enterprise: Gov / Opp / Cross / Speaker)"]
    S3["3. 9-rushiyne holosuvannya (taxis · roster · rostra · rationale · decide · qloom · quipu)"]
    S4["4. Paralelne onovlennya tekstiv i 1:1 synkhronizatsiya ilyustratsiy (W_i ∩ W_j = ∅)"]
    S5["5. Nezalezhnyy QA (author != verifier) + Skleyka trekera ta plomba QUIPU"]
    S1 --> S2 --> S3 --> S4 --> S5
```

---

## 2. Pokrokovi etapy ta kontrakty

### Etap 1 — Flotnyy renthen i stsenariyi `domain:ideation` (`faction-gov`)
1. Prozhenit **`pause-effect`** po vsiy seriyi, shchob vymiryaty *burstiness* kozhnoho tekstu, zachyny, seredni povoroty, finalni obrazy y alt-teksty zobrazhen.
2. Zastosuyte standarty `domain:ideation`:
   - **McKee:** povorot tsinnisnoho zaryadu (`- → +` abo `+ → -`), *Gap Rule* (ochikuvannya proty realnoho sprotyvu systemy) i *Controlling Idea*.
   - **Gracián (*Agudeza*):** 4 tekhniky — *Correspondencia*, *Paradoja*, *Ponderación*, *Proporción*.
   - **Snyder:** dzerkalnyy *Final Image* (inversiya vstupnoho obrazu) ta strukturne rozdilennya superechnosti zamist siroho kompromisu.
3. Sformuyte 3 konkuruyuchi stsenariyi (`S1` lehka pravka, `S2` prozayichna parabola *Agudeza*, `S3` inversiya McKee + synkhronna zmina obkladynky/skhem).

### Etap 2 — Slipe pershe chytannya ta perekhresni POIs (Vestminsterska palata)
Usi 3 fraktsiyi pratsyuyut bez vzayemnoho yakorinnya (*Sunstein Blind First Reading*), potim prokhodyat raund odnofaktnykh zapytan (*Pozner–Dodd POIs*) i holosuyut batohom (*Whip Vote*):

| Fraktsiya | Predstavnytski roli `tqr-enterprise` | Zona kontrolyu |
| :--- | :--- | :--- |
| **Government (`faction-gov`)** | `corp-cco-creative-director`, `corp-chief-inventor`, `corp-ideation-designer` | Syla metafor, povorot McKee, vyrivnyuvannya rytmu (*burstiness*) |
| **Opposition & Upper House (`faction-opp`)** | `corp-vp-qa-reliability` (`READ_ONLY`), `editorial_corpus-logician`, `editorial_corpus-factchecker`, `corp-ciso-security` | Zaborona nepidkriplenykh absolyutiv, tochnist CLI-dokaziv, OPSEC, zbih alt-tekstiv |
| **Crossbench (`faction-cross`)** | `corp-cpo-product`, `corp-cmo-growth`, `corp-org-psychologist`, `corp-trade-union-rep` | Radist chytannya, teplota, riznomanitnist zachyniv, vidsutnist kohnityvnoyi vtomy |
| **Speaker (`speaker-arbiter`)** | `corp-ceo-chief-of-staff`, `dialectical-arbiter`, `corp-executive-secretary` | Protokol POIs, 9-rushiyne holosuvannya, Hansard i vypusk JSON-dyrektyv |

### Etap 3 — Determinovanyy 9-rushiynyy krusibl (`domain:decision_making`)
1. **`pause-effect`:** veryfikatsiya metryk rytmu po vsiy seriyi (`burstiness` i shchilnist pauz).
2. **`taxis`:** liniynyy minimaks **Rezaei BWM** dlya zvazhuvannya kryteriyiv (`factual_proof_integrity`, `opsec_and_eloquence_safety`, `story_turn`, `visual_text_coupling`, `reader_joy_warmth`, `agudeza_originality`) ta pakuvannya neperetynnykh khvyl.
3. **`roster-engine`:** arbitrazh dverey ryzyku (`TWO_WAY_DOOR` proty `ONE_WAY_DOOR`), zapobizhnyk rozduttya i perevirka vidsutnosti koliziy.
4. **`rostra`:** hraf arhumentatsiyi **Dung AF** (*grounded extension*), filtr sofizmiv i perevirka vidsutnosti pidleslyvosti.
5. **`rationale-engine`:** 5-sharove obgruntuvannya (`L1–L5`) ta analiz chutlyvosti vah **MCDA `±15%`** (perevirka stiykosti peremozhtsya).
6. **`tqr-decide parliament`:** protokoly `--preset ideation` i `--preset eloquence` (Condorcet, Borda, Quadratic Voting, indeksy Shapley–Shubik ta Banzhaf, CVaR/Conformal zaslona).
7. **`eloquence-engine`:** podviynoreyestrova perevirka Hansardu (mashynna shyna `ASD-STE100` okremo vid lyudskoho pidsumku).
8. **`siglum`:** validatsiya OKF v0.3 (`verified: []`, `I204`, `E301`).
9. **`qloom` (`QLOOM/2.0`) i `quipu` (`QUIPU/2.1`):** kryptohrafichne plombuvannya stanu debativ (`10/10` zakoniv) i tablychnoho reyestru holosuvannya (`12/12` `QLAW_01..12`).

---

## 3. Flotni vorota antymonotonnosti ta pravdyvosti (`M1–M3`, `A1–A6`)

1. **Limit sliv-shtampiv na starti:** slova rodyny `quiet/quietly/quietest` u pershykh 10 neporozhnikh ryadkakh dopuskayutsya ne chastishe nizh u `<= 4` stattyakh usiyeyi seriyi.
2. **Vizualna riznomanitnist:** ne peretvoryuyte seriyu na odnu temnu «latunnu maysternyu»; cherhuyte denni syuzhetni obkladynky (*nautical chartroom*, *terracotta kitchen*, *harbor tugboats*, *botanical maze*, *Kyiv cafe*) z obsydianovym kanonom.
3. **Samodostatniy kholodnyy vkhid:** zaboroneno kopiyuvaty pidzaholovok u pershyy ryadok abo pochynaty z perekazu poperednoyi chastyny; kozhna stattya pratsyuye dlya novoho chytacha z poshuku.
4. **Nul nepidkriplenykh absolyutiv:** vyluchayte `guarantees`, `eliminates`, `proves`, `never fails`, `100% safe` bez tochnykh mezh i zaminyuyte vymiryanymy umovamy.
5. **Chesni mezhi ta chysta navihatsiya:** kozhna stattya mistyt styslyy rozdil **`When NOT to Use` (`<= 45` sliv)**; u `Series Trail` zaboroneni syri nazvy `.md`-fayliv.
6. **OPSEC-filtr:** pereviryayte y teksty, i SVG na vidsutnist sluzhbovykh tokeniv (`tqr`, `convergence_engine`, `mempalace`, `antigravity`, `ideation_core-architect`, email-adres, `localhost`, `http://`).

---

## 4. Osnovni komandy zapusku

```bash
# Parlamentskyy rozrakhunok (ideation / eloquence) iz mostamy roster/rostra/enterprise/eloquence:
tqr-decide parliament --topic "<tema>" --preset ideation --door TWO_WAY_DOOR --emit-bridges --json

# Perevirka kryptohrafichnoyi plomby QUIPU/2.1 ta reyestru holosuvannya:
tqr quipu verify --file ${TQR_PACKS_ROOT}/eloquence/references/parliament_medium_35_crucible/story_voting_ledger.quipu --json

# Audyt kozhnoyi onovlenoyi statti cherez Rust-yadro eloquence-engine:
${HOME}/.local/bin/tqr eloquence audit --language en --target article --json --file <shlyakh_do_statti>
```
