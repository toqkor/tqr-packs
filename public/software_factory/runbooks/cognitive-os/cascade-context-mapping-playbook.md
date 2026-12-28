---
type: Runbook
title: "Runbook: Cascade Context Mapping (CCM) Standard"
description: "Progressive disclosure routing, router hierarchies, anti-patterns, and migration."
tags: [ccm, context-engineering, progressive-disclosure]
status: stable
generated: { by: "process:tqr-import-pipeline", at: "2026-10-20T07:40:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-10-20T07:40:00Z" }
stale_after: "2027-04-20"
ccm_layer: runbooks
domain: coding
subdomain: cognitive-os
tqr_version: "2026.10.20"
---

# Cascade Context Mapping (CCM)

> [!NOTE]
> **TL;DR:** Do not give an agent all project context at once — give it a *route to the right context*.
> CCM organizes repo documentation into cascading layers connected by references (not copies).
> The agent reads a short router, picks a skill, then loads *only* the standards/domain/entity/infra it needs, in that order — before searching the code.

---

## 1. Why CCM exists (the problem)

Two failure modes appear once a single `AGENTS.md` / `CLAUDE.md` / `GEMINI.md` grows:

1. **Context Explosion** — past a threshold, *more* context hurts. The agent cannot tell what is relevant *now*, mixes rules from different modules, and makes wrong assumptions (e.g. writing a test for module A but applying module B's conventions).
2. **Rule duplication** — the same rule gets copied into several skill files "for convenience." When it changes, one copy is updated and the others rot. The agent reads whichever file lands in context first — sometimes the stale one. Documentation itself becomes a source of bugs.

CCM fixes **both at once**: shrink context *and* remove duplication. Fixing only one leaves the other active (a small context still poisoned by a stale copy; a deduped tree still noisy if everything is read at once).

---

## 2. Core principles

| Principle | Meaning in CCM |
|---|---|
| **Single source of truth** | Every rule lives in exactly one file. Skills *link* to it, never copy it. |
| **Separation of concerns** | Each layer owns one kind of knowledge (procedure vs. standard vs. enterprise rule vs. infra). |
| **Just-in-time (JIT) loading** | Context is pulled at the moment a task needs it, not preloaded at session start. |
| **Manual RAG** | Retrieval via file structure + explicit links instead of a vector DB. Predictable context *before* search. No embeddings, no pipeline, no infra. |

CCM is not a framework. It is these known principles applied deliberately to agent knowledge.

---

## 3. The layer architecture

Each layer has one responsibility. Think **ownership matrix**: a new rule has exactly one correct home.

```
Root Router  (AGENTS.md / CLAUDE.md / GEMINI.md)   ← entry point, stable, short
   │  project description + skill map + navigation rules ONLY
   │
   ├─ Primary Skills        "how to do a task type" (API test, UI component, docs update)
   │      when to use · which standards to read · order of work · how to verify
   │      (references rules, never inlines them)
   │
   ├─ Shared Standards      cross-skill rules: TypeScript style, API contracts, test strategy
   ├─ Domain Rules          enterprise logic per product zone: auth, billing, notifications
   ├─ Entity Rules          per key entity: fields, relations, risks, common mistakes
   ├─ Infrastructure Notes  env, CI/CD, DBs, env vars — task-scoped, not a general README
   └─ Manual Commands       repeatable workflows: pre-push review, migration audit,
                            flaky-test analysis, release checklist (link standards, don't copy)
```

### Ownership rule
When a new rule appears, do **not** ask "where else should I copy this?" Ask:
1. **Who does it concern?** (task type → skill; cross-cutting → shared standard; enterprise zone → domain; one entity → entity; runtime → infra; workflow → manual command)
2. **How often does it change?** (stable → root/shared; volatile → closer to the artifact)
3. **Does it duplicate an existing rule?** (if yes → link, do not write)

---

## 4. The Cascade Rule (agent execution protocol)

This is the machine-actionable heart of CCM. An agent MUST follow this order for broad tasks:

```
root-router
  -> primary skill              (choose by task type)
  -> required context           (standards / domain / entity / infrastructure, via links only)
  -> related skills             (only if needed)
  -> targeted code search       (now the search space is already narrowed)
  -> implementation
  -> verification               (per the skill's "how to verify")
```

> [!IMPORTANT]
> **Exception — direct search first:** if the task names an exact file, class, method, endpoint, or error string, jump straight to code search.
> **Cascade first:** for broad requests like "how to add an API endpoint" or "how does billing flow work," always route before reading code.

The difference from a naive agent: a naive agent starts with a broad repo search and guesses relevance. CCM narrows the problem space *via documentation first*, then goes to code.

---

## 5. Reference directory layout

```
repo/
├─ AGENTS.md                      # Root Router (also symlink/alias CLAUDE.md, GEMINI.md)
├─ .ai/
│  ├─ skills/
│  │  ├─ add-api-endpoint.md      # Primary Skill
│  │  ├─ create-ui-component.md
│  │  ├─ write-api-test.md
│  │  └─ update-docs.md
│  ├─ standards/
│  │  ├─ typescript-style.md      # Shared Standards (single source of truth)
│  │  ├─ api-contracts.md
│  │  └─ test-strategy.md
│  ├─ domains/
│  │  ├─ authentication.md        # Domain Rules
│  │  ├─ billing.md
│  │  └─ notifications.md
│  ├─ entities/
│  │  ├─ user.md                  # Entity Rules
│  │  └─ invoice.md
│  ├─ infra/
│  │  ├─ ci-cd.md                 # Infrastructure Notes
│  │  └─ env-variables.md
│  └─ commands/
│     ├─ pre-push-review.md       # Manual Commands
│     └─ release-checklist.md
```

---

## 6. Template — Root Router (`AGENTS.md`)

Keep it short and stable. No checklists, no implementation templates.

```markdown
# Project: <name>
One-paragraph purpose. Microservice map if relevant.

## How to work here (navigation rules)
1. Identify task type, then open the matching skill in `.ai/skills/`.
2. Follow the skill's Required Context links. Do not read unrelated domains/entities.
3. Only search code after context is loaded, unless the task names an exact symbol/error.

## Skill map
- Add / change an API endpoint  -> .ai/skills/add-api-endpoint.md
- Build a UI component           -> .ai/skills/create-ui-component.md
- Write an API test             -> .ai/skills/write-api-test.md
- Update documentation          -> .ai/skills/update-docs.md
```

## 7. Template — Primary Skill

```markdown
# Skill: Add an API endpoint

## When to use
Task involves creating or modifying an HTTP endpoint.

## Required Context (read in order, links only)
1. ../standards/api-contracts.md
2. ../standards/typescript-style.md
3. ../domains/<relevant-domain>.md   # only the one that applies
4. ../infra/env-variables.md          # if new config is needed

## Steps
1. ... 2. ... 3. ...

## How to verify
- Contract tests pass
- Lint/type checks pass
- <task-specific assertion>
```

> [!TIP]
> The skill answers *when to use it, what to read, in what order, and how to verify* — and links every rule instead of restating it. That is what keeps the skill small enough to not blow up context.

---

## 8. Migration path — from one big `AGENTS.md`

| Step | Action | Why |
|---|---|---|
| 1 | Inventory current `AGENTS.md` + skills; tag each block as procedure / standard / domain / entity / infra / workflow | Reveals ownership |
| 2 | Move each block to its owning layer file | Separation of concerns |
| 3 | Find duplicated rules; keep one canonical copy, replace others with links | Single source of truth |
| 4 | Shrink root to description + skill map + navigation rules | Stable entry point |
| 5 | Rewrite skills as *routes* (links), not rule dumps | JIT loading |
| 6 | Add the Cascade Rule text (Section 4) to the root router | Enforces order |

---

## 9. Tool-specific entry points

| Tool | Root Router file | Notes |
|---|---|---|
| Claude / Claude Code | `CLAUDE.md` | Nested `CLAUDE.md` per subdir also works as sub-routers |
| Cursor | `AGENTS.md` / `.cursor/rules` | Point rules at the router; keep rules thin |
| Gemini CLI | `GEMINI.md` | Same cascade, same layer files |
| Codex | `AGENTS.md` | Verified by author across tools; pattern is tool-agnostic |
| Antigravity / others | `AGENTS.md` | Alias/symlink one canonical router; layers are plain Markdown |

Keep **one** canonical router and alias the rest so all tools share the same cascade.

---

## 10. Anti-patterns

- ❌ Copying a rule into two skills "for convenience" → guaranteed drift.
- ❌ A skill that inlines full standards + code examples → defeats JIT, re-inflates context.
- ❌ Root router holding checklists and templates → it stops being stable.
- ❌ Broad code search before routing → the exact problem CCM removes.
- ❌ Building a vector-DB RAG for a small/mid repo you can still structure by hand → unnecessary infra.

---

## 11. What changes in practice (reported outcomes)

The author reports (observational, not benchmarked):
- Agent confuses rules across modules far less often.
- Updating a rule in one place actually takes effect (no stale duplicate wins).
- Documentation is easier to maintain.
- **~2× fewer post-generation iterations** — the most tangible day-to-day effect.

CCM also generalizes beyond code: their test-case generator uses the same cascade over *product entities and enterprise logic* instead of agent instructions, with the same result (less noise, more precise generation).

---

## 12. Adoption checklist

- [ ] Root router is < ~1 screen: description + skill map + navigation rules only.
- [ ] Every rule exists in exactly one file (single source of truth).
- [ ] Skills reference standards/domains/entities by link, never by copy.
- [ ] Each skill states: when to use, required context (ordered), steps, how to verify.
- [ ] Domain/entity/infra files are loaded only when the task needs them.
- [ ] The Cascade Rule order is documented in the router.
- [ ] Direct-search exception is documented (exact symbol/error → skip routing).
- [ ] One canonical router; other tool files are aliases/symlinks.

---

## 13. Machine-readable summary (for agent ingestion)

```yaml
ccm:
  principle: "route to context, do not preload all context"
  fixes: [context_explosion, rule_duplication]
  rules:
    single_source_of_truth: "each rule in one file; skills link, never copy"
    separation_of_concerns: "each layer owns one knowledge type"
    jit_loading: "load context only when the task needs it"
  layers:
    root_router:   "entry point; short, stable; description + skill map + nav rules"
    primary_skill: "per task type; when/what-to-read/order/verify; links only"
    shared_standards: "cross-skill rules"
    domain_rules:  "enterprise logic per product zone"
    entity_rules:  "per key enterprise entity"
    infrastructure_notes: "task-scoped env/ci/db/vars"
    manual_commands: "repeatable workflows; link standards, don't copy"
  cascade_order:
    - root-router
    - primary-skill
    - required-context   # standards | domain | entity | infrastructure
    - related-skills     # optional
    - targeted-code-search
    - implementation
    - verification
  exceptions:
    direct_search_when: "task names exact file|class|method|endpoint|error-string"
  new_rule_placement_questions:
    - who_does_it_concern
    - how_often_does_it_change
    - does_it_duplicate_existing
```
