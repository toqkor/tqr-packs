---
type: Rule
title: "editorial_corpus Antipatterns, Stopwords & Gold Replacements"
description: "Empirical inventory of UNDESIRABLE_ANTIPATTERN, STOPWORD_FILLER, and RARE_ATYPICAL patterns with context-matched Gold replacements."
tags: [eloquence, encyclopedic_editorial_corpus, editorial_corpus, antipatterns, stopwords]
status: stable
generated: { by: "agent:rust-core-builder", at: "2026-12-09T22:05:00Z" }
ccm_layer: target-subsection
tqr_version: "2026.12.09"
---

# editorial_corpus Antipatterns, Stop-Words & Gold Replacements

**Registry Totals:** `48` `UNDESIRABLE_ANTIPATTERN`, `28` `STOPWORD_FILLER`, `117` `STOPWORD_FUNCTIONAL`, `602` `RARE_ATYPICAL`.

## 1. High-Priority Antipatterns (`UNDESIRABLE_ANTIPATTERN`)

| Pattern | Prio | Doc Freq | Gold Z | Category | Gold Replacement |
| :--- | :---: | ---: | ---: | :--- | :--- |
| `podviynyy probil` | `P0` | 6630 | -51.71 | `` | *(remove / rewrite)* |
| `proekt (zamist proyekt)` | `P0` | 621 | 2.27 | `` | *(remove / rewrite)* |
| `-uyuchyy/-ayuchyy aktyvnyy diyeprykmetnyk` | `P0` | 512 | -2.32 | `` | *(remove / rewrite)* |
| `m'yakyy perenos slova (defis+probil)` | `P0` | 470 | -9.65 | `` | *(remove / rewrite)* |
| `kafedra (yakshcho Afiny/efir/mif)` | `P0` | 267 | 4.64 | `` | *(remove / rewrite)* |
| `korotkyy defis zamist tyre u datakh` | `P0` | 219 | -2.14 | `` | *(remove / rewrite)* |
| `takym chynom` | `P0` | 198 | 1.38 | `` | *(remove / rewrite)* |
| `v ramkakh` | `P0` | 179 | 1.38 | `` | *(remove / rewrite)* |
| `pryami lapky "..."` | `P0` | 163 | -3.60 | `` | *(remove / rewrite)* |
| `isnuyuchyy (diyeprykmetnyk)` | `P1` | 142 | 0.89 | `` | *(remove / rewrite)* |
| `diyuchyy (diyeprykmetnyk)` | `P1` | 130 | -2.11 | `` | *(remove / rewrite)* |
| `svyashchennyk (odne n, zastarile)` | `P1` | 121 | 1.35 | `` | *(remove / rewrite)* |
| `yavlyayetsya` | `P1` | 116 | -0.84 | `` | *(remove / rewrite)* |
| `vidihraye klyuchovu rol` | `P1` | 102 | -3.06 | `` | *(remove / rewrite)* |
| `lehendarnyy` | `P1` | 88 | 0.10 | `` | *(remove / rewrite)* |
| `maty mistse` | `P1` | 57 | -0.20 | `` | *(remove / rewrite)* |
| `v suchasnomu sviti` | `P1` | 57 | 1.59 | `` | *(remove / rewrite)* |
| `pidvyshchennya efektyvnosti` | `P1` | 34 | -0.09 | `` | *(remove / rewrite)* |
| `v zalezhnosti vid` | `P1` | 29 | -1.84 | `` | *(remove / rewrite)* |
| `vidnosytsya do` | `P1` | 28 | -3.80 | `` | *(remove / rewrite)* |
| `neymovirnyy` | `P1` | 24 | 0.81 | `` | *(remove / rewrite)* |
| `bezumovno` | `P1` | 18 | 0.37 | `` | *(remove / rewrite)* |
| `spivpadaty` | `P1` | 16 | -1.42 | `` | *(remove / rewrite)* |
| `u vidpovidnosti do` | `P1` | 16 | 0.49 | `` | *(remove / rewrite)* |
| `veduchyy (diyeprykmetnyk)` | `P1` | 15 | -1.52 | `` | *(remove / rewrite)* |
| `ye nevid'yemnoyu chastynoyu` | `P1` | 15 | 0.25 | `` | *(remove / rewrite)* |
| `na zhal` | `P1` | 8 | -0.53 | `` | *(remove / rewrite)* |
| `z metoyu nedopushchennya` | `P1` | 8 | 0.43 | `` | *(remove / rewrite)* |
| `zdiysnyuvaty diyalnist` | `P1` | 7 | 0.40 | `` | *(remove / rewrite)* |
| `nadzvychayno vazhlyvyy` | `P1` | 6 | -0.83 | `` | *(remove / rewrite)* |

## 2. Empirical Filler & Functional Stop-Words

| Type | Sample Tokens / Phrases |
| :--- | :--- |
| `functional` | `{'token': 'ta', 'raw_freq_xml': 102944, 'raw_freq_docker': 129072, 'doc_freq': 12421, 'idf': 0.1137, 'freq_per_10k_gold': 174.3656}`, `{'token': 'na', 'raw_freq_xml': 95183, 'raw_freq_docker': 105215, 'doc_freq': 12230, 'idf': 0.1292, 'freq_per_10k_gold': 158.5907}`, `{'token': 'do', 'raw_freq_xml': 58717, 'raw_freq_docker': 63887, 'doc_freq': 11166, 'idf': 0.2202, 'freq_per_10k_gold': 97.9676}`, `{'token': 'za', 'raw_freq_xml': 41698, 'raw_freq_docker': 48184, 'doc_freq': 10352, 'idf': 0.2959, 'freq_per_10k_gold': 70.231}`, `{'token': 'vid', 'raw_freq_xml': 33446, 'raw_freq_docker': 37282, 'doc_freq': 10349, 'idf': 0.2962, 'freq_per_10k_gold': 54.1419}`, `{'token': 'shcho', 'raw_freq_xml': 31727, 'raw_freq_docker': 35297, 'doc_freq': 9395, 'idf': 0.3929, 'freq_per_10k_gold': 52.0664}`, `{'token': 'dlya', 'raw_freq_xml': 28669, 'raw_freq_docker': 31057, 'doc_freq': 8768, 'idf': 0.462, 'freq_per_10k_gold': 47.2416}`, `{'token': 'iz', 'raw_freq_xml': 25132, 'raw_freq_docker': 27341, 'doc_freq': 8378, 'idf': 0.5075, 'freq_per_10k_gold': 41.613}`, `{'token': 'yak', 'raw_freq_xml': 23538, 'raw_freq_docker': 25929, 'doc_freq': 7884, 'idf': 0.5682, 'freq_per_10k_gold': 39.7434}`, `{'token': 'ne', 'raw_freq_xml': 19034, 'raw_freq_docker': 21223, 'doc_freq': 6697, 'idf': 0.7314, 'freq_per_10k_gold': 32.397}`, `{'token': 'yoho', 'raw_freq_xml': 18087, 'raw_freq_docker': 19472, 'doc_freq': 6697, 'idf': 0.7314, 'freq_per_10k_gold': 30.9736}`, `{'token': 'pro', 'raw_freq_xml': 17490, 'raw_freq_docker': 20904, 'doc_freq': 5615, 'idf': 0.9076, 'freq_per_10k_gold': 29.7651}`, `{'token': 'st', 'raw_freq_xml': 16730, 'raw_freq_docker': 21272, 'doc_freq': 4823, 'idf': 1.0596, 'freq_per_10k_gold': 28.4772}`, `{'token': 'abo', 'raw_freq_xml': 15773, 'raw_freq_docker': 18332, 'doc_freq': 6026, 'idf': 0.8369, 'freq_per_10k_gold': 24.337}`, `{'token': 'pid', 'raw_freq_xml': 14720, 'raw_freq_docker': 15655, 'doc_freq': 6573, 'idf': 0.7501, 'freq_per_10k_gold': 24.7236}` |
| `filler` | `{'phrase': 'krim toho', 'raw_freq_xml': 460, 'raw_freq_docker': 475, 'doc_freq': 378, 'gold_log_odds_z': -4.4028, 'exemplars': [{'quote': 'Krim toho, v Ukrayini ye takozh mistsevi muzeyi prosto neba yak nevelyki zaklady u skladi odniyeyi abo kilkokh sadyb chy inshykh budivel (Muzey horyunskoyi kultury u s.', 'title': 'Muzey prosto neba', 'path': '/%D0%9C%D1%83%D0%B7%D0%B5%D0%B9_%D0%BF%D1%80%D0%BE%D1%81%D1%82%D0%BE_%D0%BD%D0%B5%D0%B1%D0%B0'}, {'quote': 'Krim toho, na terenakh Ukrayiny istorychno osidaly rizni etnichni menshyny, shcho spoviduvaly islam.', 'title': 'Musulmany', 'path': '/%D0%9C%D1%83%D1%81%D1%83%D0%BB%D1%8C%D0%BC%D0%B0%D0%BD%D0%B8'}]}`, `{'phrase': 'yak pravylo', 'raw_freq_xml': 325, 'raw_freq_docker': 350, 'doc_freq': 287, 'gold_log_odds_z': -5.6077, 'exemplars': [{'quote': 'Nayvyshchyy orhan rukhu — mizhnarodna konferentsiya Chervonoho Khresta i Chervonoho Pivmisyatsya, shcho sklykayetsya, yak pravylo, kozhni 4–5 rokiv.', 'title': 'Mizhnarodnyy rukh Chervonoho Khresta i Chervonoho Pivmisyatsya', 'path': '/%D0%9C%D1%96%D0%B6%D0%BD%D0%B0%D1%80%D0%BE%D0%B4%D0%BD%D0%B8%D0%B9_%D1%80%D1%83%D1%85_%D0%A7%D0%B5%D1%80%D0%B2%D0%BE%D0%BD%D0%BE%D0%B3%D0%BE_%D0%A5%D1%80%D0%B5%D1%81%D1%82%D0%B0_%D1%96_%D0%A7%D0%B5%D1%80%D0%B2%D0%BE%D0%BD%D0%BE%D0%B3%D0%BE_%D0%9F%D1%96%D0%B2%D0%BC%D1%96%D1%81%D1%8F%D1%86%D1%8F'}, {'quote': 'Naberezhna yak pravylo po vsiy dovzhyni maye horyzontalnyy maydanchyk, yakyy vykorystovuyut dlya orhanizatsiyi proyizdu transportu, prokhodu pishokhodiv, a takozh pasazhyriv, yaki pryamuyut do suden bilya prychaliv.', 'title': 'Naberezhna', 'path': '/%D0%9D%D0%B0%D0%B1%D0%B5%D1%80%D0%B5%D0%B6%D0%BD%D0%B0'}]}`, `{'phrase': 'znachnoyu miroyu', 'raw_freq_xml': 199, 'raw_freq_docker': 204, 'doc_freq': 185, 'gold_log_odds_z': 2.0904, 'exemplars': [{'quote': 'Zmist i kharakter vzayemodiyi konfesiy znachnoyu miroyu vyznachenyy ob’yektom mizhkonfesiynykh vidnosyn.', 'title': 'Mizhkonfesiyni vidnosyny', 'path': '/%D0%9C%D1%96%D0%B6%D0%BA%D0%BE%D0%BD%D1%84%D0%B5%D1%81%D1%96%D0%B9%D0%BD%D1%96_%D0%B2%D1%96%D0%B4%D0%BD%D0%BE%D1%81%D0%B8%D0%BD%D0%B8'}, {'quote': 'Hospodarstvo mista burkhlyvo rozvyvalosya z pochatku 19 st. i znachnoyu miroyu bulo pov’yazane z robotoyu portu.', 'title': 'Aleksandriya', 'path': '/%D0%90%D0%BB%D0%B5%D0%BA%D1%81%D0%B0%D0%BD%D0%B4%D1%80%D1%96%D1%8F'}]}`, `{'phrase': 'pevnoyu miroyu', 'raw_freq_xml': 72, 'raw_freq_docker': 75, 'doc_freq': 71, 'gold_log_odds_z': -0.7024, 'exemplars': [{'quote': 'Pevnoyu miroyu zberehlysya tradytsiyi krovnoyi pomsty ta panivnoho stanovyshcha cholovikiv u suspilstvi.', 'title': 'Albantsi', 'path': '/%D0%90%D0%BB%D0%B1%D0%B0%D0%BD%D1%86%D1%96'}, {'quote': 'Zavdyaky zv’yazku shkoly z khrystyyanstvom pevnoyu miroyu bula prodovzhena tradytsiya ellinistychnoyi filosofiyi v Konstantynopoli.', 'title': 'Aleksandriyska shkola antychnoyi filosofiyi', 'path': '/%D0%90%D0%BB%D0%B5%D0%BA%D1%81%D0%B0%D0%BD%D0%B4%D1%80%D1%96%D0%B9%D1%81%D1%8C%D0%BA%D0%B0_%D1%88%D0%BA%D0%BE%D0%BB%D0%B0_%D0%B0%D0%BD%D1%82%D0%B8%D1%87%D0%BD%D0%BE%D1%97_%D1%84%D1%96%D0%BB%D0%BE%D1%81%D0%BE%D1%84%D1%96%D1%97'}]}`, `{'phrase': 'holovnym chynom', 'raw_freq_xml': 69, 'raw_freq_docker': 73, 'doc_freq': 64, 'gold_log_odds_z': 0.5429, 'exemplars': [{'quote': 'Khocha «Mimansa-sutry» zoseredzheni holovnym chynom na rozpratsyuvanni pravyl interpretatsiyi Ved z metoyu rekonstruktsiyi rytualu, rozhlyadayutsya takozh filosofski pytannya, peredusim filosofiyi movy.', 'title': 'Mimansa', 'path': '/%D0%9C%D1%96%D0%BC%D0%B0%D0%BD%D1%81%D0%B0'}, {'quote': 'U stepovykh zonakh sered autyhennykh mineraliv providne mistse nalezhyt karbonatu, holovnym chynom kaltsytu, a sulfaty i khlorydy zaymayut pidlehle mistse.', 'title': 'Mineraly autyhenni', 'path': '/%D0%9C%D1%96%D0%BD%D0%B5%D1%80%D0%B0%D0%BB%D0%B8_%D0%B0%D1%83%D1%82%D0%B8%D0%B3%D0%B5%D0%BD%D0%BD%D1%96'}]}`, `{'phrase': 'po suti', 'raw_freq_xml': 52, 'raw_freq_docker': 57, 'doc_freq': 49, 'gold_log_odds_z': 1.4088, 'exemplars': [{'quote': 'Zhodne selo do noho ne potrapylo, tozh po suti tse spysok istorychnykh mist.', 'title': 'Misto istorychne', 'path': '/%D0%9C%D1%96%D1%81%D1%82%D0%BE_%D1%96%D1%81%D1%82%D0%BE%D1%80%D0%B8%D1%87%D0%BD%D0%B5'}, {'quote': 'Sformovana pid presom syrna paska ye, po suti, zbahachenym solodkymy dodankamy syrom zi smetanoyu ta vershkovym maslom, zvidky vidtysnena zayva voloha.', 'title': 'Paska syrna', 'path': '/%D0%9F%D0%B0%D1%81%D0%BA%D0%B0_%D1%81%D0%B8%D1%80%D0%BD%D0%B0'}]}`, `{'phrase': 'inshymy slovamy', 'raw_freq_xml': 6, 'raw_freq_docker': 9, 'doc_freq': 5, 'gold_log_odds_z': 0.3889, 'exemplars': [{'quote': 'Inshymy slovamy, pravoslavna tradytsiya proholoshuye, shcho «yurydychna» provyna u skoyenni pervorodnoho hrikha lezhyt vynyatkovo na Adamovi ta Yevi.', 'title': 'Pervorodnyy hrikh', 'path': '/%D0%9F%D0%B5%D1%80%D0%B2%D0%BE%D1%80%D0%BE%D0%B4%D0%BD%D0%B8%D0%B9_%D0%B3%D1%80%D1%96%D1%85'}, {'quote': 'Rytualizm peredbachaye pereoriyentatsiyu priorytetiv uchasti v politychnomu zhytti, inshymy slovamy — stavyty za metu te, shcho realno dosyahty, zvivshy ekspektatsiyi ta mozhlyvosti do tochky peretynu.', 'title': 'Politychna povedinka', 'path': '/%D0%9F%D0%BE%D0%BB%D1%96%D1%82%D0%B8%D1%87%D0%BD%D0%B0_%D0%BF%D0%BE%D0%B2%D0%B5%D0%B4%D1%96%D0%BD%D0%BA%D0%B0'}]}`, `{'phrase': 'varto zaznachyty', 'raw_freq_xml': 0, 'raw_freq_docker': 1, 'doc_freq': 0, 'gold_log_odds_z': -0.1772, 'exemplars': [{'quote': 'Varto zaznachyty, shcho rozmiry ta orhanizatsiya tserkovnykh struktur, yakym u riznyy chas nadavavsya tomos, buly duzhe riznymy.', 'title': 'Tomos', 'path': '/%D0%A2%D0%BE%D0%BC%D0%BE%D1%81'}]}`, `{'phrase': 'neobkhidno vidznachyty', 'raw_freq_xml': 0, 'raw_freq_docker': 0, 'doc_freq': 0, 'gold_log_odds_z': -0.1772, 'exemplars': []}`, `{'phrase': 'potribno pidkreslyty', 'raw_freq_xml': 0, 'raw_freq_docker': 0, 'doc_freq': 0, 'gold_log_odds_z': -0.1772, 'exemplars': []}`, `{'phrase': 'bezperechno', 'raw_freq_xml': 0, 'raw_freq_docker': 8, 'doc_freq': 0, 'gold_log_odds_z': -0.1772, 'exemplars': [{'quote': 'Shchodo yoho vlasnoyi pozytsiyi, vona maye buty skromna. […] Pozytsiya pysmennyka, bezperechno, shche vazhcha. […] Sama manera pysma uzhe vydaye mene z holovoyu, i yakshcho ya ne budu shchyryy, tobto ne vidkynu uyavnoho soromu, to lyshe po-durnomu zhayu chas i daremno zipsuyu papir» (Panol M.', 'title': 'Panol, Marsel', 'path': '/%D0%9F%D0%B0%D0%BD%D1%8C%D0%BE%D0%BB%D1%8C,_%D0%9C%D0%B0%D1%80%D1%81%D0%B5%D0%BB%D1%8C'}, {'quote': 'Bezperechno, suttyevu rol v hospodarstvi antskykh plemen zaymaly takozh promysly, zokrema, rybalstvo ta myslyvstvo, shcho pidtverdzhuyetsya arkheolohichnymy dzherelamy, a takozh mistsyamy poselen uzdovzh velykykh richok.', 'title': 'Anty (soyuz plemen)', 'path': '/%D0%90%D0%BD%D1%82%D0%B8_(%D1%81%D0%BE%D1%8E%D0%B7_%D0%BF%D0%BB%D0%B5%D0%BC%D0%B5%D0%BD)'}]}`, `{'phrase': 'bezsumnivno', 'raw_freq_xml': 0, 'raw_freq_docker': 3, 'doc_freq': 0, 'gold_log_odds_z': -0.1772, 'exemplars': [{'quote': 'Ale teper politychna vorozhist usoho ukrayinskoho shchodo radyanskoyi vlady ye bezsumnivno dovedenoyu i tomu tohochasne vyznachennya Zhukova sohodni spryymayetsya yak prosta konstatatsiya faktu.', 'title': 'Zhukov, Kostyantyn Mykolayovych', 'path': '/%D0%96%D1%83%D0%BA%D0%BE%D0%B2,_%D0%9A%D0%BE%D1%81%D1%82%D1%8F%D0%BD%D1%82%D0%B8%D0%BD_%D0%9C%D0%B8%D0%BA%D0%BE%D0%BB%D0%B0%D0%B9%D0%BE%D0%B2%D0%B8%D1%87'}]}`, `{'phrase': 'v tsilomu', 'raw_freq_xml': 0, 'raw_freq_docker': 0, 'doc_freq': 0, 'gold_log_odds_z': -0.1772, 'exemplars': []}`, `{'phrase': 'u tsilomu', 'raw_freq_xml': 0, 'raw_freq_docker': 0, 'doc_freq': 0, 'gold_log_odds_z': -0.1772, 'exemplars': []}`, `{'phrase': 'na danyy chas', 'raw_freq_xml': 0, 'raw_freq_docker': 3, 'doc_freq': 0, 'gold_log_odds_z': -0.1772, 'exemplars': [{'quote': 'Zbahachennya korysnykh kopalyn); bidni, u yakykh vmist korysnykh komponentiv nyzhchyy vid serednohaluzevoho na danyy chas.', 'title': 'Ruda', 'path': '/%D0%A0%D1%83%D0%B4%D0%B0'}, {'quote': 'Rozroblyayetsya na danyy chas 34 rodovyshcha i 4 ob’yekty obliku.', 'title': 'Ukrayina: vydobuvna promyslovist', 'path': '/%D0%A3%D0%BA%D1%80%D0%B0%D1%97%D0%BD%D0%B0:_%D0%B2%D0%B8%D0%B4%D0%BE%D0%B1%D1%83%D0%B2%D0%BD%D0%B0_%D0%BF%D1%80%D0%BE%D0%BC%D0%B8%D1%81%D0%BB%D0%BE%D0%B2%D1%96%D1%81%D1%82%D1%8C'}]}` |

## 3. GPU Nearest-Neighbor Gold Replacements (`678` Mapped Patterns)

| Antipattern / Rare Phrase | Status | Top-1 Empirical Gold Replacement | Cosine | Gold Z |
| :--- | :--- | :--- | ---: | ---: |
| `yavlyayetsya` | `UNDESIRABLE_ANTIPATTERN` | `postaye yak` | 0.8356 | 2.32 |
| `pryymaty uchast` | `UNDESIRABLE_ANTIPATTERN` | `brav uchast` | 0.8368 | 6.87 |
| `pryynyaty uchast` | `UNDESIRABLE_ANTIPATTERN` | `brav uchast` | 0.8368 | 6.87 |
| `na protyazi` | `UNDESIRABLE_ANTIPATTERN` | `viyskoviy prysyazi` | 0.9174 | 1.66 |
| `v zalezhnosti vid` | `UNDESIRABLE_ANTIPATTERN` | `zalezhnist vid` | 0.9695 | 1.25 |
| `spivpadaty` | `UNDESIRABLE_ANTIPATTERN` | `naukovyy spivrobitnyk` | 0.8797 | 2.52 |
| `vidnosytsya do` | `UNDESIRABLE_ANTIPATTERN` | `pidkhody do` | 0.8919 | 1.71 |
| `u vidpovidnosti do` | `UNDESIRABLE_ANTIPATTERN` | `vidpovidno do` | 0.9607 | 1.11 |
| `buvshyy` | `UNDESIRABLE_ANTIPATTERN` | `rosiyskoyi imperiyi` | 0.9594 | 4.37 |
| `sliduyuchyy` | `UNDESIRABLE_ANTIPATTERN` | `rosiyskoyi imperiyi` | 0.9594 | 4.37 |
| `danyy (kalka)` | `UNDESIRABLE_ANTIPATTERN` | `ta kultury` | 0.8023 | 2.73 |
| `diyuchyy (diyeprykmetnyk)` | `UNDESIRABLE_ANTIPATTERN` | `pislya druhoyi` | 0.8529 | 2.79 |
| `isnuyuchyy (diyeprykmetnyk)` | `UNDESIRABLE_ANTIPATTERN` | `pislya druhoyi` | 0.8529 | 2.79 |
| `veduchyy (diyeprykmetnyk)` | `UNDESIRABLE_ANTIPATTERN` | `pislya druhoyi` | 0.8529 | 2.79 |
| `po krayniy miri` | `UNDESIRABLE_ANTIPATTERN` | `pomirno kontynentalnyy` | 0.9043 | 1.77 |
| `bilsh detalnishe` | `UNDESIRABLE_ANTIPATTERN` | `bilshist iz` | 0.8929 | 1.69 |
| `samyy (nayvyshchyy stupin)` | `UNDESIRABLE_ANTIPATTERN` | `ABBR: ustaleni skorochennya (r., rr., st., tys., mln, in.)` | 0.8716 | 9.78 |
| `-uyuchyy/-ayuchyy aktyvnyy diyeprykmetnyk` | `UNDESIRABLE_ANTIPATTERN` | `BIO: eliptychnyy lantsyuzhok bez pidmeta (Pratsyuvav / Ocholyuvav / Vykladav)` | 0.8102 | 7.21 |
| `na sohodnishniy den` | `UNDESIRABLE_ANTIPATTERN` | `pokhovanyy na` | 0.8271 | 3.94 |
| `na danyy moment` | `UNDESIRABLE_ANTIPATTERN` | `pokhovanyy na` | 0.7912 | 3.94 |
| `v ramkakh` | `UNDESIRABLE_ANTIPATTERN` | `toho roku` | 0.7812 | 4.17 |
| `zdiysnyuvaty diyalnist` | `UNDESIRABLE_ANTIPATTERN` | `naukovoyi diyalnosti` | 0.9829 | 1.54 |
| `maty mistse` | `UNDESIRABLE_ANTIPATTERN` | `na mistsi` | 0.9102 | 3.04 |
| `zabezpechuvaty realizatsiyu` | `UNDESIRABLE_ANTIPATTERN` | `za spetsialnistyu` | 0.8411 | 2.85 |
| `pidvyshchennya efektyvnosti` | `UNDESIRABLE_ANTIPATTERN` | `vyshchoyi osvity` | 0.7967 | 4.44 |
