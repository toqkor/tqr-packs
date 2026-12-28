---
type: Rule
title: "RB-08: Mekhanika prozy, koheziya Old->New, ekonomika myslennya i kadentsiya (Prose Mechanics, Old->New Cohesion, Mental Economy & Cadence)"
description: "12 kanonichnykh pravyl mekhaniky prozy, koheziyi Old->New, ekonomiky rozumovoyi enerhiyi, rytmu rechen i klasychnoho stylyu (ELQ-R085..ELQ-R096)."
tags: [eloquence, rules, prose-mechanics, cohesion, cadence, classic-style, cat-08, cat-12]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-30T08:55:00Z" }
verified:
  - { by: "agent:antigravity", at: "2026-11-30T08:55:00Z" }
stale_after: "2027-05-30"
ccm_layer: rules
tqr_version: "2026.11.29"
---

# RB-08: Mekhanika prozy, koheziya Old->New, ekonomika myslennya i kadentsiya

**Spine:** Zmenshuy kohnityvne tertya chytacha: vykreslyuy zayvi slova, povertay diyovykh osib u pidmety y diyi u diyeslova, zshyvay rechennya za pryntsypom `Old -> New` i trymay zhyvu kadentsiyu zamist monotonnoho kantselyarytu.

- **Katehoriyi:** `CAT-12`, `CAT-08`
- **Pidporyadkovanyy skil:** `eloquence-story-keynote`
- **Diapazon pravyl:** `ELQ-R085` .. `ELQ-R096`

---

## Zvedena tablytsya pravyl (`ELQ-R085` – `ELQ-R096`)

| ID | Nazva | Aksioma | Antypatern | Perevirka |
| :--- | :--- | :--- | :--- | :--- |
| `ELQ-R085` | Ekonomika rozumovoyi enerhiyi chytacha (Herbert Spencer) | Kozhen zayvyy sklad chy zaplutane pidryadne rechennya krade mentalnu enerhiyu vid rozuminnya samoyi dumky. | Pokhovannya prostykh prychynnykh tverdzhen pid 40-slivnymy vkladenymy pidryadnymy rechennyamy. | `cognitive_load_index` |
| `ELQ-R086` | Vykreslyuy zayvi slova (Strunk & White) | Enerhiyne pysmo lakonichne; kozhne slovo maye pratsyuvaty. | Napovnyuvachi na kshtalt «toy fakt, shcho», «z metoyu», «na danyy moment chasu», «u zv'yazku z tym faktom, shcho». | `bureaucratic_jargon` |
| `ELQ-R087` | Personazhi — pidmety, diyi — diyeslova (Joseph Williams) | «Zombi-nominalizatsiyi» («zdiysnennya implementatsiyi mihratsiyi bulo provedeno») khovayut sub'yekta diyi y rozduvayut konstruktsiyi. | Peretvorennya diyesliv na viddiyeslivni imennyky («zdiysnennya perevirky», «vykorystannya», *utilization of*). | `bureaucratic_jargon` |
| `ELQ-R088` | Zv'yaznist rechen Old -> New (Topic -> Stress) | Chytach vidchuvaye lehkyy potik, koly pochatok kozhnoho rechennya spyrayetsya na kinets poperednoho. | Rizki nepov'yazani strybky temy na pochatku susidnikh rechen. | `old_new_cohesion_check` |
| `ELQ-R089` | Variatyvnist dovzhyny rechen i muzychna kadentsiya (Provost) | Odnomanitni rechennya po 15–18 sliv zakolysuyut i vydayut AI-slop; cherhuyte korotki udary iz serednimy ta periodychnymy pobudovamy. | 6 pospil rechen dovzhynoyu rivno 14–18 sliv. | `low_sentence_cadence_variance` |
| `ELQ-R090` | Shist pravyl Orvella: zhyvi metafory, korotki slova, aktyvnyy stan | Svizhi fizychni obrazy probudzhuyut uvahu; zaterti metafory y pasyvnyy stan prytuplyayut dumku. | Frazy na kshtalt «zapryahty hobelen innovatsiy» abo «pomylky buly dopushcheni servisom». | `passive_voice_overload` |
| `ELQ-R091` | Zhyvi perekhidni diyeslova y zaborona 'Jargon' (Quiller-Couch) | Abstraktni imennyky-prokladky («u vypadku», «stosovno», «u pryrodi chohos») zatumanyuyut prozu. | Napysannya «U vypadku taymautiv povertayetsya pomylka». | `bureaucratic_jargon` |
| `ELQ-R092` | Yasnist dumky yak peredumova stylyu (Schopenhauer) | Tumannist u prozi mayzhe zavzhdy svidchyt pro neyasnist samoyi dumky; pyshit zvychaynymy slovamy z nezvychaynoyu tochnistyu. | Pyshnomovne psevdofilosofske frazuvannya dlya maskuvannya neperevirenoyi tezy. | `cognitive_load_index` |
| `ELQ-R093` | Pyshy tak, yak hovorysh rozumnomu druhu (Paul Graham) | Chytayte chernetku vholos: bud-yaku frazu, yaku vy nikoly b ne skazaly rozumnomu druhu za kavoyu, varto sprostyty. | Peremykannya u zadubilyy «holos korporatyvnoho memo» shchoyno vidkryvayetsya redaktor. | `ai_slop_detected` |
| `ELQ-R094` | Klasychnyy styl Pinkera: spilnyy pohlyad u vikno bez samorefleksiyi | Stavtesya do chytacha yak do rivnoho partnera, shcho dyvytsya na toy samyy svit; prybyrayte zakhysni meta-komentari («varto zaznachyty»). | Pochatok abzatsiv iz «Slid pidkreslyty, shcho...» abo «Zayve kazaty...». | `rlhf_throat_clearing` |
| `ELQ-R095` | Zakon sylnoyi pozytsiyi kintsya ta pravohilkovykh rechen (Roy Peter Clark) | Stavte pidmet i prysudok rano, rozhaluzhuytes pravoruch oznachennyamy; berezhit kinets rechennya dlya naysylnishoho slova. | Nakopychennya 25 sliv obstavyn i zasterezhen pered holovnym diyeslovom. | `clausula_stress_check` |
| `ELQ-R096` | Mezha abzatsu <= 95 sliv dlya ekrannoho chytannya | Shchilni bloky na 180 sliv vidlyakuyut ekrannykh chytachiv i prykhovuyut lohichni perekhody. | Publikatsiya sutsilnykh 15-ryadkovykh abzatsiv u Markdown abo email. | `wall_of_text_paragraph` |

---

---

## Deep Reference

See the unabridged specification in [08-prose-mechanics-cohesion-and-cadence-deep-reference.md](../references/rules/08-prose-mechanics-cohesion-and-cadence-deep-reference.md).
