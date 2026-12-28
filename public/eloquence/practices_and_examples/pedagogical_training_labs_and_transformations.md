---
type: Runbook
title: "Pedagogical Training Labs & Bilingual Transformations (UK & EN)"
description: "10 bilingual Before->Diagnosis->After training labs covering results/conclusions reframing, anti-slop cleanup, Ukrainian euphony/calque repair, and audience switching with deterministic CLI audits."
tags: [eloquence, training-labs, bilingual, anti-slop, euphony, runbook, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T22:57:30Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T22:57:30Z" }
stale_after: "2027-05-29"
ccm_layer: domain
tqr_version: "2026.11.29"
---

# Pedagogical Training Labs & Bilingual Transformations (`UK` & `EN`)

**Spine:** Every lab below pairs a realistic flawed draft (**Before**), a rule-backed **Diagnosis** tied to `M-01..M-14` and `CAT-01..CAT-12`, a crisp human **After** rewrite, and an exact CLI audit command.

---

## 0. Deterministic Audit CLI Reference

Run these commands after any lab rewrite to verify prose quality, target constraints, and zero AI slop:

```bash
# Unified TQR Eloquence Audit (Gate 0 + Publishing Craft + Target + Human Prose)
tqr eloquence audit --target article --language auto --file path/to/draft.md

# Eloquence Engine Audit (Worldview + Editing + Logic + Target Matrix)
eloquence-engine audit --target article --mode edit --language auto --file path/to/draft.md

# Direct Python module equivalents in this workspace
python3 ${TQR_PACKS_ROOT}/eloquence/scripts/eloquence_knowledge_engine.py audit-draft --target article --mode edit --file path/to/draft.md
python3 ${TQR_PACKS_ROOT}/eloquence/scripts/human_prose_linter.py --file path/to/draft.md
```

---

## 1. Ten Bilingual Instructional Labs

### Lab 01 (`EN`): Results -> Conclusions Reframing (`research` / `rfc_adr_memo`)
- **Focus:** Turning raw chronological metrics into a falsifiable engineering conclusion (`M-12` Minto Pyramid, `M-07` Alley Assertion).
- **Before:**
  > *"We ran 40 load tests over two weeks on the Redis cluster and observed p99 latency dropping from 180 ms to 42 ms after enabling pipelining, while CPU utilization stayed at 31%. We also noticed zero timeouts during the Tuesday peak."*
- **Diagnosis:** Lists *what we did* chronologically instead of *what the evidence proves* (`M-12` failure). Forces the reader to infer the decision.
- **After:**
  > *"Redis pipelining cuts p99 latency by 77% (180 ms -> 42 ms) with zero peak-hour timeouts at 31% CPU. Enable pipelining in production before adding any new cache shards."*
- **Verify:**
  ```bash
  tqr eloquence audit --target rfc_adr_memo --language en --file lab01_after.md
  eloquence-engine audit --target rfc_adr_memo --mode edit --language en --file lab01_after.md
  ```

---

### Lab 02 (`UK`): Peretvorennya rezultativ na vysnovok (`article` / `email`)
- **Focus:** Zamina zvitu pro protses na chitkyy vysnovok dlya kerivnyka (`M-12` Minto BLUF, `M-08` Williams Topic-Stress).
- **Before:**
  > *"Protyahom ostannoho misyatsya nasha komanda provela 12 interv'yu z korystuvachamy, proanalizuvala 400 tiketiv pidtrymky ta vyyavyla, shcho 68% zvernen stosuyutsya nezrozumiloho kroku veryfikatsiyi na druhomu ekrani."*
- **Diagnosis:** Pochynaye z kalendarya (*«Protyahom ostannoho misyatsya...»*), khovayuchy holovnyy fakt u khvosti rechennya.
- **After:**
  > *"Dvi tretyny zvernen u pidtrymku (68% iz 400 tiketiv) sprychynyaye odyn nezrozumilyy krok veryfikatsiyi na druhomu ekrani. Yakshcho sprostyty same yoho, my znimemo osnovne navantazhennya z operatoriv bez naymu novykh lyudey."*
- **Verify:**
  ```bash
  tqr eloquence audit --target email --language uk --file lab02_after.md
  eloquence-engine audit --target email --mode edit --language uk --file lab02_after.md
  ```

---

### Lab 03 (`EN`): Anti-Slop Cleanup — Contrastive Pivot & RLHF Throat-Clearing (`social_media_post`)
- **Focus:** Removing `contrastive_reversal_pivot`, `rlhf_throat_clearing`, and `significance_inflation` (`CAT-12`, `M-01`, `M-09`).
- **Before:**
  > *"In today's fast-paced digital landscape, observability is not just about collecting logs—it's about unlocking actionable insights! This paradigm shift plays a pivotal role in empowering teams to dive in and build resilient systems."*
- **Diagnosis:** Triggers 4 AI-slop rules at once: RLHF opener (*"In today's fast-paced..."*), *"not just X—it's Y"* contrastive pivot, *"pivotal role"* inflation, and *"dive in"* cliché. Zero concrete friction.
- **After:**
  > *"At 3:14 a.m., 40 gigabytes of JSON logs won't tell you why checkout stalled. One trace ID linking the payment retry to a locked Postgres row will. Collect less noise; keep the causal link."*
- **Verify:**
  ```bash
  tqr eloquence audit --target social_media_post --language en --file lab03_after.md
  eloquence-engine audit --target social_media_post --mode edit --language en --file lab03_after.md
  ```

---

### Lab 04 (`UK`): Anty-AI-shtampy — inflyatsiya znachushchosti ta perebir tyre (`article`)
- **Focus:** Prybyrannya «plastykovykh» klishe, nadmirnykh tyre (`em_dash_overuse`) ta porozhnikh obitsyanok (`CAT-12`, `M-09`).
- **Before:**
  > *"U suchasnomu shvydkoplynnomu sviti shtuchnyy intelekt vidihraye klyuchovu rol u transformatsiyi komunikatsiy — tse ne prosto instrument, tse spravzhnya revolyutsiya, yaka vidkryvaye bezpretsedentni horyzonty dlya kozhnoho z nas!"*
- **Diagnosis:** Klasychnyy «AI-sup»: kalka *"U suchasnomu shvydkoplynnomu sviti"*, inflyatsiya *"vidihraye klyuchovu rol"* i *"bezpretsedentni horyzonty"*, shablonnyy rozvorot *"tse ne prosto X, tse Y"*.
- **After:**
  > *"Avtomatychnyy henerator lystiv ekonomyt desyat khvylyn na rutyni, ale myttyevo vydaye sebe v pershomu zh abzatsi falshyvym zakhoplennyam. Zhyvyy tekst pochynayetsya tam, de avtor navazhuyetsya nazvaty konkretnu tsinu pomylky."*
- **Verify:**
  ```bash
  tqr eloquence audit --target article --language uk --file lab04_after.md
  eloquence-engine audit --target article --mode edit --language uk --file lab04_after.md
  ```

---

### Lab 05 (`UK`): Ukrayinska mylozvuchnist ta remont kalok (`speech` / `article`)
- **Focus:** Cherhuvannya **`u/v`**, **`i/y/ta`**, **`z/iz/zi`**, zamina aktyvnykh diyeprykmetnykiv na `-uchyy/-yuchyy`, vidnovlennya vnutrishnoyi formy slova za Potebneyu (`M-14`).
- **Before:**
  > *"Pratsyuyucha v Lvovi komanda pryynyala uchast u konferentsiyi i obhovoryla isnuyuchu problemu po vidnoshennyu do finalizatsiyi dokumentu z zhurnalistamy."*
- **Diagnosis:** Porushennya mylozvuchnosti (*"v Lvovi"* -> *"u Lvovi"*), aktyvni diyeprykmetnyky-kalky (*"pratsyuyucha"*, *"isnuyuchu"*), kalky (*"pryynyala uchast"*, *"po vidnoshennyu do"*, *"finalizatsiyi"*), styk *"z zhurnalistamy"* ta ziyannya *"i obhovoryla"*.
- **After:**
  > *"Komanda, yaka pratsyuye u Lvovi, vzyala uchast u konferentsiyi y obhovoryla iz zhurnalistamy nayavnu problemu, shchob dovesty dokument do ladu."*
- **Verify:**
  ```bash
  tqr eloquence audit --target article --language uk --file lab05_after.md
  eloquence-engine audit --target article --mode proofread --language uk --file lab05_after.md
  ```

---

### Lab 06 (`UK`): Khirurhiya kantselyarytu ta lantsyuzhkiv rodovoho vidminka (`email` / `rfc_adr_memo`)
- **Focus:** Zamina viddiyeslivnykh imennykiv na `-nnya` ta pleonazmiv na dynamichni diyeslova (`M-14`, `M-08`).
- **Before:**
  > *"Z metoyu pidvyshchennya efektyvnosti vykorystannya resursiv ta zdiysnennya monitorynhu vykonannya zavdan na protyazi roku bulo pryynyato rishennya shchodo vprovadzhennya novoho mekhanizmu."*
- **Diagnosis:** Mertvyy kantselyaryt (*"Z metoyu pidvyshchennya efektyvnosti vykorystannya..."*), kalka *"na protyazi roku"* (zamist *"protyahom roku"*), rozduti nominalizatsiyi (*"zdiysnennya monitorynhu"*).
- **After:**
  > *"Shchob komanda vytrachala menshe chasu na zvitnist i bachyla vuzki mistsya shchodnya, my zapustyly yedynu doshku kontrolyu na ves rik."*
- **Verify:**
  ```bash
  tqr eloquence audit --target email --language uk --file lab06_after.md
  eloquence-engine audit --target email --mode edit --language uk --file lab06_after.md
  ```

---

### Lab 07 (`EN`): Audience Switching — Deep Systems RFC -> Executive 1-Page Memo (`rfc_adr_memo` -> `email`)
- **Focus:** Translating low-level architectural mechanics into capital, risk, and timeline trade-offs (`M-12` SCQA + `M-02` *Qualitas*).
- **Before (RFC Excerpt for Engineers):**
  > *"We propose migrating the ingestion worker from synchronous psycopg2 connections to an asyncpg pool with a bounded queue of 512 slots and exponential backoff on SerializationFailure (SQLSTATE 40001)."*
- **Diagnosis:** Accurate for backend reviewers, but opaque to a VP deciding budget and launch risk—misses the enterprise *Complication* and *Answer*.
- **After (Executive 1-Page Memo):**
  > *"Our ingestion pipeline drops 1.4% of peak orders because database connections stall under retry storms. Switching to an async connection pool eliminates those drops in two engineering weeks with zero new hardware spend. Approve the 10-day sprint to protect Q4 checkout revenue."*
- **Verify:**
  ```bash
  tqr eloquence audit --target email --language en --file lab07_after.md
  eloquence-engine audit --target email --mode edit --language en --file lab07_after.md
  ```

---

### Lab 08 (`UK`): Peremykannya audytoriyi — naukova teza IMRaD -> TED mikroistoriya (`research` -> `social_media_post`)
- **Focus:** Pereklad sukhoho naukovoho rezultatu na zhyvu stsenu z naskriznoyu dumkoyu (`M-01` TED Throughline, `M-09` Burstiness).
- **Before (IMRaD Abstract):**
  > *"Vybirka z 1 200 tekstiv prodemonstruvala statystychno znachushche znyzhennya kohnityvnoho navantazhennya (p < 0,01) pry skorochenni serednoyi dovzhyny rechennya z 26 do 14 sliv."*
- **Diagnosis:** Idealno dlya naukovoho zhurnalu, ale zanadto abstraktno dlya shyrokoho chytacha u strichtsi novyn.
- **After (`social_media_post`, 600–1150 symvoliv):**
  > *"Koly rechennya tyahnetsya na dvadtsyat shist sliv, chytach hubyt pochatok dumky shche do komy. My pereviryly tse na tysyachi dvisti realnykh tekstiv: shchoyno serednya dovzhyna padaye do chotyrnadtsyaty sliv, mozok perestaye spotykatysya. Korotke rechennya — tse ne bidnist movy, a povaha do chuzhoyi uvahy."*
- **Verify:**
  ```bash
  tqr eloquence audit --target social_media_post --language uk --file lab08_after.md
  eloquence-engine audit --target social_media_post --mode edit --language uk --file lab08_after.md
  ```

---

### Lab 09 (`EN`): Hostile Slack Escalation -> Voss Tactical Empathy + Gricean Clarity (`slack_messengers`)
- **Focus:** Defusing blame using an Accusation Audit, Labeling, and a Calibrated *"How/What"* question (`M-03`, `M-05`).
- **Before:**
  > *"Why did your team merge the schema change without telling us? You broke staging again and now we're blocked for the whole afternoon!"*
- **Diagnosis:** *"Why"* triggers instant defensiveness; public shaming destroys psychological safety and delays the actual fix.
- **After:**
  > *"It looks like the schema merge landed while our migration branch was still in flight, so staging is currently failing healthchecks. I know your team is racing the Friday cutoff—what is the fastest way for us to roll back or align the migration order in the next 15 minutes?"*
- **Verify:**
  ```bash
  tqr eloquence audit --target slack_messengers --language en --file lab09_after.md
  eloquence-engine audit --target slack_messengers --mode edit --language en --file lab09_after.md
  ```

---

### Lab 10 (`UK` & `EN`): Bureaucratic Runbook -> ASD-STE100 Imperative Steps (`docs_runbook`)
- **Focus:** Removing passive conditionals, stacked nouns, and ambiguity under incident stress (`M-11` ASD-STE100).
- **Before:**
  > *"In the event that database replication lag threshold exceedance is observed by the on-call engineer, consideration should be given to the verification of primary-replica network connectivity prior to the execution of any failover procedures."*
- **Diagnosis:** 35-word passive sentence with stacked nouns (*"replication lag threshold exceedance"*)—dangerous during a 3 a.m. outage.
- **After (`EN` & `UK`):**
  > **EN:**
  > 1. Check replication lag (`SELECT now() - pg_last_xact_replay_timestamp();`).
  > 2. Verify network reachability from primary to replica (`pg_isready -h replica-01`).
  > 3. Run failover only if lag exceeds `30 s` and network is healthy.
  >
  > **UK:**
  > 1. Perevirte zatrymku replikatsiyi (`SELECT now() - pg_last_xact_replay_timestamp();`).
  > 2. Perekonaytesya, shcho osnovnyy vuzol bachyt repliku (`pg_isready -h replica-01`).
  > 3. Zapuskayte peremykannya lyshe todi, koly zatrymka perevyshchuye `30 s`, a merezha spravna.
- **Verify:**
  ```bash
  tqr eloquence audit --target docs_runbook --language en --file lab10_after_en.md
  eloquence-engine audit --target docs_runbook --mode proofread --language uk --file lab10_after_uk.md
  ```

---

## When NOT to Use

Do **not** run human cadence rewrites or anti-slop paraphrases on:
- **Machine-only wire formats** (JSON, YAML, Protobuf, SQL DDL, OpenAPI schemas, raw log streams).
- **Immutable legal quotes or statutory citations** where exact wording is legally binding.

---

## References

- [methodologies_methods_and_practices_catalog.md](methodologies_methods_and_practices_catalog.md)
- [live_pre2022_exemplars_compendium.md](live_pre2022_exemplars_compendium.md)
- [../editing/universal_editing_proofreading_and_review.md](../editing/universal_editing_proofreading_and_review.md)
- `../linguistics/ukrainian_linguistic_richness_and_euphony_rules.md`
