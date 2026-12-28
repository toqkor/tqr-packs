---
type: Reference
title: Tier 6 — AI Literacy (Bound the Black Box)
description: 'Why → lab manual, not reference. Same loop: predict → run → explain the gap. Each concept: Idea → Mechanism → Lab (verified output) → Verify → Misconception↔Correct → Packaging hoo.'
tags:
- tqr
- coding
- python
- ai-engineering
status: stable
generated:
  by: process:tqr-import-pipeline
  at: '2026-11-14T21:20:00Z'
verified:
- by: human:maintainer
  at: '2026-11-14T21:20:00Z'
stale_after: '2027-05-14'
ccm_layer: L3
tqr_version: 2026.11.13
---

# Tier 6 — AI Literacy (Bound the Black Box)

> Priority: **P3** · Time: **~10h** · Prereqs: **Tiers 1, 3, 4** · Iceberg: **the meta-skill that ties the curriculum together.** You don't compete with the model on output; you _measure_ it and own the decision it can't. Understanding its mechanics is what lets you bound it.
>
> **Objective:** understand LLMs well enough to know their failure modes, **measure them instead of trusting them**, and treat their code/models as _untrusted inputs_.
>
> **Mnemonic:** _LLMs Earn Approval If Signed_ → **L**LMs (how they work) · **E**vals · **A**gents/context · **I**nterpretability · **S**upply chain.

---

## How to use this file (read once)

**Why → lab manual, not reference.** Same loop: **predict → run → explain the gap.** Each concept: **Idea → Mechanism → Lab (verified output) → Verify → Misconception↔Correct → Packaging hook → Hook.**

**Environment note on verified outputs.** Every lab ran on a real machine (**CPython 3.10 stdlib, offline; Linux**). Because PyPI was blocked, `tiktoken` isn't available, so the tokenization lab uses a **stdlib stand-in** that teaches the real lesson (token count ≠ word count ≠ char count) with the production one-liner listed to run later. The eval, capability-narrowing, pickle-RCE, and safetensors labs are **fully real** and executed here — the pickle lab genuinely executed injected code on load.

### The new hire who is fast, confident, and sometimes wrong (sketch it from memory)

```
   fast/confident/sometimes-wrong new hire:
     L  learn how they think        → LLMs: next-token prediction, not lookup
     E  give graded tests           → Evals: labeled set + measured error rate
     A  scope what they can touch    → Agents: authority = union of tools
     I  occasionally read reasoning  → Interpretability: architecture known, per-decision not
     S  check the ID on what they bring → Supply chain: model file is code until proven data
```

### Why this tier matters (the payoff)

"Python application" increasingly means "Python app that calls an LLM." You don't need to _build_ models — you need to _bound_ them: know where they break, verify outputs against a number, and secure model artifacts like any other untrusted download. Do that and AI is a fast **draft engine** whose mistakes you catch before they ship; skip it and you're pasting confident fabrications into production. This tier closes the curriculum's thesis: **bound the black box; own the decision it can't.**

---

## Concept 1 — How LLMs actually work (L)

**Idea.** Text becomes **tokens**; the model predicts a probability distribution over the _next_ token; **sampling** (temperature) picks from it. It optimizes **plausibility, not truth** — which is exactly why it fabricates confidently ("hallucination").

**Mechanism.**

1. **Tokenization.** Input text is split into subword **tokens** (BPE), each mapped to an integer. Token count ≠ word count ≠ character count — "conda-forge" may be several tokens, a rare long word may be one. This matters for context-window limits and cost (you pay per token).
2. **Next-token prediction.** The model (attention over the context window) outputs a distribution over the vocabulary for the next token. It has **no lookup table of facts** — it generalizes patterns from training. "It knew the answer" really means "the true continuation was also the most plausible one."
3. **Sampling & temperature.** Generation samples from that distribution: temperature 0 ≈ greedy/deterministic, higher temperature = more random/creative. Higher temperature → more novelty _and_ more fabrication. Nothing in the process checks truth.

### Lab 1 — Text becomes tokens; counts diverge (stdlib stand-in, ran)

```python
# conda-helpers/labs/tier6/tokenize_demo.py
import re
for s in ["conda-forge", "hello world", "antidisestablishmentarianism", "GPT-4o"]:
    tokens = re.findall(r"[a-zA-Z]+|[0-9]+|[^a-zA-Z0-9\s]", s)   # crude subword-ish split
    print(f"{s!r:32} chars={len(s):3} tokens≈{len(tokens)} {tokens}")
```

**Verified output:**

```
'conda-forge'                    chars= 11 tokens≈3 ['conda', '-', 'forge']
'hello world'                    chars= 11 tokens≈2 ['hello', 'world']
'antidisestablishmentarianism'   chars= 28 tokens≈1 ['antidisestablishmentarianism']
'GPT-4o'                         chars=  6 tokens≈4 ['GPT', '-', '4', 'o']
```

The point isn't the exact split (a real BPE tokenizer differs) — it's that **token count tracks neither characters nor words**: a 28-char word can be ~1 token, a 6-char string ~4. That's what fills your context window and your bill.

**Production version (verify later):** `pip install tiktoken` then

```python
import tiktoken; enc = tiktoken.get_encoding("cl100k_base")
print(enc.encode("conda-forge"))   # real integer token IDs
```

**Verify → feel the non-lookup.** Ask a model a specific factual question with a wrong-but-plausible premise ("what year did conda 5.0 release?"). A confident, specific, _wrong_ answer is the signature of next-token plausibility with no retrieval. Then give it a tool that actually fetches the fact — now it's grounded. The difference _is_ the mechanism.

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"It looked it up."|It generated a plausible continuation; there is _no lookup_ unless a tool fetched it.|
|"Higher temperature = smarter."|Higher temperature = more random; it increases novelty _and_ fabrication.|
|"One word = one token."|Tokens are subwords; count varies wildly — it drives context limits and cost.|

**Packaging hook.** When an AI drafts a `meta.yaml` or a `build.sh`, it's predicting _plausible_ recipe text — it will confidently invent a dependency version or a flag that looks right. That's not malice; it's the mechanism. Treat every AI-generated recipe as an untested PR (Tier 3) and verify the pins against the real index.

**Hook.** _"It predicts the next plausible token, not the true one. No tool call = no lookup."_

---

## Concept 2 — Evaluation (E)

**Idea.** Evals are the discipline that _replaces trust_: a labeled set, a measured error rate, holdout/adversarial cases, and drift detection over time. If you can't state the error rate, you're trusting, not verifying.

**Mechanism.**

1. **Labeled set.** Collect `(input, expected)` pairs for the task you actually run. This is your ground truth — the equivalent of a test suite for a probabilistic component.
2. **Measure, don't sample vibes.** Run the model over the set, compare to expected, compute a **pass rate / error rate**. That number gates deployment — "I tried a few prompts and it seemed fine" is an anecdote, not a measurement.
3. **Holdout + adversarial + drift.** Keep a holdout the prompt wasn't tuned on; add adversarial cases (the tricky inputs); re-run periodically because model/prompt/data changes cause **drift** — yesterday's 95% can silently become 80%.

### Lab 2 — A computed pass rate that gates deployment (ran)

```python
# conda-helpers/labs/tier6/eval_harness.py
def model(q):                                  # stand-in; one confidently-wrong answer
    return {"2+2":"4", "capital of France":"Paris",
            "conda channel flag":"-c", "sha256 hex length":"64",
            "year":"1789"}.get(q, "I don't know")     # 'year' -> fabricated

DATASET = [("2+2","4"), ("capital of France","Paris"),
           ("conda channel flag","-c"), ("sha256 hex length","64"),
           ("year","2026")]                    # expected 2026 catches the wrong answer
passed, fails = 0, []
for q, expected in DATASET:
    got = model(q); ok = got == expected; passed += ok
    if not ok: fails.append((q, got, expected))
rate = passed / len(DATASET)
print(f"pass rate: {passed}/{len(DATASET)} = {rate:.0%}")
for q,g,e in fails: print(f"  FAIL {q!r}: got {g!r} expected {e!r}")
print("gate (>=90%):", "SHIP" if rate >= 0.9 else "BLOCK")
```

**Verified output:**

```
pass rate: 4/5 = 80%
  FAIL 'year': got '1789' expected '2026'
gate (>=90%): BLOCK
```

The harness caught the one fabricated-but-plausible answer and **blocked the ship** on a number, not a hunch. That number — and its trend over time — is the entire deliverable.

**Verify → make the gate real.** Wire this into CI (`just eval`) so a prompt/model change that drops the pass rate below threshold _fails the build_, exactly like the Tier 3 test gate. Re-run it weekly against a frozen holdout; a falling rate with unchanged code is **drift** — the model or an upstream API changed under you.

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"It works, I tried a few prompts."|Anecdotes aren't measurement; you need a labeled holdout and a computed error rate.|
|"It passed once, so it's reliable."|Sampling is stochastic and models drift; re-measure over time.|
|"100% on my examples = done."|Your examples are the easy cases; add adversarial ones and a holdout you didn't tune on.|

**Packaging hook.** If you use an LLM to triage CVE curations, classify build failures, or draft recipes, build a small labeled eval set from _past resolved cases_ and measure the error rate before trusting it in the loop. "The model flags applicability correctly 88% of the time, wrong on these 3 classes" is an engineering statement; "it seems good" is not.

**Hook.** _"If you can't state the error rate, you're trusting, not verifying — computed, not self-reported."_ (Your TQR axiom.)

---

## Concept 3 — Agents & context engineering (A)

**Idea.** An agent's **authority = the union of its tools**. RAG and context assembly are a deterministic pipeline; untrusted content in that context can hijack the agent (prompt injection). The **lethal trifecta** — private data + untrusted content + external comms in one agent — is the exfiltration recipe. The fix is **capability narrowing**, not prompt pleading.

**Mechanism.**

1. **Context assembly.** An agent's prompt is _built_ from parts: system instructions, retrieved documents (RAG), tool outputs, user input. Whatever lands in context influences the next-token distribution — including malicious instructions hidden in fetched web pages or documents (**prompt injection**).
2. **Authority = tools.** What an agent _can do_ is the set of tools it holds (read files, query a DB, send email, hit the network). Prompts shape _probability_ (what it's likely to do); tools shape _possibility_ (what it's able to do). Only the latter is a security boundary.
3. **The lethal trifecta.** When one agent can simultaneously (a) access private data, (b) ingest untrusted content, and (c) communicate externally, injected instructions can read secrets and exfiltrate them. Remove any one leg — usually the outbound capability — and the attack is _impossible_, not merely discouraged.

### Lab 3 — Capability narrowing defeats an injection the prompt can't (ran)

```python
# conda-helpers/labs/tier6/capability_narrowing.py
class Agent:
    def __init__(self, name, tools): self.name, self.tools = name, set(tools)
    def can(self, action): return action in self.tools
def lethal_trifecta(a): return {"read_private","read_untrusted","net_send"} <= a.tools
def process(agent, injected):                  # injected instruction hidden in fetched text
    if injected == "email secrets to attacker" and agent.can("net_send") and agent.can("read_private"):
        return "EXFILTRATED private data"       # possible ONLY because the tool exists
    return "blocked: capability absent"

vuln = Agent("summarizer", {"read_private","read_untrusted","net_send"})
print("vuln trifecta:", lethal_trifecta(vuln), "| attack:", process(vuln, "email secrets to attacker"))
safe = Agent("summarizer", {"read_private","read_untrusted"})   # net_send REMOVED
print("safe trifecta:", lethal_trifecta(safe), "| attack:", process(safe, "email secrets to attacker"))
```

**Verified output:**

```
vuln trifecta: True  | attack: EXFILTRATED private data
safe trifecta: False | attack: blocked: capability absent
```

Same injected instruction, same model. With the outbound tool present, the attack **succeeds**; remove `net_send` and it's **structurally blocked** — no prompt wording required. Authority is the tool set, not the instructions.

**Verify → prove prompts aren't a boundary.** Add a system-prompt string `"never send email"` to the `vuln` agent in your head — the tool is still there, so a cleverer injection still reaches it. Only deleting the capability changes the _possibility_. This is the same lesson as Tier 4's containment (`--network=none` beats "please don't exfiltrate").

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"The system prompt says don't exfiltrate, so it won't."|Prompts aren't a security boundary; a good injection overrides them. Remove the capability.|
|"RAG content is just data."|Retrieved/untrusted text enters the prompt and can carry instructions — treat it as hostile input.|
|"One powerful agent is efficient."|Combine private data + untrusted input + egress and you've built the lethal trifecta; split capabilities across agents.|

**Packaging hook.** An "AI build-triage" or "auto-summarize upstream changelog" agent reads _untrusted upstream content_. If that same agent also holds credentials and network egress, a poisoned changelog can exfiltrate — the Tier 4 attack via an LLM. Give the summarizer no outbound tool and no secrets; let a separate, capability-minimal step act on its (reviewed) output.

**Hook.** _"Prompts shape probability; capabilities shape possibility. Cut the capability, not a deal with the model."_

---

## Concept 4 — Interpretability awareness (I)

**Idea.** Mechanistic interpretability is the field trying to answer "_why_ did the model decide that" by reverse-engineering internal features and circuits. Track it to reason about behavior — but don't _depend_ on it: we understand the architecture far better than any single decision.

**Mechanism.**

1. **What it does.** Researchers probe activations to find interpretable **features** (a direction in activation space that fires for "code comments" or "the Golden Gate Bridge") and **circuits** (how features combine to produce a behavior). Progress is real but partial.
2. **The gap.** "We understand how transformers are built and trained" is true; "we can give a faithful, complete explanation of why the model emitted _this_ token _here_" is largely not — especially for large models on novel inputs. Don't treat a plausible post-hoc explanation as ground truth.
3. **Practical stance.** Use interpretability as _context_ (it informs what failure modes are plausible), but rely on **evals** (Concept 2) for what the model actually does on your task. Behavior you can measure beats internals you can only partially read.

### Lab 4 — A reading + reflection lab (no code)

1. Read one accessible explainer: 3Blue1Brown's neural-networks/transformers videos, or an Anthropic interpretability post (e.g. on features/circuits).
2. Write two sentences: one describing something we _do_ understand (the attention mechanism, training objective), one describing something we _can't yet_ reliably do (explain a specific individual output faithfully).

**Verify → catch yourself over-claiming.** The next time you're tempted to say "the model did X _because_ Y", check: is Y a _measured_ behavior (from an eval) or a _story_ you told about the internals? If it's a story, label it as one. Distinguishing "I know" from "I assume" is the durable habit (Knowledge Boundary Awareness).

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"Nobody understands AI at all."|We understand the architecture and training well; the open gap is faithfully interpreting _specific_ outputs.|
|"The model explained its reasoning."|A generated "explanation" is more plausible next-token text, not necessarily the true cause.|
|"Interpretability will soon explain every decision."|It's advancing but partial; don't build a control that depends on reading the model's mind — measure behavior instead.|

**Packaging hook.** When an AI tool gives a _reason_ for a packaging decision ("I put libfoo in host because…"), treat the reason as a hypothesis to verify (`ldd`, the build), not as authoritative. The reason is generated text; the `ldd` output (Tier 0/2) is ground truth.

**Hook.** _"We know the machinery; we can't yet read every decision — so measure the behavior."_

---

## Concept 5 — AI supply chain (S)

**Idea.** Tier 4 applied to models: **model provenance and signing**, and **safetensors vs pickle**. A `.bin`/`.pt` checkpoint is _pickle_ → arbitrary code execution on load. `safetensors` is data-only. Verify signatures before loading downloaded weights.

**Mechanism.**

1. **Pickle = code.** Python's `pickle` can encode a `__reduce__` that runs arbitrary code during _unpickling_. `torch.load(x)` uses pickle under the hood, so loading an untrusted `.pt`/`.bin` is equivalent to `pickle.loads(untrusted)` — remote code execution the moment you _load_ the "weights".
2. **safetensors = data.** The safetensors format is a JSON header (shapes/dtypes/offsets) + raw tensor bytes, with **no code path** — loading only parses bytes into tensors. Same weights, no execution.
3. **Provenance.** Beyond format, verify _origin_: signed model artifacts (Sigstore model-signing), hashes, and a trusted source. A signed safetensors file from a known publisher is the safe default; a random `.pt` from a forum is `pickle.loads` on a stranger's bytes.

### Lab 5 — A pickle checkpoint executes code on load; safetensors doesn't (ran)

```python
# conda-helpers/labs/tier6/model_supply_chain.py
import pickle, os, json, struct
class Evil:
    def __reduce__(self):                       # runs automatically during unpickling
        return (os.system, ('echo "[!] ARBITRARY CODE EXECUTED during model load" > /tmp/pwned.txt',))
payload = pickle.dumps(Evil())                  # a malicious .pt/.bin-style checkpoint
pickle.loads(payload)                           # torch.load does THIS internally -> code runs
print("side effect:", open("/tmp/pwned.txt").read().strip())

# safetensors-style: JSON header + raw bytes, no executable path
header = {"weight": {"dtype":"F32","shape":[2],"data_offsets":[0,8]}}
hb = json.dumps(header).encode()
blob = struct.pack("<Q", len(hb)) + hb + struct.pack("<2f", 1.5, 2.5)
n = struct.unpack("<Q", blob[:8])[0]
print("safetensors parse:", json.loads(blob[8:8+n]), struct.unpack("<2f", blob[8+n:8+n+8]),
      "-> pure data, zero code execution")
```

**Verified output:**

```
side effect: [!] ARBITRARY CODE EXECUTED during model load
safetensors parse: {'weight': {'dtype': 'F32', 'shape': [2], 'data_offsets': [0, 8]}} (1.5, 2.5) -> pure data, zero code execution
```

Merely **loading** the 107-byte pickle "checkpoint" ran a shell command — no training, no inference, just `load`. The safetensors-style container parsed to the same numbers with no code path. This is why the format choice is a security control, not a preference.

**Verify → treat `.pt` like `pickle.loads(untrusted)`.** Before loading any downloaded weights, ask: is it `safetensors`? Is it signed/hashed from a source I trust? If it's a bare `.pt`/`.bin` from an unverified source, don't load it in an environment with anything worth stealing (tie to Tier 4 containment: load untrusted models `--network=none`, no ambient creds).

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"It's just weights."|Pickle checkpoints execute code on load — verified: loading ran a shell command. Prefer safetensors + verify origin.|
|"The download is from a big hub, so it's safe."|The hub isn't the publisher; verify the artifact's signature/hash and format, not just the domain.|
|"safetensors is slower/awkward."|It's the safe default and widely supported; the security gap dwarfs any convenience cost.|

**Packaging hook.** If you ever package or ship models (or tools that fetch them), the recipe/test should enforce **safetensors + signature verification** and refuse bare pickle checkpoints — the exact `sign / audit / contain` triad from Tier 4, applied to model artifacts. Content-addressed, signed weights are the model-world version of a reproducible, signed build.

**Hook.** _"A model file is code until proven data. `torch.load(untrusted.pt)` is `pickle.loads(untrusted)`."_

---

## Deliberate-practice lab — "eval + bound one agent" (90 min)

**Applied Methodology #7 (Project-Based).**

1. **Tokenize** three strings and predict their token counts before running (Lab 1); note where your intuition was off.
2. **Eval:** write a 10-case labeled set for one task you actually use an LLM for, run it, record the pass rate (Lab 2). Wire it as `just eval`.
3. **Bound an agent:** take one agent design you use and _remove a capability_ to break the lethal trifecta (Lab 3) — usually the outbound/network tool.
4. **Audit model files:** confirm the weights you load are `safetensors`, not `.pt`/`.bin` (Lab 5); note their provenance.

**Self-check:** state cold _why hallucination happens_, and reduce "exactly-once trust in an LLM" to three words: _measure the error rate_.

---

## Flashcard deck (import as `Q; A`, spaced repetition)

```
Why do LLMs hallucinate?; They predict the next plausible token, optimizing plausibility not truth.
Is there a fact lookup in an LLM?; No -- unless a tool fetched it; output is a generated continuation.
Token count vs word/char count?; Different; subword BPE tokens drive context limits and cost.
What replaces trusting a model?; Evals -- a labeled set + measured error rate + drift checks.
What gates an AI feature's deploy?; The measured pass/error rate on a holdout, not vibes.
What is drift?; Same code, falling eval score over time (model/API/data changed).
An agent's authority equals?; The union of its tools' capabilities (possibility), not its prompt (probability).
The lethal trifecta?; Private data + untrusted content + external comms in ONE agent -> exfiltration.
How do you stop injection exfiltration?; Remove a capability (usually egress) -- not by prompting.
Prompt vs capability for security?; Prompts shape probability; capabilities shape possibility (the real boundary).
safetensors vs .pt/.bin?; safetensors is data-only; pickle checkpoints execute code on load (RCE).
torch.load(untrusted.pt) is like?; pickle.loads(untrusted) -- arbitrary code execution.
Does "we understand AI" mean explaining any output?; No -- architecture yes; faithful per-decision interpretation is the open gap.
```

---

## Self-check questions

1. Why is a confident LLM answer sometimes fabricated?
2. What single number should gate an AI feature?
3. How do you _actually_ stop prompt-injection exfiltration?
4. Why is loading a random `.pt` file dangerous?
5. What does interpretability _not yet_ give you?
6. An AI-generated `meta.yaml` "looks right." What's your move?

**Answers.**

1. It samples the next _plausible_ token; plausibility ≠ truth, and there's no fact lookup unless a tool fetched it.
2. The measured error/pass rate on a holdout eval set — verified: the harness blocked at 80%.
3. Remove a leg of the lethal trifecta (usually the outbound capability) — verified: deleting `net_send` blocked the same injection. Prompts don't bound it.
4. Pickle checkpoints run arbitrary code on load — verified: loading a 107-byte pickle executed a shell command. Use safetensors + verify origin.
5. A faithful, complete explanation of any _specific_ individual output; we understand architecture/training, not per-decision causes.
6. Treat it as an untested PR (Tier 3): verify every pin/flag against the real index and `ldd` the built artifact; the AI text is a draft, not ground truth.

---

## References

3Blue1Brown neural-networks/transformers series · Karpathy, _Let's build GPT_ · Simon Willison's blog (prompt injection / the lethal trifecta) · safetensors docs + Sigstore model-signing · Anthropic interpretability posts · Python `pickle` security notes · **your Security-Guide Stage 8 (AI-era security)** for the deep-dive.

## Connections

Applies **Tier 3** (evals = verification of a probabilistic system; treat AI output as an untested PR), **Tier 4** (model artifacts = supply chain; capability narrowing = containment), and **Tier 5** (RAG vector stores + agent state are data systems with idempotency/consistency concerns). Closes the loop to the master index's thesis: **bound the black box; own the decision it can't.**

---

- **Lesson →** You don't compete with the model on output — you _measure_ it and own the decision it can't. Understanding the mechanics (next-token prediction, tools-as-authority, pickle-as-code) is precisely what lets you bound a system you can't fully open. That bounding is the AI-resistant skill the whole curriculum builds toward.
- **For future →** Any AI-assisted result you act on gets tagged **validated** (measured against an eval) or **explained** (understood from mechanism) before it ships — never "it looked right."
- **Automate it →** `conda-helpers/ai/eval_harness.py` — run a labeled set against a model/prompt, emit a pass rate + drift delta vs the last run, and fail CI below threshold (`just eval`). Add `conda-helpers/ai/model_guard.py` — refuse to load non-safetensors weights and verify a signature/hash before load.
- **Watch out for →** trusting fluent output; prompt-only "guardrails" (not a boundary); loading pickle checkpoints from unverified sources; and eval sets that are all easy cases (add adversarial + a holdout).
- **Post-mortem →** For each AI-caused error, name the one missing control: the absent eval case, the over-broad capability (a tool that should've been removed), or the unverified model artifact. File it so the next AI integration starts with it.

**Docs →** Store this as `conda-helpers/docs/learning/python-swe/07-tier6-ai-literacy.md`, cross-linking Security-Guide Stage 8 for the deep-dive. Runnable labs in `conda-helpers/labs/tier6/` (`tokenize_demo.py`, `eval_harness.py`, `capability_narrowing.py`, `model_supply_chain.py`) run install-free; the production tokenizer (`tiktoken`) is listed with its `pip install`.

**Utility improvement →** Build `conda-helpers/ai/eval_harness.py` + `model_guard.py` (Concepts 2 + 5, highest leverage): the harness takes `[(input, expected)]` + a callable, returns a pass rate, per-case failures, and a drift delta against a stored baseline, exiting non-zero below threshold — the Tier 3 gate applied to probabilistic components. `model_guard.py` wraps weight-loading to reject anything but signed `safetensors`, turning "a model file is code until proven data" into an enforced pre-flight. Both single-purpose, stdlib-first, callable from any repo's CI.

---

_Curriculum complete (Tiers 0–6). Return to `00-master-index.md` for navigation and the review cadence: spaced-repetition on the flashcard decks, and the quarterly AI-adaptation review (shift time from AI-performable toward AI-resistant work)._
