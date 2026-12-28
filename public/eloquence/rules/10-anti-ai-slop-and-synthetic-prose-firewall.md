---
type: Rule
title: "RB-10: Anty-AI-slop fayervol, zakhyst holosu i zberezhennya semantyky (Anti-AI-Slop Firewall, Voice Protect-List & Semantic Preservation)"
description: "12 operatsiynykh pravyl (ELQ-R109..ELQ-R120) dlya vychyshchennya syntetychnykh shtampiv LLM, zakhystu avtorskoho holosu (Protect-List), invarianta zberezhennya tsyfr/zaperechen i kilkisnoho audytu >= 80/100."
tags: [eloquence, rules, anti-slop, humanizer, semantic-preservation, protect-list, rb-10]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-30T08:55:00Z" }
verified:
  - { by: "agent:antigravity", at: "2026-11-30T08:55:00Z" }
stale_after: "2027-05-30"
ccm_layer: rules
tqr_version: "2026.11.29"
---

# RB-10: Anty-AI-slop fayervol, zakhyst holosu i zberezhennya semantyky

**Spine:** Prybyrayemo pidlabuzlyvi vstupy, inflyatsiyu znachushchosti, shablonni rozvoroty «tse ne prosto X, a Y» ta bezimenni posylannya, vodnochas zakhyshchayuchy avtorskyy holos (`protect_terms`), usi tsyfry, kod, URL i zaperechennya, z obov'yazkovym porohom audytu >= 80/100.

**Pidporyadkovana navychka (`subordinate_skill`):** `human-prose-craft` (`CAT-12`)

---

## Zvedena tablytsya pravyl (ELQ-R109..ELQ-R120)

| ID | Nazva | Aksioma | Antypatern | Perevirka |
| :--- | :--- | :--- | :--- | :--- |
| `ELQ-R109` | Zaborona pidlabuzlyvykh vstupiv i finaliv chat-botiv | Delete 'Certainly!', 'Great question!', 'Let's dive in', 'I hope this helps!', and 'U suchasnomu shvydkoplynnomu sviti'. | Starting a technical answer with 'Certainly! That's a great question!' | `rlhf_throat_clearing` (`critical`) |
| `ELQ-R110` | Zaborona shtuchnoyi inflyatsiyi znachushchosti | LLMs inflate routine events into 'watershed moments' and 'enduring testaments'; let concrete metrics speak. | Writing 'This underscores the pivotal role of X in shaping the evolving landscape.' | `significance_inflation` (`critical`) |
| `ELQ-R111` | Zaborona shablonnoho kontrastu 'Tse ne prosto X, a Y' | Overuse of negative-parallelism reversals ('Not just A, but B' / 'Tse ne prosto X, tse Y') is the #1 syntactic fingerprint of LLM prose. | Using 'It's not about speed, it's about trust' twice on one page. | `contrastive_reversal_pivot` (`critical`) |
| `ELQ-R112` | Zaborona pompeznoyi zaminy diyeslova 'ye / is' | Replacing simple copulas with 'serves as a testament', 'stands as', or 'vystupaye v roli' adds empty weight. | Writing 'The module serves as a bridge' instead of 'The module bridges X and Y.' | `copula_avoidance` (`high`) |
| `ELQ-R113` | Zaborona porozhnikh diyepryslivnykovykh khvostiv (', underscoring...') | Trailing '-ing' clauses tacked onto sentences add fake profundity without new evidence. | Writing 'Latency fell 40%, underscoring our commitment to excellence.' | `superficial_ing_tail` (`high`) |
| `ELQ-R114` | Limit dovhykh tyre (<= 2 na 150 sliv) | LLMs overuse em-dashes as a crutch for parenthetical padding; alternate commas, parentheses, and clean periods. | Putting 5 em-dashes inside a 100-word LinkedIn post. | `em_dash_overuse` (`high`) |
| `ELQ-R115` | Zaborona mekhanichnoyi triady prykmetnykiv i sliv-napovnyuvachiv | LLMs habitually group synonyms into threes ('fast, reliable, and scalable'; 'clarity, precision, and elegance') to sound thorough. | Repeating 'X, Y, and Z' abstract triads in every paragraph. | `rule_of_three_padding` (`medium`) |
| `ELQ-R116` | Zaborona bezimennykh posylan ('eksperty pohodzhuyutsya', 'chyslenni doslidzhennya') | Unattributed appeal to unnamed experts or 'numerous studies' fabricates consensus. | Writing 'Industry observers note that...' or 'Chyslenni doslidzhennya dovodyat...' | `weasel_vague_attribution` (`critical`) |
| `ELQ-R117` | Zaborona shablonnoho pidsumku ('Na zavershennya...', 'In conclusion,') | Human writers land their takeaway with concrete force rather than announcing 'In conclusion, it is clear that...' | Ending every short response with 'Overall, by leveraging X, teams can achieve success.' | `generic_conclusion_wrapup` (`high`) |
| `ELQ-R118` | Spysok zakhystu avtorskoho holosu (Protect-List) | Intentional brand terms, domain idioms, or quoted vocabulary in protect_terms must never be flagged or stripped as slop. | Blindly stripping an intentional book title or domain term because it contains a blacklisted word. | `protect_terms_respect` (`high`) |
| `ELQ-R119` | Invariant zberezhennya faktiv, tsyfr i zaperechen pry humanizatsiyi | Humanizing prose must never drop quantitative measurements, alter percentages, corrupt inline code, or flip negation polarity. | Rewriting 'Latency fell from 420 ms to 19 ms' into 'Latency improved significantly.' | `semantic_preservation` (`critical`) |
| `ELQ-R120` | Kilkisnyy porih shtuchnosti (0–100) do i pislya redaktury | Measure slop density, cadence variance, jargon, and structural compliance numerically before and after editing. | Declaring a draft 'humanized' by intuition alone. | `quantitative_audit_gate` (`high`) |

---

---

## Deep Reference

See the unabridged specification in [10-anti-ai-slop-and-synthetic-prose-firewall-deep-reference.md](../references/rules/10-anti-ai-slop-and-synthetic-prose-firewall-deep-reference.md).
