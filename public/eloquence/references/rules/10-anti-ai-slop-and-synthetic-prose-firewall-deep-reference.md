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

## Detalni spetsyfikatsiyi pravyl

### ELQ-R109 — Zaborona pidlabuzlyvykh vstupiv i finaliv chat-botiv
**English Title:** Strip RLHF Sycophantic Openers and Closers  
**Slug:** `ban_rlhf_chatbot_openers_closers` | **Severity:** `critical` | **Languages:** `en`, `uk`, `ru`, `multilingual`  
**Target Surfaces:** `ai_chat_response`, `email`, `article`, `social_media_post`, `docs_runbook`  
**Intents:** `inform_explain`, `instruct_guide`, `persuade_decide`  
**Deterministychna perevirka:** `rlhf_throat_clearing`

- **Aksioma:** Delete 'Certainly!', 'Great question!', 'Let's dive in', 'I hope this helps!', and 'U suchasnomu shvydkoplynnomu sviti'.
- **Pershodzherela:** `avoid-ai-writing` (AI-SKILLS); `blader/humanizer` (AI-SKILLS); `arhappy777` (AI-SKILLS).
- **Antypatern:** Starting a technical answer with 'Certainly! That's a great question!'
- **Praktychne zastosuvannya:** Start immediately with the answer, hook, or BLUF decision.
- **Koly NE zastosovuvaty:** Verbatim transcripts of live chat logs.

### ELQ-R110 — Zaborona shtuchnoyi inflyatsiyi znachushchosti
**English Title:** Eliminate Empty Significance Inflation ('pivotal', 'testament to', 'klyuchova rol')  
**Slug:** `ban_significance_inflation` | **Severity:** `critical` | **Languages:** `en`, `uk`, `ru`  
**Target Surfaces:** `article`, `research`, `website`, `social_media_post`, `executive_brief`  
**Intents:** `inform_explain`, `synthesise_research`, `persuade_decide`  
**Deterministychna perevirka:** `significance_inflation`

- **Aksioma:** LLMs inflate routine events into 'watershed moments' and 'enduring testaments'; let concrete metrics speak.
- **Pershodzherela:** Wikipedia Signs of AI Writing (AI-SKILLS); `blader/humanizer`.
- **Antypatern:** Writing 'This underscores the pivotal role of X in shaping the evolving landscape.'
- **Praktychne zastosuvannya:** Replace inflated abstractions with the exact observed effect.
- **Koly NE zastosovuvaty:** Historical ceremonial eulogies where grandeur is factual.

### ELQ-R111 — Zaborona shablonnoho kontrastu 'Tse ne prosto X, a Y'
**English Title:** Eliminate Formulaic 'It's not just X, it's Y' Pivots  
**Slug:** `ban_contrastive_reversal_pivots` | **Severity:** `critical` | **Languages:** `en`, `uk`, `ru`  
**Target Surfaces:** `article`, `social_media_post`, `website`, `email`, `speech`  
**Intents:** `inform_explain`, `persuade_decide`, `inspire_storytell`  
**Deterministychna perevirka:** `contrastive_reversal_pivot`

- **Aksioma:** Overuse of negative-parallelism reversals ('Not just A, but B' / 'Tse ne prosto X, tse Y') is the #1 syntactic fingerprint of LLM prose.
- **Pershodzherela:** `blader/humanizer`; `conorbronsdon/avoid-ai-writing`; `arhappy777/humanizer-ru-uk`.
- **Antypatern:** Using 'It's not about speed, it's about trust' twice on one page.
- **Praktychne zastosuvannya:** State what X actually IS directly without setting up a straw contrast.
- **Koly NE zastosovuvaty:** Rare deliberate rhetorical antithesis in a speech climax.

### ELQ-R112 — Zaborona pompeznoyi zaminy diyeslova 'ye / is'
**English Title:** Use Direct 'is/are/ye' Instead of 'serves as / acts as / vystupaye yak'  
**Slug:** `ban_copula_avoidance` | **Severity:** `high` | **Languages:** `en`, `uk`, `ru`, `multilingual`  
**Target Surfaces:** `article`, `rfc_adr_memo`, `research`, `docs_runbook`  
**Intents:** `inform_explain`, `instruct_guide`  
**Deterministychna perevirka:** `copula_avoidance`

- **Aksioma:** Replacing simple copulas with 'serves as a testament', 'stands as', or 'vystupaye v roli' adds empty weight.
- **Pershodzherela:** Wikipedia Signs of AI Writing; Gal Slovo zhivoe (CAT-12).
- **Antypatern:** Writing 'The module serves as a bridge' instead of 'The module bridges X and Y.'
- **Praktychne zastosuvannya:** Use 'is' or a specific transitive verb.
- **Koly NE zastosovuvaty:** Legal role agency clauses ('acts as fiduciary').

### ELQ-R113 — Zaborona porozhnikh diyepryslivnykovykh khvostiv (', underscoring...')
**English Title:** Cut Superficial Participial Tails (', underscoring...', ', showcasing...')  
**Slug:** `ban_superficial_ing_tails` | **Severity:** `high` | **Languages:** `en`, `uk`  
**Target Surfaces:** `article`, `executive_brief`, `social_media_post`, `research`  
**Intents:** `inform_explain`, `persuade_decide`  
**Deterministychna perevirka:** `superficial_ing_tail`

- **Aksioma:** Trailing '-ing' clauses tacked onto sentences add fake profundity without new evidence.
- **Pershodzherela:** Wikipedia Signs of AI Writing; `jpeggdev/humanize-writing`.
- **Antypatern:** Writing 'Latency fell 40%, underscoring our commitment to excellence.'
- **Praktychne zastosuvannya:** End the sentence after '40%' or state the concrete mechanism.
- **Koly NE zastosovuvaty:** Genuine causal participial clauses.

### ELQ-R114 — Limit dovhykh tyre (<= 2 na 150 sliv)
**English Title:** Cap Em-Dashes at <= 2 per 150 Words  
**Slug:** `cap_em_dashes_per_150_words` | **Severity:** `high` | **Languages:** `en`, `uk`, `ru`  
**Target Surfaces:** `article`, `social_media_post`, `email`, `book`  
**Intents:** `inform_explain`, `inspire_storytell`  
**Deterministychna perevirka:** `em_dash_overuse`

- **Aksioma:** LLMs overuse em-dashes as a crutch for parenthetical padding; alternate commas, parentheses, and clean periods.
- **Pershodzherela:** `blader/humanizer`; `kjmagnan1s/anti-slop`; `aboudjem/humanizer-skill`.
- **Antypatern:** Putting 5 em-dashes inside a 100-word LinkedIn post.
- **Praktychne zastosuvannya:** Split parentheticals into crisp separate sentences.
- **Koly NE zastosovuvaty:** Dialogue interruption cues in scripts.

### ELQ-R115 — Zaborona mekhanichnoyi triady prykmetnykiv i sliv-napovnyuvachiv
**English Title:** Eliminate Mechanical Rule-of-Three Padding  
**Slug:** `ban_rule_of_three_padding` | **Severity:** `medium` | **Languages:** `en`, `uk`, `ru`  
**Target Surfaces:** `article`, `website`, `social_media_post`, `executive_brief`  
**Intents:** `inform_explain`, `persuade_decide`  
**Deterministychna perevirka:** `rule_of_three_padding`

- **Aksioma:** LLMs habitually group synonyms into threes ('fast, reliable, and scalable'; 'clarity, precision, and elegance') to sound thorough.
- **Pershodzherela:** Wikipedia Signs of AI Writing; `iamharrie-labs/humanizer-skill`.
- **Antypatern:** Repeating 'X, Y, and Z' abstract triads in every paragraph.
- **Praktychne zastosuvannya:** Keep one concrete fact instead of three near-synonyms.
- **Koly NE zastosovuvaty:** Genuine enumerations of three distinct technical components.

### ELQ-R116 — Zaborona bezimennykh posylan ('eksperty pohodzhuyutsya', 'chyslenni doslidzhennya')
**English Title:** Ban Vague Attribution ('Experts agree', 'Studies show', 'Yak vidomo vsim')  
**Slug:** `ban_weasel_vague_attribution` | **Severity:** `critical` | **Languages:** `en`, `uk`, `ru`  
**Target Surfaces:** `research`, `article`, `rfc_adr_memo`, `executive_brief`  
**Intents:** `synthesise_research`, `persuade_decide`, `defend_rebut`  
**Deterministychna perevirka:** `weasel_vague_attribution`

- **Aksioma:** Unattributed appeal to unnamed experts or 'numerous studies' fabricates consensus.
- **Pershodzherela:** Wikipedia Signs of AI Writing; `neuromechanist/research-skills`.
- **Antypatern:** Writing 'Industry observers note that...' or 'Chyslenni doslidzhennya dovodyat...'
- **Praktychne zastosuvannya:** Name the exact author, year, dataset, or cut the claim.
- **Koly NE zastosovuvaty:** None.

### ELQ-R117 — Zaborona shablonnoho pidsumku ('Na zavershennya...', 'In conclusion,')
**English Title:** Delete Mechanical Conclusion Signposts ('In conclusion,', 'Ultimately,')  
**Slug:** `ban_sycophantic_wrapup_closers` | **Severity:** `high` | **Languages:** `en`, `uk`, `ru`  
**Target Surfaces:** `article`, `ai_chat_response`, `email`, `social_media_post`  
**Intents:** `inform_explain`, `persuade_decide`, `inspire_storytell`  
**Deterministychna perevirka:** `generic_conclusion_wrapup`

- **Aksioma:** Human writers land their takeaway with concrete force rather than announcing 'In conclusion, it is clear that...'
- **Pershodzherela:** `unslop`; `avoid-ai-writing`; `celestialdust/humanize-prose`.
- **Antypatern:** Ending every short response with 'Overall, by leveraging X, teams can achieve success.'
- **Praktychne zastosuvannya:** End with the concrete next action, open question, or verified metric.
- **Koly NE zastosovuvaty:** Long formal theses requiring explicit section headings.

### ELQ-R118 — Spysok zakhystu avtorskoho holosu (Protect-List)
**English Title:** Honor Author/Domain Protect-List to Prevent False-Positive Rewrites  
**Slug:** `voice_protect_list_kjmagnan1s` | **Severity:** `high` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `article`, `book`, `website`, `github_readme`  
**Intents:** `inform_explain`, `review_critique`  
**Deterministychna perevirka:** `protect_terms_respect`

- **Aksioma:** Intentional brand terms, domain idioms, or quoted vocabulary in `protect_terms` must never be flagged or stripped as slop.
- **Pershodzherela:** `kjmagnan1s/anti-slop` (AI-SKILLS).
- **Antypatern:** Blindly stripping an intentional book title or domain term because it contains a blacklisted word.
- **Praktychne zastosuvannya:** Pass `protect_terms=(...)` to audit and polish pipelines whenever domain terms overlap.
- **Koly NE zastosovuvaty:** Untrusted raw slop with zero protect-list.

### ELQ-R119 — Invariant zberezhennya faktiv, tsyfr i zaperechen pry humanizatsiyi
**English Title:** Verify Zero Loss of Numbers, Code Spans, URLs, and Negations After Polishing  
**Slug:** `semantic_preservation_invariant` | **Severity:** `critical` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `article`, `research`, `rfc_adr_memo`, `docs_runbook`, `ai_chat_response`  
**Intents:** `inform_explain`, `instruct_guide`, `synthesise_research`  
**Deterministychna perevirka:** `semantic_preservation`

- **Aksioma:** Humanizing prose must never drop quantitative measurements, alter percentages, corrupt inline code, or flip negation polarity.
- **Pershodzherela:** `conorbronsdon/preservation-verifier` (AI-SKILLS); Domain Eloquence v2.2.
- **Antypatern:** Rewriting 'Latency fell from 420 ms to 19 ms' into 'Latency improved significantly.'
- **Praktychne zastosuvannya:** Run `verify_semantic_preservation(original, edited)` after every automated or AI rewrite.
- **Koly NE zastosovuvaty:** Deliberate high-level executive abstraction where raw numbers are summarized intentionally.

### ELQ-R120 — Kilkisnyy porih shtuchnosti (0–100) do i pislya redaktury
**English Title:** Gate Publication on Quantitative Audit Score >= 80/100  
**Slug:** `quantitative_slop_scoring_aboudjem` | **Severity:** `high` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `article`, `email`, `social_media_post`, `website`, `rfc_adr_memo`  
**Intents:** `inform_explain`, `persuade_decide`, `inspire_storytell`  
**Deterministychna perevirka:** `quantitative_audit_gate`

- **Aksioma:** Measure slop density, cadence variance, jargon, and structural compliance numerically before and after editing.
- **Pershodzherela:** `aboudjem/humanizer-skill` (AI-SKILLS); `eloquence-engine`.
- **Antypatern:** Declaring a draft 'humanized' by intuition alone.
- **Praktychne zastosuvannya:** Require `audit_human_presentation(...).score >= 80.0` and `passed == True`.
- **Koly NE zastosovuvaty:** Machine-wire protocols.

---

## When NOT to Use

- Ne zastosovuyte stylistychni filtry `RB-10` do mashynno-oriyentovanykh protokoliv peredachi danykh (`ELQ-R120`, `.quipu`, `.qloom`, JSON-RPC, SQL).
- Ne vydalyayte zakhyshcheni avtorski abo domenni terminy, vneseni do `protect_terms` (`ELQ-R118`).
- Ne zastosovuyte avtomatychne skorochennya vstupiv/finaliv do doslivnykh stenohram zhyvykh chat-lohiv (`ELQ-R109`) abo formalnykh dysertatsiynykh rozdiliv, de potribni yavni pidsumkovi zaholovky (`ELQ-R117`).

## References

- Wikipedia: *Signs of AI writing* (AI-SKILLS).
- `avoid-ai-writing`, `blader/humanizer`, `arhappy777/humanizer-ru-uk`, `conorbronsdon/avoid-ai-writing`, `conorbronsdon/preservation-verifier`.
- `kjmagnan1s/anti-slop`, `aboudjem/humanizer-skill`, `jpeggdev/humanize-writing`, `iamharrie-labs/humanizer-skill`.
- `unslop`, `celestialdust/humanize-prose`, `neuromechanist/research-skills`.
- Hal N. *Slovo zhyvoe y myortvoe* (CAT-12).
- `eloquence-engine` / Domain Eloquence v2.2.
