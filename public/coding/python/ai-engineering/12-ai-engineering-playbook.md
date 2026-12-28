---
type: Reference
title: AI Engineering Playbook (2026)
description: Why → A reference for Phase 3 and after. Decision rules + smallest correct snippet for each part of the stack. Treats LLM output as untrusted input — never auto-merge without a ver.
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

# AI Engineering Playbook (2026)

> **Scope:** Building LLM-powered tools. Models, prompts, structured outputs, agents, evals, observability.

**Why →** A reference for Phase 3 and after. Decision rules + smallest correct snippet for each part of the stack. Treats LLM output as untrusted input — never auto-merge without a verification gate.

---

## Claude API: current models (May 2026)

| Model | Input ($/MTok) | Output ($/MTok) | Context | Use for |
|---|---|---|---|---|
| **Claude Opus 4.7** | $5 | $25 | 1M | Hard reasoning: multi-file refactor, architecture, complex debug |
| **Claude Sonnet 4.6** | $3 | $15 | 1M | **Default** for production workloads |
| **Claude Haiku 4.5** | $1 | $5 | 200K | Classification, routing, extraction, summarization |

- Output 5× input across all current models.
- **Prompt caching:** 90% off cached input (use for system prompts >2,048 tokens).
- **Batch API:** 50% off (offline workloads).
- US-only inference (`inference_geo: "us"`): 1.1× multiplier.
- **Opus 4.7 tokenizer change:** ~35% more tokens for same text vs 4.6. Recompute cost models before migrating.

Canonical: https://platform.claude.com/docs/en/about-claude/pricing

### Routing strategy

```python
# conda-helpers/ai/claude_router.py
# Why: cut ~30-40% cost vs Sonnet-only by routing to right tier
TIERS = {
    "classify": "claude-haiku-4-5",
    "extract":  "claude-haiku-4-5",
    "summarize":"claude-haiku-4-5",
    "default":  "claude-sonnet-4-6",
    "reason":   "claude-opus-4-7",
    "refactor": "claude-opus-4-7",
}

def model_for(task_class: str) -> str:
    return TIERS.get(task_class, TIERS["default"])
```

---

## Structured outputs (Pydantic)

**Native support across:** Anthropic (GA on 4.5+ family), OpenAI (Strict Mode since Aug 2024), Google Gemini, Cohere, xAI. Local: Ollama, vLLM, SGLang via grammar-based constrained decoding.

```python
# pet-project/cve_triage/schemas.py
# Why: extra='forbid' catches LLM hallucinations of unexpected fields
from pydantic import BaseModel, Field, ConfigDict

class CurationDraft(BaseModel):
    model_config = ConfigDict(extra='forbid')
    cve_id: str = Field(description="CVE identifier, e.g., CVE-2024-1234")
    rationale: str = Field(description="One paragraph reasoning")  # reasoning BEFORE answer
    affected: list[str] = Field(description="package@version specs")
    confidence: float = Field(ge=0, le=1)
```

**Rules:**
1. **Reasoning-first field order** — LLMs generate left-to-right, so put `rationale` before `affected`.
2. **Descriptive `Field(..., description=...)`** — descriptions go into the JSON Schema sent to the model.
3. **Nesting ≤ 2–3 levels.**
4. **One schema per task.**
5. **Refusals bypass schemas** — always check `stop_reason` / `finish_reason`.

Libraries:
- **Pydantic AI** — Tool / Native / Prompted output modes; FastAPI-style; matches maintainer's stack.
- **Instructor** — 15+ providers.
- **LangChain `PydanticOutputParser`** — only if already in LangChain.

---

## MCP (Model Context Protocol)

**Status (May 2026):** Donated to Linux Foundation Agentic AI Foundation (Dec 2025). 97M monthly SDK downloads, 10k active servers. Transports: stdio (local) + Streamable HTTP. Auth: OAuth 2.1 (June 2025 spec).

### When to use

| Scenario | MCP server? |
|---|---|
| Expose conda graph queries to any AI client | **Yes** |
| Expose internal tool to Claude Code / Cursor | **Yes** |
| Expose to single FastAPI client | No — direct call |
| Tool changes every deploy | Reconsider — MCP servers should be reasonably stable |

### Code-execution-with-MCP pattern (Anthropic, Nov 2025)

For agents with many tools: instead of putting all tool definitions in context, the agent **writes code to call MCP servers on demand**. Reduces context bloat dramatically.

Source: https://www.anthropic.com/engineering/code-execution-with-mcp

---

## Agent orchestration

**2026 landscape:**

| Framework | Best for | Verdict |
|---|---|---|
| **LangGraph** (1.0 stable Oct 2025) | Stateful workflows w/ branching, HITL, durable execution | **#1 for complex stateful** |
| **Claude Agent SDK** | Anthropic-native; hooks, MCP, skills, subagents | Powers Claude Code; rising |
| **LlamaIndex Workflows** | Event-driven, retrieval-heavy; anyio under the hood | RAG-first agents |
| **Pydantic AI** | Typed agents w/ DI | **Best fit for maintainer's stack** |
| **Plain Python + MCP** | Simple workflows | Increasingly viable |
| CrewAI / AutoGen | Role-based / research multi-agent | Skip for infra work |

**LangChain "main" verdict:** skip. Use LangGraph for orchestration.

Quote from LlamaIndex CEO Jerry Liu (VentureBeat 2026, opinion): "There's less of a need for frameworks to actually help users compose these deterministic workflows."

**Cross-Paradigm Implementation:** build the same workflow in plain Python + Pydantic first, then in LangGraph. Learn what the framework abstraction actually buys you.

---

## Evaluation infrastructure

**Combo for maintainer:** Inspect AI + promptfoo + Langfuse.

| Framework | Best for | License |
|---|---|---|
| **Inspect AI** (UK AISI, v0.3.130+) | Rigorous capability/safety; 200+ tasks; Task → Solver → Scorer; sandboxing | MIT |
| **promptfoo** | CLI-first regression + red-team in CI/CD; YAML; 50+ vuln types | MIT (acquired by OpenAI Mar 9, 2026; still OSS) |
| **LangSmith** | LangChain/LangGraph ecosystem | Developer free 5k traces; Plus $39/seat/mo |
| **DeepEval** | Pytest-style metric coverage; 30+ metrics; built-in MMLU/HumanEval | OSS |

```yaml
# pet-project/evals/promptfoo.yaml
# Why: regression - prompt change must not drop accuracy on golden set
prompts: [prompts/cve_triage_v3.md]
providers: [anthropic:claude-sonnet-4-6]
defaultTest:
  assert:
    - {type: latency, threshold: 5000}
tests:
  - vars: {cve_report: file://golden/cve-2024-1234.txt}
    assert:
      - type: javascript
        value: output.affected.includes("openssl@3.0.0")
      - type: llm-rubric
        value: rationale references the actual vulnerability mechanism
```

```python
# pet-project/evals/inspect_task.py
# Why: Inspect's Task/Solver/Scorer gives reproducible eval runs
from inspect_ai import Task, task
from inspect_ai.dataset import json_dataset
from inspect_ai.scorer import match
from inspect_ai.solver import generate

@task
def cve_triage():
    return Task(
        dataset=json_dataset("golden/cves.jsonl"),
        solver=[generate()],
        scorer=match(),
    )
```

**Judgment skill:** what to evaluate (correctness, latency, cost, harmlessness, expert-agreement) and what trade-offs.

---

## LLM observability

| Tool | Architecture | Sweet spot |
|---|---|---|
| **Langfuse v3** (MIT, YC W23) | OTel-native; ClickHouse; self-host free; Cloud 50k obs/mo free | **Recommended:** framework-agnostic, OTel-native, 10× LangSmith free tier |
| **Arize Phoenix** | OTel + OpenInference; LLM-as-judge built-in | Self-host + native OTel/OpenInference |
| **Helicone** (YC W23) | Proxy/gateway (1-line `baseURL` change); 50-80ms latency | Fastest time-to-value |
| **OTel `gen_ai` semconv** | Status: **"Development"** (May 2026) | Pin to spec version; expect renames |

```python
# pet-project/observability/langfuse_setup.py
# Why: OTel-native; one initialization, all Claude calls traced
from langfuse import Langfuse
from langfuse.decorators import observe
import os

os.environ["LANGFUSE_PUBLIC_KEY"] = "..."
os.environ["LANGFUSE_SECRET_KEY"] = "..."

@observe()
def triage(cve_report: str) -> str:
    # client.messages.create(...) call is auto-traced
    ...
```

OTel gen_ai semconv URL: https://opentelemetry.io/docs/specs/semconv/gen-ai/ — pin to a specific version in code; attribute names may change.

---

## Prompt engineering essentials

1. **XML tags for structured prompts** — Claude responds best to `<context>`, `<task>`, `<example>` blocks.
2. **Few-shot > abstract instructions.**
3. **Reasoning fields before answer fields** in any structured output.
4. **Versioned prompts in files.** Never inline. `prompts/cve_triage_v{N}.md`.
5. **Extended thinking** (Claude 4.5+) — thinking tokens billed as output; useful for hard reasoning.
6. **Always handle refusals explicitly** (`stop_reason == "refusal"`).

Canonical: https://docs.claude.com/en/docs/build-with-claude/prompt-engineering/overview

---

## RAG patterns (2026)

- **Hybrid retrieval** (BM25 + dense) by default.
- **Rerankers** (Cohere Rerank, Voyage) consistently improve precision.
- **LlamaIndex** remains retrieval-depth leader; combine with **LangGraph** for orchestration.
- **Code-execution-with-MCP** reduces context bloat when many tools needed.

---

## Guardrails

1. **Pydantic validation on every output.** Schemas catch hallucinated fields.
2. **`extra='forbid'`** in `ConfigDict`.
3. **Refusal detection** before schema parsing.
4. **Human-in-the-loop for irreversible actions** (commit, deploy, delete).
5. **Cost circuit breaker** — abort if cumulative cost per task exceeds threshold.
6. **Content safety pre-filter** before sending to model (especially user-provided input).

---

## Decision table

| Question | Default |
|---|---|
| Which Claude model? | Sonnet 4.6; route up to Opus 4.7 for hard reasoning, down to Haiku 4.5 for classification |
| Structured outputs? | Pydantic + `extra='forbid'` + reasoning-first fields |
| Agent framework? | Plain Python first; LangGraph if state demands it; Pydantic AI for typed agents |
| Eval framework? | Inspect AI + promptfoo in CI |
| Observability? | Langfuse (self-host free) |
| Tool integration? | MCP server |
| Prompt versioning? | Files in `prompts/` |
| Refusal handling? | Always check `stop_reason` |

---

## Closing sections

**Lesson →** AI engineering is not "I prompted ChatGPT." It's versioned prompts + Pydantic-validated outputs + evals in CI + observability + human-in-loop guardrails. That stack is the durable skill that outlasts any specific model generation.

**For future →** When new Claude families ship (Opus 5, etc.), update routing thresholds and re-run the eval suite. The router becomes more valuable as models proliferate.

**Automate it →** `conda-helpers/ai/eval_runner.py` — wraps Inspect AI + promptfoo into one `make eval` command that runs both and merges reports.

**Watch out for →**
1. Skipping prompt versioning. "It was working yesterday" with no diff is unfixable.
2. Skipping refusal handling. Schemas don't help when the model refuses.
3. Adopting a framework before understanding the underlying loop.
4. Trusting an unmeasured agent. Without evals you have a demo, not a system.
5. Forgetting `extra='forbid'` — models will hallucinate fields and Pydantic will silently accept them.

**Post-mortem →** When an LLM-powered feature regresses in prod: prompt version diff? Schema validation enabled? Refusal handling present? Cost circuit breaker tripped? Each is a Phase 3 deliverable.

**Utility improvement →** `conda-helpers/ai/{claude_router.py, eval_runner.py, prompt_loader.py, langfuse_setup.py}`.

**Docs →** This playbook lives at `~/leadership/docs/reference/12-ai-engineering-playbook.md`.
