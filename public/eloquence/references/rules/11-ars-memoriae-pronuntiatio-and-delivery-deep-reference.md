---
type: Rule
title: "RB-11: Ars Memoriae (metod lokusiv), Pronuntiatio, holos, pauzy i kinesyka (Ars Memoriae (Method of Loci), Pronuntiatio, Voice Pauses & Kinesics)"
description: "12 operatsiynykh pravyl (ELQ-R121..ELQ-R132) dlya pidhotovky ta zhyvoho vyholoshennya promov: pam'yat suti (memoria rerum), metod lokusiv, temp 125–145 WPM, chotyry typy pauz, khironomiya ta izolyatsiya stsenichnykh remarok vid pysmovykh spetsyfikatsiy."
tags: [eloquence, rules, ars-memoriae, pronuntiatio, delivery, kinesics, rb-11]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-30T08:55:00Z" }
verified:
  - { by: "agent:antigravity", at: "2026-11-30T08:55:00Z" }
stale_after: "2027-05-30"
ccm_layer: rules
tqr_version: "2026.11.29"
---

# RB-11: Ars Memoriae (metod lokusiv), Pronuntiatio, holos, pauzy i kinesyka

**Spine:** Zhyvyy vystup spyrayetsya na pam'yat suti (*memoria rerum*) u prostorovykh lokusakh iz kinetychnymy obrazamy (*imagines agentes*), temp 125–145 sliv/khv, svidomi pauzy zamist sliv-parazytiv i vidkrytu khironomiyu — bez stsenichnoyi patetyky v pysmovykh spetsyfikatsiyakh.

**Pidporyadkovana navychka (`subordinate_skill`):** `eloquence-story-keynote` (`CAT-01`, `CAT-02`)

---

## Zvedena tablytsya pravyl (ELQ-R121..ELQ-R132)

| ID | Nazva | Aksioma | Antypatern | Perevirka |
| :--- | :--- | :--- | :--- | :--- |
| `ELQ-R121` | Pam'yat suti (memoria rerum) vazhlyvisha za zubrinnya sliv | Memorizing word-for-word causes catastrophic freeze if one word slips; memorizing ordered idea beats frees live delivery. | Reciting a keynote like a robotic teleprompter. | `memory_palace_loci` (`high`) |
| `ELQ-R122` | Metod lokusiv i pravylo p'yatoho lokusu (Quintus Locus) | Map 6-12 talk beats onto a familiar physical route, marking every 5th locus distinctly so order never collapses. | Using abstract mental bullet lists under stage adrenaline. | `memory_palace_loci` (`medium`) |
| `ELQ-R123` | Aktyvni chuttyevi obrazy (Imagines Agentes) dlya abstraktsiy | Static or bland images fade; motion, physical contrast, and sensory surprise lock recall. | Trying to visualize abstract words like 'scalability' or 'governance'. | `concrete_scene_check` (`medium`) |
| `ELQ-R124` | Okreme krylo palatsu pam'yati dlya hostrykh zapytan (Q&A Wing) | Pre-storing counter-evidence and concessions in 4 spatial loci yields instant poise under pressure. | Fumbling through slides during hostile Q&A. | `memory_palace_loci` (`medium`) |
| `ELQ-R125` | Optymalnyy temp zhyvoho vyholoshennya 125–145 sliv/khv | Too fast (>175 WPM) blurs comprehension; too slow (<105 WPM) drags; vary pace around 135 WPM. | Rushing through dense technical slides at 190 WPM. | `spoken_cadence_budget` (`high`) |
| `ELQ-R126` | Chotyry typy svidomykh pauz (lohichna, emfatychna, respiratorna, dialohichna) | A 1.5-2.0 second silence before or after a key claim outperforms 'um/like' and commands room attention. | Filling every breath gap with 'eee', 'nu', 'so', 'basically'. | `delivery_score_markup` (`medium`) |
| `ELQ-R127` | Opora na diafrahmalne dykhannya i znyzhennya huchnosti dlya prytyahannya uvahy | Shouting fatigues the room; dropping volume with crisp articulation after a pause forces silent focus. | Maintaining flat monotonous volume or shouting every conclusion. | `delivery_score_markup` (`medium`) |
| `ELQ-R128` | Partytura vystupu: rozmitka pauz, naholosiv i pohlyadu | Treat a speech script like sheet music with `[PAUSE]`, `[STRESS]`, and `[LOOK]` cues. | Reading unmarked wall-of-text paragraphs from a podium. | `delivery_score_markup` (`low`) |
| `ELQ-R129` | Khironomiya Kvintiliana: zhesty u vidkrytiy syloviy zoni | Purposeful open-palm gestures between waist and shoulders reinforce meaning; symmetrical robot beats distract. | Crossing arms, clutching the lectern, or waving hands aimlessly. | `kinesics_checklist` (`low`) |
| `ELQ-R130` | Kontakt ochyma: odna dumka — odyn pohlyad (Vultus) | Darting eyes erode Ethos; resting eye contact on one listener (or the camera lens) per sentence builds trust. | Scanning the ceiling or staring at slide notes while speaking. | `kinesics_checklist` (`medium`) |
| `ELQ-R131` | Adaptatsiya kinesyky mizh stsenoyu i veb-kameroyu | Stage requires broader posture and projection; camera requires compact framing inside the torso box and lens-level eye line. | Using wide stage arm sweeps that clip off-screen on video calls. | `kinesics_checklist` (`low`) |
| `ELQ-R132` | Vymknennya stsenichnoyi patetyky v suto pysmovykh tekhnichnykh tekstakh | Delivery cues (`[PAUSE]`, vocal drama) pollute written technical artifacts. | Writing dramatic stage directions inside an ADR or runbook. | `surface_mode_isolation` (`high`) |

---

## Detalni spetsyfikatsiyi pravyl

### ELQ-R121 — Pam'yat suti (memoria rerum) vazhlyvisha za zubrinnya sliv
**English Title:** Prioritize Memoria Rerum (Ordered Beats) Over Verbatim Memorization  
**Slug:** `memoria_rerum_over_verborum` | **Severity:** `high` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `speech`, `presentation`  
**Intents:** `inspire_storytell`, `defend_rebut`  
**Deterministychna perevirka:** `memory_palace_loci`

- **Aksioma:** Memorizing word-for-word causes catastrophic freeze if one word slips; memorizing ordered idea beats frees live delivery.
- **Pershodzherela:** Quintilian Inst. Orat. XI.2 (CAT-02); Rhetorica ad Herennium III.
- **Antypatern:** Reciting a keynote like a robotic teleprompter.
- **Praktychne zastosuvannya:** Reserve verbatim memory strictly for exact citations, numbers, and closing clausula.
- **Koly NE zastosovuvaty:** Exact legal oath recitation.

### ELQ-R122 — Metod lokusiv i pravylo p'yatoho lokusu (Quintus Locus)
**English Title:** Anchor Talk Beats to Spatial Loci Marked Every 5th Station  
**Slug:** `method_of_loci_five_step_spacing` | **Severity:** `medium` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `speech`, `presentation`, `self_notes`  
**Intents:** `inspire_storytell`, `defend_rebut`  
**Deterministychna perevirka:** `memory_palace_loci`

- **Aksioma:** Map 6-12 talk beats onto a familiar physical route, marking every 5th locus distinctly so order never collapses.
- **Pershodzherela:** Quintilian XI.2; Rhetorica ad Herennium III.18; Yates Art of Memory.
- **Antypatern:** Using abstract mental bullet lists under stage adrenaline.
- **Praktychne zastosuvannya:** Compile speech outlines via `mnemonic_palace_engine.py` before rehearsal.
- **Koly NE zastosovuvaty:** Written asynchronous emails.

### ELQ-R123 — Aktyvni chuttyevi obrazy (Imagines Agentes) dlya abstraktsiy
**English Title:** Encode Abstract Concepts as Vivid, Kinetic, Sensory Images  
**Slug:** `imagines_agentes_kinetic_absurd` | **Severity:** `medium` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `speech`, `presentation`, `article`  
**Intents:** `inspire_storytell`, `inform_explain`  
**Deterministychna perevirka:** `concrete_scene_check`

- **Aksioma:** Static or bland images fade; motion, physical contrast, and sensory surprise lock recall.
- **Pershodzherela:** Ad Herennium III.22; Camillo Theatre of Memory.
- **Antypatern:** Trying to visualize abstract words like 'scalability' or 'governance'.
- **Praktychne zastosuvannya:** Translate every key metric or abstract pillar into one physical object in motion.
- **Koly NE zastosovuvaty:** Dry compliance tables.

### ELQ-R124 — Okreme krylo palatsu pam'yati dlya hostrykh zapytan (Q&A Wing)
**English Title:** Reserve a Dedicated Loci Wing for Hostile Q&A Evidence  
**Slug:** `hostile_qa_palace_wing` | **Severity:** `medium` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `speech`, `presentation`, `legal_forensic_brief`  
**Intents:** `defend_rebut`  
**Deterministychna perevirka:** `memory_palace_loci`

- **Aksioma:** Pre-storing counter-evidence and concessions in 4 spatial loci yields instant poise under pressure.
- **Pershodzherela:** Domain Eloquence Memory Playbook; Quintilian X.7 (Facilitas).
- **Antypatern:** Fumbling through slides during hostile Q&A.
- **Praktychne zastosuvannya:** Attach 1 verified fact + 1 steelman concession to each Q&A locus.
- **Koly NE zastosovuvaty:** Asynchronous email threads.

### ELQ-R125 — Optymalnyy temp zhyvoho vyholoshennya 125–145 sliv/khv
**English Title:** Calibrate Spoken Delivery to 125-145 WPM with Intentional Contrast  
**Slug:** `vocal_pacing_125_145_wpm` | **Severity:** `high` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `speech`, `presentation`  
**Intents:** `inspire_storytell`, `inform_explain`  
**Deterministychna perevirka:** `spoken_cadence_budget`

- **Aksioma:** Too fast (>175 WPM) blurs comprehension; too slow (<105 WPM) drags; vary pace around 135 WPM.
- **Pershodzherela:** Quintilian XI.3 (Vox); Gallo Talk Like TED (CAT-01).
- **Antypatern:** Rushing through dense technical slides at 190 WPM.
- **Praktychne zastosuvannya:** Time spoken drafts against word count (1,800-2,300 words for 15-18 min).
- **Koly NE zastosovuvaty:** Written-only documentation.

### ELQ-R126 — Chotyry typy svidomykh pauz (lohichna, emfatychna, respiratorna, dialohichna)
**English Title:** Use Four Deliberate Pause Types Instead of Verbal Fillers  
**Slug:** `four_deliberate_pause_types` | **Severity:** `medium` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `speech`  
**Intents:** `inspire_storytell`, `persuade_decide`  
**Deterministychna perevirka:** `delivery_score_markup`

- **Aksioma:** A 1.5-2.0 second silence before or after a key claim outperforms 'um/like' and commands room attention.
- **Pershodzherela:** Quintilian XI.3.35; Anderson TED Talks (CAT-01).
- **Antypatern:** Filling every breath gap with 'eee', 'nu', 'so', 'basically'.
- **Praktychne zastosuvannya:** Mark `[PAUZA 2s]` / `[PAUSE 2s]` explicitly in delivery scripts.
- **Koly NE zastosovuvaty:** Written RFCs or READMEs.

### ELQ-R127 — Opora na diafrahmalne dykhannya i znyzhennya huchnosti dlya prytyahannya uvahy
**English Title:** Lower Volume on Pivotal Lines to Pull Listeners Inward  
**Slug:** `diaphragmatic_breath_and_vocal_drop` | **Severity:** `medium` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `speech`  
**Intents:** `inspire_storytell`, `negotiate_align`  
**Deterministychna perevirka:** `delivery_score_markup`

- **Aksioma:** Shouting fatigues the room; dropping volume with crisp articulation after a pause forces silent focus.
- **Pershodzherela:** Quintilian XI.3.14-45; Voss Late-Night FM DJ Voice (CAT-03).
- **Antypatern:** Maintaining flat monotonous volume or shouting every conclusion.
- **Praktychne zastosuvannya:** Rehearse pivotal lines 20% quieter and slower.
- **Koly NE zastosovuvaty:** Written prose.

### ELQ-R128 — Partytura vystupu: rozmitka pauz, naholosiv i pohlyadu
**English Title:** Annotate Spoken Scripts with Delivery Score Markup  
**Slug:** `delivery_score_markup_notation` | **Severity:** `low` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `speech`  
**Intents:** `inspire_storytell`, `persuade_decide`  
**Deterministychna perevirka:** `delivery_score_markup`

- **Aksioma:** Treat a speech script like sheet music with `[PAUSE]`, `[STRESS]`, and `[LOOK]` cues.
- **Pershodzherela:** Domain Eloquence Delivery Module; Prokopovych Book X.
- **Antypatern:** Reading unmarked wall-of-text paragraphs from a podium.
- **Praktychne zastosuvannya:** Insert breath and stress cues on every transition sentence.
- **Koly NE zastosovuvaty:** Documentation, emails, or JSON.

### ELQ-R129 — Khironomiya Kvintiliana: zhesty u vidkrytiy syloviy zoni
**English Title:** Align Hand Gestures with Clause Boundaries Inside the Open Power Zone  
**Slug:** `chironomia_open_power_zone` | **Severity:** `low` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `speech`, `presentation`  
**Intents:** `inspire_storytell`, `persuade_decide`  
**Deterministychna perevirka:** `kinesics_checklist`

- **Aksioma:** Purposeful open-palm gestures between waist and shoulders reinforce meaning; symmetrical robot beats distract.
- **Pershodzherela:** Quintilian XI.3.65-120 (Chironomia); Pease / Navarro Body Language (CAT-01).
- **Antypatern:** Crossing arms, clutching the lectern, or waving hands aimlessly.
- **Praktychne zastosuvannya:** Anchor one clear gesture per clause stress, then let hands rest naturally.
- **Koly NE zastosovuvaty:** Written artifacts.

### ELQ-R130 — Kontakt ochyma: odna dumka — odyn pohlyad (Vultus)
**English Title:** Hold Steady Eye Contact for One Complete Thought Unit  
**Slug:** `eye_contact_per_thought_unit` | **Severity:** `medium` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `speech`, `presentation`  
**Intents:** `persuade_decide`, `inspire_storytell`  
**Deterministychna perevirka:** `kinesics_checklist`

- **Aksioma:** Darting eyes erode Ethos; resting eye contact on one listener (or the camera lens) per sentence builds trust.
- **Pershodzherela:** Quintilian XI.3.72 (Vultus); Cabane Charisma Myth (CAT-01).
- **Antypatern:** Scanning the ceiling or staring at slide notes while speaking.
- **Praktychne zastosuvannya:** Look at the camera lens during remote keynotes and finish each thought before shifting.
- **Koly NE zastosovuvaty:** Text-only surfaces.

### ELQ-R131 — Adaptatsiya kinesyky mizh stsenoyu i veb-kameroyu
**English Title:** Calibrate Gesture Amplitude Between Physical Stage and Camera Frame  
**Slug:** `stage_vs_camera_framing` | **Severity:** `low` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `speech`, `presentation`  
**Intents:** `inform_explain`, `negotiate_align`  
**Deterministychna perevirka:** `kinesics_checklist`

- **Aksioma:** Stage requires broader posture and projection; camera requires compact framing inside the torso box and lens-level eye line.
- **Pershodzherela:** Domain Eloquence Delivery Module.
- **Antypatern:** Using wide stage arm sweeps that clip off-screen on video calls.
- **Praktychne zastosuvannya:** Keep remote gestures inside chest-width frame and elevate camera to eye level.
- **Koly NE zastosovuvaty:** Text-only surfaces.

### ELQ-R132 — Vymknennya stsenichnoyi patetyky v suto pysmovykh tekhnichnykh tekstakh
**English Title:** Suppress Spoken Theatrics in Written Specs, Runbooks, and READMEs  
**Slug:** `disable_delivery_theatrics_in_written_specs` | **Severity:** `high` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `docs_runbook`, `github_readme`, `rfc_adr_memo`, `email`  
**Intents:** `instruct_guide`, `inform_explain`  
**Deterministychna perevirka:** `surface_mode_isolation`

- **Aksioma:** Delivery cues (`[PAUSE]`, vocal drama) pollute written technical artifacts.
- **Pershodzherela:** Domain Eloquence Delivery When-NOT-to-Use.
- **Antypatern:** Writing dramatic stage directions inside an ADR or runbook.
- **Praktychne zastosuvannya:** Restrict Pronuntiatio markup strictly to `speech` and live `presentation` notes.
- **Koly NE zastosovuvaty:** Spoken keynotes.

---

## When NOT to Use

- Ne vstavlyayte stsenichni remarky (`[PAUSE]`, `[STRESS]`, `[LOOK]`) i teatralni pidkazky (`ELQ-R126`–`ELQ-R132`) u pysmovi spetsyfikatsiyi, ADR, README, runbook'y, elektronni lysty chy JSON.
- Ne zastosovuyte `memoria rerum` zamist doslivnoho chytannya tam, de potribna yurydychno tochna formula (prysyaha, statutna tsytata — `ELQ-R121`).
- Ne perenoste shyroki stsenichni zhesty u vuzkyy kadr veb-kamery (`ELQ-R131`).

## References

- Quintilian. *Institutio Oratoria*, Books X.7, XI.2 (Memoria), XI.3 (Pronuntiatio: Vox, Vultus, Chironomia).
- *Rhetorica ad Herennium*, Book III (Method of Loci, *Imagines Agentes*).
- Yates F. *The Art of Memory*; Camillo G. *L'Idea del Theatro*.
- Prokopovych T. *De Arte Rhetorica*, Book X.
- Gallo C. *Talk Like TED* (CAT-01); Anderson C. *TED Talks* (CAT-01); Cabane O. *The Charisma Myth* (CAT-01).
- Voss C. *Never Split the Difference* (Late-Night FM DJ Voice, CAT-03).
- Pease A. & B.; Navarro J. *What Every BODY is Saying* (CAT-01).
- Domain Eloquence Memory Playbook & Delivery Module (`mnemonic_palace_engine.py`).
