---
type: Reference
title: "Bilingual Anti-AI-Slop & Kantselearyt Replacement Matrix (EN / UK / RU)"
description: "22-class AI-writing and bureaucratic-jargon failure taxonomy paired with a 65-entry English, Ukrainian, and Russian replacement table."
tags: [tqr, eloquence, anti-ai-slop, kantselearyt, uk, en, ru, editing]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T22:43:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T22:43:00Z" }
stale_after: "2027-05-29"
ccm_layer: reference
tqr_version: "2026.11.29"
---

# Bilingual Anti-AI-Slop & *Kantselyaryt* Matrix (EN / UK / RU)

This reference defines the **22 failure classes** enforced by [`human_prose_linter.py`](../../../domains/eloquence/scripts/human_prose_linter.py) and provides **65 concrete replacements** across English, Ukrainian, and Russian.

---

## Part 1: The 22 Failure Classes (`FAILURE_CLASS_CATALOG`)

| # | `rule_id` | Category | Detection Signal / Threshold |
| :--- | :--- | :--- | :--- |
| 1 | `contrastive_reversal_pivot` | `ai_slop` | `It's not X, it's Y`, `Not just X, but Y`, `Tse ne prosto X, tse Y`, `Eto ne prosto X, a Y` |
| 2 | `em_dash_overuse` | `ai_slop` | More than `2` em-dashes (`—`) per `150` words |
| 3 | `rlhf_throat_clearing` | `ai_slop` | `Certainly!`, `Let's dive in`, `In today's fast-paced`, `U suchasnomu shvydkoplynnomu sviti`, `Varto zaznachyty, shcho` |
| 4 | `significance_inflation` | `ai_slop` | `testament to`, `pivotal`, `indelible mark`, `vidihraye klyuchovu rol`, `bezpretsedentnyy` |
| 5 | `copula_avoidance` | `kantselearyt` | `serves as`, `stands as`, `acts as`, `vystupaye yak`, `sluhuye yak`, `vystupaet v kachestve` |
| 6 | `banned_ai_buzzwords` | `ai_slop` | `delve`, `tapestry`, `seamless`, `leverage`, `foster`, `unleash`, `landscape`, `underscores`, `zanurytysya`, `hobelen`, `bezshovnyy`, `rozkryty potentsial` |
| 7 | `uk_kantselearyt_calques` | `kantselearyt` | `pryymaty uchast`, `na protyazi`, `yavlyayetsya`, `zdiysnyuvaty vykonannya`, `po krayniy miri`, `danyy pidkhid`, `v zv'yazku z tym`, `na rakhunok tsoho` |
| 8 | `uk_active_participles` | `kantselearyt` | Active participles `-uyuchyy/-yuyuchyy/-ayuchyy/-yayuchyy` (`diyuchyy`, `isnuyuchyy`, `pratsyuyuchyy`, `zrostayuchyy`, `keruyuchyy`) |
| 9 | `monotone_sentence_cadence` | `ai_slop` | Sentence length standard deviation `sigma < 2.8` across `>= 5` sentences |
| 10 | `false_urgency_or_hype` | `ai_slop` | `game-changer`, `revolutionary`, `groundbreaking`, `cutting-edge`, `revolyutsiynyy`, `proryvnyy` |
| 11 | `sycophantic_opening_closing` | `ai_slop` | `I hope this helps`, `Feel free to ask`, `Happy to help`, `Spodivayusya, tse dopomozhe`, `Nadeyus, eto pomozhet` |
| 12 | `vague_attribution` | `ai_slop` | `experts say`, `studies show`, `many believe`, `eksperty zaznachayut`, `doslidzhennya pokazuyut` |
| 13 | `rule_of_three_padding` | `ai_slop` | `fast, scalable, and reliable`, `speed, accuracy, and efficiency`, `shvydkist, tochnist i nadiynist` |
| 14 | `superficial_ing_participle` | `ai_slop` | `, highlighting the`, `, underscoring the`, `, pidkreslyuyuchy vazhlyvist`, `, zabezpechuyuchy vysoku` |
| 15 | `zombie_nominalizations` | `kantselearyt` | `the implementation of`, `the utilization of`, `zdiysnennya realizatsiyi`, `zabezpechennya funktsionuvannya` |
| 16 | `hedging_and_filler` | `ai_slop` | `it is important to note`, `needless to say`, `slid zauvazhyty, shcho`, `neobkhidno pidkreslyty, shcho` |
| 17 | `passive_voice_chain` | `kantselearyt` | `was conducted by`, `bulo zdiysneno`, `bulo provedeno`, `bulo pryynyato rishennya`, `bylo osushchestvleno` |
| 18 | `preposition_stacking` | `kantselearyt` | `for the purpose of`, `z metoyu zabezpechennya`, `u ramkakh realizatsiyi`, `v tselyakh obespechenyya` |
| 19 | `emoji_and_markdown_decoration` | `ai_slop` | `>= 2` decorative emoji markers (`🚀`, `✨`, `💡`, `🔥`, `🎯`, `✅`) in prose |
| 20 | `bold_lead_in_bullets` | `ai_slop` | `>= 3` formulaic `**Bold Label:**` bullets in sequence |
| 21 | `generic_conclusion_wrapup` | `ai_slop` | `In conclusion,`, `To summarize,`, `Ultimately,`, `Pidsumovuyuchy,`, `Na zavershennya,`, `V zaklyuchenye,` |
| 22 | `placeholder_slop` | `ai_slop` | Generic placeholders (`foo`, `bar`, `baz`, `qux`, `MyClass`, `lorem ipsum`) |

---

## Part 2: 65-Entry Bilingual Replacement Table (EN / UK / RU)

### A. English AI-Slop & Nominalization Replacements (1–22)

| # | Slop / Jargon | Living Human Replacement |
| :---: | :--- | :--- |
| 1 | `Certainly! Let's dive in.` | *(Delete; start with the concrete fact or friction.)* |
| 2 | `In today's fast-paced digital landscape` | *(Delete; name the specific year, system, or constraint.)* |
| 3 | `It's not just X, it's Y` | `Y` *(state what it actually is directly)* |
| 4 | `delve into` | `examine`, `inspect`, `read`, `trace` |
| 5 | `rich tapestry of` | `mix of`, `history of`, *(or name the actual parts)* |
| 6 | `seamless integration` | `direct connection`, `zero-step sync`, `works without extra config` |
| 7 | `leverage` (verb) | `use`, `apply`, `rely on` |
| 8 | `foster innovation` | `encourage new ideas`, `let teams test prototypes` |
| 9 | `unleash the potential` | `speed up`, `unlock`, *(or state the measured gain)* |
| 10 | `serves as a testament to` | `proves`, `shows` |
| 11 | `stands as a pivotal milestone` | `changed how we`, `marked the shift to` |
| 12 | `leaves an indelible mark` | `shaped`, `altered`, `lasted` |
| 13 | `underscores the importance of` | `shows why X matters` |
| 14 | `the implementation of` | `implementing`, `building`, `rolling out` |
| 15 | `the utilization of` | `using` |
| 16 | `for the purpose of` | `to`, `for` |
| 17 | `it is important to note that` | *(Delete; state the fact directly.)* |
| 18 | `experts say` / `studies show` | *(Cite the named researcher, paper, or benchmark.)* |
| 19 | `fast, scalable, and reliable` | *(State the actual latency, throughput, and uptime.)* |
| 20 | `game-changer` / `revolutionary` | *(Describe what failed before and what works now.)* |
| 21 | `In conclusion, I hope this helps!` | *(Delete; end on the concrete next step or takeaway.)* |
| 22 | `highlighting the need for` | `which means we need` |

### B. Ukrainian *Kantselyaryt*, Calques & AI-Slop Replacements (23–48)

| # | *Kantselyaryt* / AI-Slop | Zhyva ukrayinska (Kurylo / Ponomariv / Antonenko-Davydovych) |
| :---: | :--- | :--- |
| 23 | `pryymaty uchast` | `braty uchast` |
| 24 | `na protyazi roku / dnya` | `protyahom roku / dnya`, `uprodovzh` |
| 25 | `yavlyayetsya` | `ye`, `stanovyt`, *(abo tyre)* |
| 26 | `danyy pidkhid / danyy fayl` | `tsey pidkhid`, `tsey fayl`, `takyy pidkhid` |
| 27 | `po krayniy miri` | `prynaymni`, `shchonaymenshe` |
| 28 | `v zv'yazku z tym, shcho` | `oskilky`, `bo`, `cherez te, shcho` |
| 29 | `na rakhunok tsoho` | `shchodo tsoho`, `pro tse` |
| 30 | `bilsh detalnishe` | `dokladnishe`, `detalnishe` |
| 31 | `samyy krashchyy / samyy holovnyy` | `naykrashchyy`, `nayholovnishyy` |
| 32 | `zdiysnyuvaty vykonannya` | `vykonuvaty` |
| 33 | `z metoyu zabezpechennya` | `shchob zabezpechyty`, `dlya` |
| 34 | `u ramkakh realizatsiyi` | `pid chas`, `u mezhakh` |
| 35 | `diyuchyy zakon / diyucha systema` | `chynnyy zakon`, `robocha systema`, `systema, shcho pratsyuye` |
| 36 | `isnuyuchyy pidkhid` | `nayavnyy pidkhid`, `teperishniy pidkhid` |
| 37 | `pratsyuyuchyy kod` | `spravnyy kod`, `kod, shcho pratsyuye` |
| 38 | `zrostayuchyy popyt` | `shchodali bilshyy popyt`, `popyt, shcho zrostaye` |
| 39 | `keruyuchyy orhan` | `kerivnyy orhan`, `orhan upravlinnya` |
| 40 | `bulo pryynyato rishennya` | `vyrishyly`, `ukhvalyly rishennya` |
| 41 | `U suchasnomu shvydkoplynnomu sviti` | *(Vydalyty; pochaty z konkretnoyi podiyi chy zadachi.)* |
| 42 | `Varto zaznachyty, shcho` | *(Vydalyty; napysaty samu dumku pryamo.)* |
| 43 | `vidihraye klyuchovu rol` | `vyznachaye`, `trymaye na sobi`, `ye holovnym u` |
| 44 | `vystupaye yak` / `sluhuye yak` | `ye`, `pratsyuye yak` |
| 45 | `Tse ne prosto X, tse Y` | `Tse Y` *(pryame tverdzhennya bez manipulyatyvnoyi inversiyi)* |
| 46 | `Davayte zanurymosya u` | `Rozhlyanmo`, `Podyvimosya na` |
| 47 | `bezshovnyy` / `hobelen` | `tsilisnyy`, `plavnyy`, `perepletennya` |
| 48 | `Spodivayusya, tse dopomozhe!` | *(Vydalyty; zavershyty konkretnym pidsumkom.)* |

### C. Russian *Kantselyaryt* & AI-Slop Replacements (49–65)

| # | *Kantselyaryt* / AI-Slop | Zhyvoy russkyy yazyk (Hal / Chukovskyy) |
| :---: | :--- | :--- |
| 49 | `V sovremennom bystro menyayushchemsya myre` | *(Udalyt; nachat s konkretnoho fakta.)* |
| 50 | `Stoyt otmetyt, chto` | *(Udalyt; sformulyrovat mysl napryamuyu.)* |
| 51 | `Eto ne prosto X, a Y` | `Eto Y` |
| 52 | `vystupaet v kachestve` | `sluzhyt`, `yavlyaetsya`, *(yly tyre)* |
| 53 | `yhraet klyuchevuyu rol` | `opredelyaet`, `reshaet`, `hlavnoe zdes —` |
| 54 | `osushchestvlenye realyzatsyy` | `vnedrenye`, `vypolnenye` |
| 55 | `obespechenye funktsyonyrovanyya` | `podderzhka raboty` |
| 56 | `bylo prynyato reshenye` | `reshyly` |
| 57 | `bylo osushchestvleno` | `sdelaly`, `provely`, `vypolnyly` |
| 58 | `v tselyakh obespechenyya` | `chtoby obespechyt`, `dlya` |
| 59 | `v ramkakh realyzatsyy` | `v khode`, `pry vypolnenyy` |
| 60 | `pohruzytsya v` | `razobrat`, `yzuchyt`, `posmotret na` |
| 61 | `besshovnyy` | `hladkyy`, `pryamoy`, `bez stykov` |
| 62 | `raskryt potentsyal` | `uskoryt`, `uluchshyt`, *(nazvat yzmerymyy effekt)* |
| 63 | `eksperty otmechayut` | *(Nazvat konkretnoho avtora yly yssledovanye.)* |
| 64 | `podvodya ytoh, mozhno skazat` | *(Udalyt; zakonchyt konkretnym vyvodom.)* |
| 65 | `Nadeyus, eto pomozhet!` | *(Udalyt.)* |
