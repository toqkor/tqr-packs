---
name: prompt-prism
description: Deterministically purify, decompose, and structure raw user prompts into wave-verified TQR execution specifications with zero LLM calls in <100 ms.
tags: [tqr, prompt-prism, preinvocation, orthography, eloquence, ste100, pause-effect, taxis, qloom, quipu, statefuzz]
status: stable
version: "1.0.0"
---

# Prompt Prism Skill (`v1.0.0`)

`prompt-prism` converts raw, hurried prompts into orthographically clean, structurally decomposed, wave-verified specifications using deterministic local TQR engines with zero LLM calls.

## Automatic `PreInvocation` Hook Mode

Registered first in `~/.config/tqr/hooks.json` via `~/src/tqr/scripts/prompt_prism_hook.py`:
- Intercepts new user prompts before `prompt-logger`, `gate0-sentinel`, and `parallel-orchestration-map`.
- Emits strict protojson `{"injectSteps": [{"systemMessage": {"systemMessage": "..."}}]}` under the `8,000`-char `hook_guard` ceiling.
- Deduplicates by `(conversationId, sha256)` so subagent wakeups and continuation turns exit in `~15 ms` with `{}`.
- Prefix any prompt with `!raw ` (or set `TQR_PROMPT_PRISM_DISABLE=1`) to bypass harmonization.

## 7-Stage Deterministic Pipeline (0 LLM Calls)

1. **Span Protection & Lexicon/Typo Repair**: Preserves `` `code` ``, fenced blocks, URLs, and paths; repairs ecosystem typos (`toqkor` -> `tqr`, `concurency-gate` -> `concurrency-gate`) and common Ukrainian typos (`promt` -> `prompt`, `-ovumu` -> `-ovomu`, `insturment*` -> `instrument*`).
2. **Orthography & Prose Polish (`orthography`, `eloquence`, `ste100`)**: Applies `orthography.linter.check_text(..., fix=True)`, `eloquence_engine.polisher.polish_prose`, and `audit_ste100`.
3. **Prosodic Topic Extraction & Decomposition (`pause-effect`)**: Extracts pause-anchored themes and cadence metrics; splits overloaded sentences into `Goal`, `Questions`, `Deliverables`, `Constraints`, and `Acceptance`.
4. **Rationale & Toulmin Wire (`rationale-engine`, `rostra`)**: Classifies `door_type` / `rigor_tier` and compresses the primary claim into a compact wire envelope.
5. **Known-First Routing & Chaining (`SmartCommandAdvisor`, `roster-engine`)**: Matches canonical CLIs, weaves, and specialist squads into an ordered execution chain.
6. **Waves, Bernstein & FSM Verification (`taxis`, `qloom`, `ConcurrencyGate`, `statefuzz`)**: Compiles non-overlapping waves, verifies `W_i ∩ W_j = ∅`, and fuzz-checks `Discovery -> Plan -> Execute -> Verify`.
7. **Sealed State & Gate-0 Guard (`quipu`, `gate0`, `hook_guard`)**: Seals the plan into a `QUIPU` cord, redacts secrets, and enforces `<= 8,000` chars.

## CLI Usage

```bash
python3 ~/.local/share/tqr/skills/prompt-prism/scripts/harmonize_prompt.py --text "..." --format diff
```
