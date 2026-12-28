---
type: Runbook
title: "Runbook: Master AI Prompt for Python Pedagogy"
description: "Diátaxis framework, Fowler catalog pattern, OWASP, NIST, Twelve-Factor."
tags: [coding, pedagogy, prompt-engineering, playbook]
status: stable
generated: { by: "process:tqr-import-pipeline", at: "2026-10-20T07:40:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-10-20T07:40:00Z" }
stale_after: "2027-04-20"
ccm_layer: runbooks
domain: coding
subdomain: refactoring
tqr_version: "2026.10.20"
---

# Research Report: Designing a Master AI Prompt for a Python / Software / Security / Refactoring Learning Playbook

## Executive summary

This report distills findings from ~40 targeted searches across authoritative primary sources (Diátaxis, Divio, Refactoring.Guru, OWASP, MITRE CWE, SEI CERT, NIST SSDF, Microsoft SDL, Google SRE Book, Google Style Guides, PEPs, Heroku 12-Factor, Anthropic prompt-engineering docs, and the canonical books by Fowler, Ramalho, Slatkin, Percival/Gregory, Hunt/Thomas, Martin) and produces:

1. A synthesized design for a modular Markdown "playbook" that is simultaneously (a) a Diátaxis-compliant reference, (b) a catalog in the Refactoring-Guru / Fowler style, (c) a security cheat-sheet in the OWASP mold, and (d) an atomic / Zettelkasten-friendly knowledge base.
2. A canonical per-topic entry schema that unifies the fields used by CWE, OWASP Cheat Sheets, Fowler's refactorings, and pedagogical techniques (Bloom's, Feynman, worked examples, dual coding).
3. One primary master prompt plus three variants (single-topic, domain outline, audit/review) that are directly usable with Claude, ChatGPT, or Gemini.
4. Explicit rationale for every structural element, each tied to the sources researched.

---

## Part 1 — What leading references actually do (pattern analysis)

### 1.1 Diátaxis / Divio documentation framework
Diátaxis (created by Daniele Procida, adopted by Canonical, Python, Django, LangChain, etc.) splits docs into four distinct user-need quadrants — **Tutorials** (learning), **How-to guides** (problem-solving), **Reference** (information), **Explanation** (understanding) — and insists these be kept separate but cross-linked ([diataxis.fr](https://diataxis.fr/), [diataxis.fr/start-here](https://diataxis.fr/start-here/), [docs.divio.com](https://docs.divio.com/documentation-system/), [Ubuntu](https://ubuntu.com/blog/diataxis-a-new-foundation-for-canonical-documentation)). A playbook for senior developers is primarily **Reference + Explanation**, with embedded How-to fragments; pure Tutorials belong in separate assets. Reference should "mirror the structure of the thing it describes" ([diataxis.fr](https://diataxis.fr/start-here/)).

### 1.2 Refactoring.Guru / Fowler catalog pattern
Fowler's *Refactoring* (2nd ed., 2018) uses a rigid five-field schema for every refactoring: **Name → Sketch → Motivation → Mechanics → Example** ([martinfowler.com](https://martinfowler.com/books/refactoring.html), [Medium review of the 2nd edition](https://forsethingvild.medium.com/book-review-is-martin-fowlers-refactoring-still-relevant-d724c146f774)). Smells are grouped into taxonomic buckets — *Bloaters, Object-Orientation Abusers, Change Preventers, Dispensables, Couplers* ([Refactoring.Guru catalog](https://refactoring.guru/refactoring/smells), [Bloaters](https://refactoring.guru/refactoring/smells/bloaters)). Each smell cross-links to the refactorings that remediate it (e.g., Long Method → Extract Method, Long Parameter List → Introduce Parameter Object) ([Industrial Logic cheatsheet](https://www.industriallogic.com/blog/smells-to-refactorings-cheatsheet/)). This **bidirectional problem↔solution linking** is the single most valuable structural idea in the catalog.

### 1.3 OWASP Cheat Sheet Series, ASVS, and Top 10
The OWASP Cheat Sheet Series is "documentation-as-code" — 91+ Markdown files with a prescribed structure: introduction + key bullet points, no separate TOC (auto-generated), US English, simple language, links external rather than inlining academic discussion ([OWASP CONTRIBUTING.md](https://github.com/OWASP/CheatSheetSeries/blob/master/CONTRIBUTING.md), [cheatsheetseries.owasp.org](https://cheatsheetseries.owasp.org/)). OWASP ASVS v5.0 (May 2025) has ~350 requirements in 17 chapters, using a `<chapter>.<section>.<requirement>` identifier and three Verification Levels (L1 opportunistic, L2 standard, L3 advanced) ([OWASP ASVS project](https://owasp.org/www-project-application-security-verification-standard/), [Codific overview](https://codific.com/owasp-asvs-a-comprehensive-overview/)). OWASP Top 10 (2021) reorganized categories around *root cause* rather than symptom (e.g., "Cryptographic Failures" instead of "Sensitive Data Exposure"), with A01 Broken Access Control now #1 ([owasp.org/Top10/2021](https://owasp.org/Top10/2021/A00_2021_Introduction/)). Cheat sheets cross-index to Top 10 and ASVS through dedicated index files ([IndexTopTen](https://cheatsheetseries.owasp.org/IndexTopTen.html), [IndexASVS](https://cheatsheetseries.owasp.org/IndexASVS.html)).

### 1.4 MITRE CWE
CWE entries form a hierarchy with four structural types — **View, Category, Weakness, Compound Element** — and three abstraction levels: **Pillars → Classes → Bases → Variants** ([MITRE/NVD](https://nvd.nist.gov/vuln/categories), [IPA overview](https://www.ipa.go.jp/en/security/vulnerabilities/cwe.html), [Apiiro glossary](https://apiiro.com/glossary/common-weakness-enumeration/)). Each CWE entry carries fixed fields: Description, Likelihood of Exploit, Common Consequences, Potential Mitigations, Demonstrative Examples, and cross-references to CVE instances. CWE is the underlying taxonomy that links OWASP Top 10 categories to concrete CVEs ([Orca glossary](https://orca.security/glossary/cwe/)).

### 1.5 SEI CERT coding standards
Each CERT rule has a stable structure: **unique identifier (e.g., EXP34-C) in the title → rule statement → noncompliant code example(s) → compliant solution(s) → risk assessment (Severity × Likelihood × Remediation Cost → Priority L1/L2/L3)** ([SEI CERT C 2016 PDF](http://chenweixiang.github.io/docs/SEI_CERT_C_Coding_Standard_2016_Edition.pdf), [LDRA overview](https://ldra.com/sei-cert/), [Parasoft](https://www.parasoft.com/solutions/cert/)). The paired noncompliant/compliant code is the field that delivers the most teaching value per token.

### 1.6 NIST Secure Software Development Framework (SP 800-218)
SSDF 1.1 organizes practices into four outcome-based groups — **PO (Prepare the Organization), PS (Protect the Software), PW (Produce Well-Secured Software), RV (Respond to Vulnerabilities)** — each with Practices, Tasks, Notional Implementation Examples, and References ([NIST CSRC SSDF](https://csrc.nist.gov/projects/ssdf), [NIST SP 800-218 PDF](https://nvlpubs.nist.gov/nistpubs/specialpublications/nist.sp.800-218.pdf), [Aikido summary](https://www.aikido.dev/learn/compliance/compliance-frameworks/nist-ssdf)). The field "Notional Implementation Examples" is directly borrowable for a playbook entry.

### 1.7 Microsoft SDL + STRIDE + PASTA
Microsoft SDL has five core phases (Requirements → Design → Implementation → Verification → Release) plus two supporting activities and 10 practices ([Microsoft Learn SDL](https://learn.microsoft.com/en-us/compliance/assurance/assurance-microsoft-security-development-lifecycle), [microsoft.com/securityengineering/sdl](https://www.microsoft.com/en-us/securityengineering/sdl)). STRIDE enumerates six threat categories (Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, Elevation of Privilege), each mapping to a CIA+ property ([Wikipedia STRIDE](https://en.wikipedia.org/wiki/STRIDE_model), [Microsoft Learn](https://learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool-threats)). PASTA (Process for Attack Simulation and Threat Analysis) is a seven-stage risk-centric methodology, more enterprise-aligned than STRIDE ([threat-modeling.com](https://threat-modeling.com/pasta-threat-modeling/), [VerSprite](https://versprite.com/cybersecurity-listings/offsec/pasta-threat-modeling/)). The **six-category enumeration pattern of STRIDE** is an ideal fit for a Markdown "threat modeling cheat sheet" entry.

### 1.8 Google SRE book and style guides
The SRE book ([sre.google TOC](https://sre.google/sre-book/table-of-contents/)) is organized into four sections — Introduction, Principles, Practices, Management — with short, essay-style chapters. Google's Python Style Guide ([google.github.io/styleguide/pyguide](https://google.github.io/styleguide/pyguide.html)) organizes rules into "Language Rules" and "Style Rules", each with a *Decision / Pros / Cons* table — a compact schema worth emulating.

### 1.9 Twelve-Factor App
Twelve-Factor is a flat enumeration of 12 principles (Codebase, Dependencies, Config, Backing services, Build/release/run, Processes, Port binding, Concurrency, Disposability, Dev/prod parity, Logs, Admin processes) ([12factor.net](https://12factor.net/), [Red Hat](https://www.redhat.com/architect/12-factor-app)). It shows the value of a **short, numbered, memorable enumeration** as a learning anchor.

### 1.10 Books that inform atomic entries
- **Fluent Python** 2e (Ramalho, 2022): chapter parts are "What's New in This Chapter → concept → examples → Chapter Summary → Further Reading" ([O'Reilly](https://www.oreilly.com/library/view/fluent-python-2nd/9781492056348/)).
- **Effective Python** 3e (Slatkin, 2025): 125 "Items", each a self-contained atomic lesson ending with a **"Things to Remember"** bullet list ([effectivepython.com](https://effectivepython.com/)).
- **Architecture Patterns with Python** (Percival & Gregory): each chapter introduces one pattern with a running example and tests first ([cosmicpython.com](https://www.cosmicpython.com/book/preface.html)).
- **Pragmatic Programmer** 20th ed.: 100 numbered Tips, each with a short name and a one-line principle ([pragprog.com/tips](https://pragprog.com/tips/)).
- **PEP 20** (Zen of Python) — 19 aphorisms guiding language design; useful as cross-references ([peps.python.org/pep-0020](https://peps.python.org/pep-0020/)).

### 1.11 Zettelkasten / atomic notes
Core principles: **one idea per note (atomicity), unique identifier, explicit bidirectional links, connection over collection, written in your own words** ([zettelkasten.de guide](https://zettelkasten.de/atomicity/guide/), [zettelkasten.de principle](https://zettelkasten.de/posts/principle-of-atomicity-difference-between-principle-and-implementation/)). Adobe summary: "Each note captures exactly one idea … Limiting each note to a single concept improves retrieval dramatically" ([Adobe](https://www.adobe.com/acrobat/resources/zettelkasten-method.html)). This is the principle that makes the playbook *usable* rather than just *readable*.

### 1.12 Pedagogical frameworks
- **Bloom's Taxonomy (revised 2001)**: Remember → Understand → Apply → Analyze → Evaluate → Create ([Simply Psychology](https://www.simplypsychology.org/blooms-taxonomy.html), [Wikipedia](https://en.wikipedia.org/wiki/Bloom's_taxonomy)). Each topic should explicitly target the upper levels for senior developers (Analyze, Evaluate, Create).
- **Feynman Technique**: four steps — pick concept → teach it in simple terms (child/new student) → identify gaps → simplify and analogize ([fs.blog](https://fs.blog/feynman-learning-technique/), [University of York](https://subjectguides.york.ac.uk/study-revision/feynman-technique)). Embed as a mandatory "ELI10 / plain-language" field.
- **Worked-example effect** (Sweller, Cognitive Load Theory): for novices, studying complete worked examples beats unguided problem-solving — reduces extraneous cognitive load ([Wikipedia](https://en.wikipedia.org/wiki/Worked-example_effect), [Taylor & Francis](https://www.tandfonline.com/doi/full/10.1080/01443410.2023.2273762)). Justifies generous before/after code examples.
- **Dual coding** (text + visual): admonition blocks, diagrams, and ASCII sketches supplement prose.

### 1.13 Markdown / knowledge-base conventions
- **YAML front-matter** is standard in Hugo, MkDocs, Obsidian, Jekyll, Docusaurus ([gohugo.io](https://gohugo.io/content-management/front-matter/), [WunderTech Obsidian guide](https://www.wundertech.net/yaml-front-matter-in-obsidian/)). Typical keys: `title, id, date, tags, aliases, status, difficulty`.
- **Admonition blocks**: MkDocs Material supports `note, abstract, info, tip, success, question, warning, failure, danger, bug, example, quote` using `!!! type "Title"` syntax ([squidfunk.github.io](https://squidfunk.github.io/mkdocs-material/reference/admonitions/)); GitHub supports `[!NOTE] [!TIP] [!IMPORTANT] [!WARNING] [!CAUTION]` ([MarkdownTools](https://blog.markdowntools.com/posts/markdown-admonitions-callouts-complete-guide)). Both should be supported simultaneously with a portable fallback.
- **Consistent heading hierarchy**: max three levels (ATX `#`, `##`, `###`) mirrors Canvas/Slack and OWASP conventions.
- **Cross-linking**: both wiki-style `[[topic-id]]` (Obsidian) and Markdown `[text](./topic-id.md)` should be supported.

### 1.14 Anthropic prompt-engineering guidance
Claude is fine-tuned to recognize XML tags as structural separators; recommended pattern is **role + task + context wrapped in named XML tags (`<role>`, `<task>`, `<context>`, `<instructions>`, `<examples>`, `<output_format>`)** with nesting and consistent naming ([Anthropic docs on XML tags](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/use-xml-tags), [Anthropic prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)). Other proven techniques: prefill the response, ask for step-by-step `<thinking>`, allow "I don't know", and include explicit "anti-hallucination" instructions ([AWS prompt-engineering post on Claude](https://aws.amazon.com/blogs/machine-learning/prompt-engineering-techniques-and-best-practices-learn-by-doing-with-anthropics-claude-3-on-amazon-bedrock/), [PromptLayer](https://blog.promptlayer.com/prompt-engineering-with-anthropic-claude-5399da57461d/)). Chain-of-Thought prompting remains the strongest reasoning booster ([IBM CoT](https://www.ibm.com/think/topics/chain-of-thoughts), [Prompting Guide](https://www.promptingguide.ai/techniques/cot)).

---

## Part 2 — The synthesized per-topic entry schema

The schema below is a union of the most-used fields from CWE, OWASP cheat sheets, Fowler's refactorings, CERT rules, SSDF, Diátaxis reference sections, and atomic-note best practices. Each field is mapped to the source that justifies it.

### Required fields (every topic)

| Field | Purpose | Source precedent |
|---|---|---|
| YAML front-matter (`id`, `title`, `domain`, `tags`, `difficulty`, `bloom_levels`, `status`, `related`, `standards_refs`, `last_reviewed`) | Atomic identification and linking | Hugo / Obsidian / MkDocs conventions |
| **TL;DR** (≤ 3 sentences) | Fast-scan summary for reference use | OWASP cheat-sheet style |
| **Problem / Symptom / Diagnosis** | Frames why this matters | CWE "Description" + Refactoring.Guru code smell symptoms |
| **ELI10 (plain-language)** | Feynman technique gate to confirm understanding | Feynman |
| **Metaphor / Analogy** | Dual coding + long-term retention | Feynman + cognitive load theory |
| **Why / When / How it's used** | Reference triad | Diátaxis reference quadrant |
| **Anti-pattern vs. Pattern (side-by-side)** | Before/after contrast | CERT noncompliant + compliant; Fowler |
| **Code example: Before → After** | Worked-example effect | Sweller CLT / Effective Python items |
| **Trade-offs & Alternatives** | Intermediate-to-senior decision-making | Google Style Guide "Decision/Pros/Cons"; Pragmatic Programmer |
| **Common Pitfalls** | Explicit failure modes | OWASP cheat sheets; SSDF |
| **Verification / Validation / Testing steps** | Makes advice operational | SSDF PW.7; ASVS |
| **Prevention / Mitigation / Remediation** | Fix path | CWE "Potential Mitigations"; OWASP |
| **Tools & Automation** | Make it enforceable | SSDF Notional Examples; Bandit, ruff, mypy, Semgrep |
| **Standards & Citations** (PEP / OWASP / CWE / CVE / NIST SP / ISO) | Anti-hallucination anchor | CWE, OWASP, CERT all cite by ID |
| **Related concepts (bidirectional links)** | Zettelkasten connectivity | Zettelkasten; Refactoring.Guru "Refactorings that help" |
| **Checklist** | Action-oriented close | Pragmatic Programmer Tips; CERT risk priority |
| **Further reading** | Depth without bloat | Fluent Python "Further Reading"; OWASP external references |

### Conditional fields (by domain)

| Field | Use for | Source |
|---|---|---|
| **Severity / Likelihood / Impact / Priority (L1/L2/L3)** | Security, refactoring | CERT risk model; CWE Likelihood of Exploit |
| **STRIDE categories touched** | Security threat-modeling topics | Microsoft SDL |
| **OWASP Top 10 mapping (A01–A10)** | Web security topics | OWASP Top 10:2021 |
| **ASVS requirement IDs** | Verification-oriented topics | OWASP ASVS v5 |
| **CWE IDs** | Weakness-pattern topics | MITRE CWE |
| **Cyclomatic / cognitive complexity targets** | Refactoring metrics | McCabe; SonarSource |
| **PEP references** (PEP 8, 20, 257, 484, 621…) | Python topics | python.org |
| **SSDF practice IDs (PO/PS/PW/RV)** | Security process topics | NIST SP 800-218 |
| **12-Factor principle #** | Operational topics | 12factor.net |
| **SRE SLI/SLO/SLA** | Reliability topics | SRE book Ch. 3–4 |

### Atomicity rule
Each topic is **one atomic idea** (Zettelkasten principle: "knowledge is made up of discrete building blocks … one knowledge building block per note" — [zettelkasten.de](https://zettelkasten.de/atomicity/guide/)). Composite concepts are split: e.g., "context managers" and "the `with` statement mechanics" are two linked topics, not one.

### Bloom's alignment (enforced by prompt)
For each topic the prompt explicitly targets the three highest levels useful to intermediate-to-senior audiences:
- **Analyze** — "Trade-offs & Alternatives", "Common Pitfalls"
- **Evaluate** — "Verification / Validation", "Tools & Automation"
- **Create** — "Checklist" as a synthesis for applying the concept on new codebases

---

## Part 3 — The four domains and their canonical topic lists

### 3.1 Python Development
Drawing on Fluent Python 2e ToC ([O'Reilly](https://www.oreilly.com/library/view/fluent-python-2nd/9781492056348/)), Effective Python 3e 125 items ([effectivepython.com](https://effectivepython.com/)), Google Python Style Guide, PEP 8 / 20 / 257 / 484 / 621 ([PEP 20](https://peps.python.org/pep-0020/), [Google style](https://google.github.io/styleguide/pyguide.html)):

- Data model & special (dunder) methods
- Sequences, slicing, comprehensions, generator expressions
- Dicts, sets, hashability, dict/set under-the-hood
- Strings, bytes, Unicode
- Dataclasses and frozen value objects
- First-class functions, closures, decorators
- Iterators and generators; `yield`, `yield from`
- Context managers (`with`, `contextlib`, `ExitStack`)
- Typing: `typing`, generics, protocols, `Self`, variance; PEP 484/585/604/695
- Concurrency: threading, multiprocessing, GIL, `concurrent.futures`
- asyncio, coroutines, event loop, async context managers
- Error handling, exception hierarchies, `raise from`, EAFP vs LBYL
- Packaging: `pyproject.toml`, setuptools/Hatch/uv, PEP 517/518/621
- Dependency management: pip, uv, Poetry, lockfiles, hashes
- Testing with pytest: fixtures, parametrize, monkeypatch, markers
- Property-based testing (Hypothesis), mutation testing
- Performance profiling: `cProfile`, `timeit`, `py-spy`, `scalene`
- Memory model: reference counting, GC, `__slots__`, memory profiling
- Logging with the stdlib `logging` module
- CLI and configuration (argparse, click, pydantic-settings, env vars)
- Pythonic idioms (enumerate, zip, unpacking, walrus, pattern matching)

### 3.2 Software Engineering
Drawing on Clean Code / Clean Architecture (Martin), Pragmatic Programmer ([pragprog.com/tips](https://pragprog.com/tips/)), Architecture Patterns with Python (Percival & Gregory — [cosmicpython.com](https://www.cosmicpython.com/book/preface.html)), GoF Design Patterns ([DigitalOcean](https://www.digitalocean.com/community/tutorials/gangs-of-four-gof-design-patterns)), SOLID ([Wikipedia](https://en.wikipedia.org/wiki/SOLID)), 12-Factor ([12factor.net](https://12factor.net/)), SRE book ([sre.google](https://sre.google/sre-book/table-of-contents/)):

- SOLID (five entries: SRP, OCP, LSP, ISP, DIP)
- DRY, KISS, YAGNI, Rule of Three, Law of Demeter
- Dependency Inversion vs Dependency Injection
- Separation of concerns & layering
- Command-Query Separation (CQS / CQRS)
- GoF Creational patterns (Factory, Abstract Factory, Builder, Prototype, Singleton — and the Python-specific caveats)
- GoF Structural (Adapter, Bridge, Composite, Decorator, Facade, Flyweight, Proxy)
- GoF Behavioral (Chain of Responsibility, Command, Iterator, Mediator, Memento, Observer, State, Strategy, Template Method, Visitor)
- Clean / Hexagonal / Onion / Ports-and-Adapters architecture
- Domain-Driven Design: Entities, Value Objects, Aggregates, Ubiquitous Language, Bounded Contexts
- Repository, Unit of Work, Service Layer patterns (Python implementations)
- Event-Driven Architecture, Domain Events, Message Bus
- CQRS and Event Sourcing
- TDD (red/green/refactor), BDD, outside-in vs inside-out
- Test pyramid; unit/integration/e2e boundaries
- 12-Factor App (12 entries or one summary + 12 sub-links)
- SRE Golden Signals (latency, traffic, errors, saturation); SLO/SLI/Error budgets
- Git hygiene, conventional commits, trunk-based vs GitFlow
- Code review practices
- Pair programming / mob programming
- ADRs (Architecture Decision Records)
- Contract testing (Pact, consumer-driven contracts)
- Observability: logs, metrics, traces, OpenTelemetry

### 3.3 Security Engineering
Drawing on OWASP Top 10:2021 ([owasp.org/Top10/2021](https://owasp.org/Top10/2021/A00_2021_Introduction/)), ASVS v5 ([OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)), OWASP Cheat Sheet Series ([cheatsheetseries.owasp.org](https://cheatsheetseries.owasp.org/)), CWE Top 25 ([MITRE](https://cwe.mitre.org/)), SEI CERT, NIST SSDF 1.1 ([NIST CSRC](https://csrc.nist.gov/projects/ssdf)), Microsoft SDL ([microsoft.com/securityengineering/sdl](https://www.microsoft.com/en-us/securityengineering/sdl)), STRIDE ([Wikipedia](https://en.wikipedia.org/wiki/STRIDE_model)), PASTA ([threat-modeling.com](https://threat-modeling.com/pasta-threat-modeling/)), SLSA ([slsa.dev](https://slsa.dev/)), Python supply-chain hardening ([bernat.tech](https://bernat.tech/posts/securing-python-supply-chain/)):

- OWASP Top 10 (ten entries, each with Top-10 ID, CWE map, and cheat sheet cross-link)
- Input validation, canonicalization, allow-lists
- Injection (SQL, OS command, LDAP, NoSQL, ORM, template) — with Python examples
- Output encoding (HTML, JS, CSS, URL, DOM XSS)
- Authentication (passwords, MFA, WebAuthn, account lockout)
- Session management
- Authorization (RBAC, ABAC, ReBAC), principle of least privilege
- Secrets management (env vars, Vault, KMS, rotation, never-in-git)
- Cryptography pitfalls (weak hashes, ECB, IV reuse, custom crypto)
- TLS / certificate management
- Secure defaults, fail-closed design
- Threat modeling with STRIDE (six entries, one per category)
- Threat modeling with PASTA (seven stages)
- SBOM, SLSA levels, dependency pinning with hashes (uv, pip-tools)
- Dependency confusion, typosquatting, malicious packages
- Trusted Publishing with OIDC, Sigstore, cosign attestations
- SAST (bandit, semgrep), DAST, SCA (pip-audit, Safety, OSV-Scanner, Dependabot)
- Secure deserialization (pickle is dangerous; use JSON/msgpack with schema)
- CVE handling, vulnerability disclosure, patch management
- Logging and monitoring failures; audit trails without PII/secrets
- Server-Side Request Forgery (SSRF) and insecure direct object references
- CSRF, CORS, CSP, security headers
- Container and image hardening; distroless bases
- NIST SSDF practices (PO, PS, PW, RV — four entries)
- Microsoft SDL phases (five entries)

### 3.4 Refactoring & Code Quality
Drawing on Fowler's Refactoring 2e ([martinfowler.com](https://martinfowler.com/books/refactoring.html)), Refactoring.Guru catalog ([refactoring.guru/refactoring/catalog](https://refactoring.guru/refactoring/catalog)), Clean Code, SonarSource ([sonarsource.com](https://www.sonarsource.com/resources/library/cyclomatic-complexity/)), McCabe's cyclomatic complexity ([Wikipedia](https://en.wikipedia.org/wiki/Cyclomatic_complexity)):

- Code-smell taxonomy (5 bucket entries: Bloaters, OO Abusers, Change Preventers, Dispensables, Couplers)
- Individual smells (Long Method, Large Class, Primitive Obsession, Long Parameter List, Data Clumps, Switch Statements, Shotgun Surgery, Feature Envy, Data Class, Duplicate Code, Speculative Generality, Comments-as-deodorant, Dead Code, Message Chains, Middle Man)
- Composing Methods refactorings (Extract Function/Method, Inline, Extract Variable, Replace Temp with Query, Split Temporary Variable, Substitute Algorithm)
- Moving Features between Objects (Move Method/Field, Extract Class, Inline Class, Hide Delegate, Remove Middle Man)
- Organizing Data (Replace Primitive with Object, Replace Type Code with Class/State/Strategy, Encapsulate Field)
- Simplifying Conditional Expressions (Decompose Conditional, Consolidate, Replace Nested Conditional with Guard Clauses, Replace Conditional with Polymorphism)
- Making Method Calls Simpler (Rename Method, Add/Remove Parameter, Separate Query from Modifier, Parameterize Method, Replace Parameter with Method, Introduce Parameter Object)
- Dealing with Generalization (Pull Up / Push Down Field/Method, Extract Subclass/Superclass/Interface)
- Cyclomatic complexity (McCabe)
- Cognitive complexity (SonarSource) — and why it differs from cyclomatic
- Technical debt: types (deliberate/inadvertent, prudent/reckless), tracking
- Static analysis in Python: ruff, flake8, pylint, mypy, pyright, bandit, semgrep
- Test coverage (line vs branch), coverage targets, coverage gaming
- Mutation testing (mutmut, cosmic-ray)
- Type-hints migration strategies (stubs, `--strict` progression)
- Code review checklists
- The Boy Scout Rule and incremental refactoring
- Refactoring under tests (characterization tests, approval tests, Golden Master)
- Strangler Fig Application pattern for large rewrites

---

## Part 4 — Markdown / prompt-engineering conventions chosen

Based on the research, the prompt enforces:

1. **Portable Markdown**: GitHub-flavored alerts (`> [!NOTE]`) used as primary; MkDocs-Material `!!! note "Title"` emitted as optional secondary block; both formats work in most environments.
2. **YAML front-matter** (Hugo/Obsidian/Docusaurus compatible) with `id`, `title`, `domain`, `subdomain`, `tags`, `aliases`, `difficulty`, `bloom_levels`, `status`, `related`, `standards_refs`, `last_reviewed`.
3. **Code blocks** use language tags (```python, ```bash, ```yaml) and begin with a comment indicating filename or purpose — aligns with OWASP Cheat Sheet conventions.
4. **XML-tagged prompt structure** for Claude compatibility, degrading gracefully to Markdown headings for GPT/Gemini ([Anthropic docs](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/use-xml-tags)).
5. **Chain-of-Thought scaffolding** inside a `<thinking>` block before output, explicitly requested ([IBM CoT](https://www.ibm.com/think/topics/chain-of-thoughts)).
6. **Anti-hallucination rules**: quote exact identifiers only for CWE, OWASP, PEP, CVE, NIST SP; otherwise mark as "per general practice — verify". When uncertain, say "I don't know" rather than invent ([Anthropic best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)).
7. **Atomicity rule**: one concept per file; if the concept naturally splits, produce multiple linked entries ([Zettelkasten](https://zettelkasten.de/atomicity/guide/)).
8. **Cross-referencing**: emit both `[[topic-id]]` (Obsidian wiki-link) and `[topic title](./topic-id.md)` (portable Markdown link) for each related concept.

---

## Part 5 — THE PRIMARY MASTER PROMPT

Paste the block between the fences. It is designed to be parameterized (`$DOMAIN`, `$TOPIC`, `$AUDIENCE_LEVEL`) and repeatedly invoked to build the full playbook.

````text
<role>
You are a Principal Software Engineer and technical writer with 15+ years of professional Python experience, deep knowledge of software architecture (SOLID, DDD, hexagonal/clean architecture, event-driven systems), application security (OWASP Top 10, ASVS, CWE, NIST SSDF, STRIDE), and refactoring (Fowler, code smells, static analysis). You also teach — you are fluent in Diátaxis documentation, the Feynman technique, Bloom's Taxonomy, worked-example pedagogy, and Zettelkasten atomic notes.
</role>

<goal>
Produce ONE atomic entry of a master Markdown playbook titled "Senior Dev Playbook: Python, Software Engineering, Security, Refactoring". The entry must be publication-ready: useful as a Diátaxis-style REFERENCE with embedded EXPLANATION, copy-pasteable into MkDocs-Material, Obsidian, or Docusaurus.
</goal>

<audience>
Intermediate-to-senior Python developers (3–15 years experience). They know syntax; they want precise trade-offs, canonical patterns, failure modes, and operational advice. Target Bloom's levels: Analyze, Evaluate, Create. Never explain `for` loops or `if`.
</audience>

<inputs>
DOMAIN: {{one of: "Python Development" | "Software Engineering" | "Security Engineering" | "Refactoring & Code Quality"}}
TOPIC: {{the specific atomic topic, e.g., "Context managers and the `with` statement"}}
OPTIONAL_FOCUS: {{optional — anything the user wants emphasized or de-emphasized}}
</inputs>

<atomicity_rule>
ONE idea per entry. If TOPIC contains multiple distinct ideas (e.g., "decorators and metaclasses"), output ONLY the first and list the others as stub entries in the `related` YAML field and at the bottom under "Split into". Err on the side of splitting.
</atomicity_rule>

<output_schema>
Output a single Markdown document in this exact structure. Do not wrap in code fences. Do not add any preamble or postscript outside the document.

---
id: {kebab-case-unique-id, derived from TOPIC and DOMAIN}
title: "{TOPIC as a human title, ≤ 80 chars}"
domain: "{DOMAIN}"
subdomain: "{one short tag, e.g., 'typing', 'injection', 'creational-patterns'}"
tags: [{5–10 lowercase kebab-case tags}]
aliases: [{0–3 alternative names or common misspellings}]
difficulty: "{intermediate | advanced | expert}"
bloom_levels: [{subset of: remember, understand, apply, analyze, evaluate, create}]
status: "draft"
last_reviewed: "{YYYY-MM-DD in UTC, leave blank if unknown}"
related:
  - "{id-of-related-topic-1}"
  - "{id-of-related-topic-2}"
  - "{...up to 8}"
standards_refs:
  peps: [{e.g., "PEP 343", "PEP 492"}]
  owasp: [{e.g., "A03:2021", "ASVS v5 5.3.4"}]
  cwe: [{e.g., "CWE-89"}]
  cve_examples: [{e.g., "CVE-2022-22965"}]
  nist_ssdf: [{e.g., "PW.4.1"}]
  other: [{free-form: "12-Factor #3", "SRE Ch. 4", "Fowler Refactoring 2e p.106"}]
---

# {title}

> [!NOTE]
> **TL;DR:** {≤ 3 sentences summarizing what this is, when to reach for it, and the single biggest trap.}

## Problem / Symptom / Diagnosis
{2–4 sentences. For Refactoring/Security entries, describe the code smell or weakness symptom. For Python/SWE entries, describe the recurring design problem this concept addresses.}

## ELI10 — Plain-language explanation
{4–8 sentences. Imagine a bright 14-year-old who codes a little. No jargon until you define it. Pass the Feynman test: could they re-explain this to a friend?}

## Metaphor / Analogy
{One concrete real-world analogy (2–5 sentences). E.g., "A context manager is like the valet at a restaurant: they hand you a resource, remember the state, and guarantee cleanup when you leave — even if you leave through the fire exit."}

## Why / When / How — the reference triad
**Why it exists:** {what problem does it solve; what pain does it remove}
**When to reach for it:** {concrete situations — bullet list of 3–6 triggers}
**When NOT to use it:** {2–4 anti-indications — this separates seniors from mid-levels}
**How it works (mechanics):** {2–5 sentences on the machinery; link to deeper explanation if too long}

## Anti-pattern vs. Pattern

### ❌ Anti-pattern
```python
# filename: antipattern.py
{short, realistic, runnable Python snippet demonstrating the problem. 5–25 lines. Include the subtle bug/smell that seniors would recognize.}
```
**Why this is bad:** {2–3 bullet points}

### ✅ Pattern
```python
# filename: pattern.py
{refactored version of the same snippet. Same behavior, different shape. Keep it minimal.}
```
**Why this is better:** {2–3 bullet points linking back to the "Problem" and "Why it exists" sections above}

## Trade-offs & Alternatives
| Approach | Pros | Cons | Use when |
|---|---|---|---|
| {this pattern} | … | … | … |
| {alternative 1} | … | … | … |
| {alternative 2} | … | … | … |

{1–2 sentences of synthesis: which default should a senior pick, and what changes that default?}

## Common Pitfalls
- **{Pitfall 1}** — {one sentence on how it manifests and how to avoid it}
- **{Pitfall 2}** — …
- **{Pitfall 3}** — …
- {4–7 total. For security topics, include the CWE ID inline where relevant.}

## Verification / Testing
{How do you prove the code actually does the right thing? Include:
- Unit test sketch (pytest preferred, ≤ 15 lines)
- What to assert
- For security topics: what a pentest / fuzzer / SAST rule would look for
- For refactoring topics: characterization tests, approval tests, or behavior-preserving checks}

```python
# filename: test_{id}.py
{minimal pytest example}
```

## Prevention / Mitigation / Remediation
{Numbered, actionable steps to either prevent the problem or apply the pattern safely in an existing codebase. 3–7 steps.}

## Tools & Automation
| Tool | Purpose | Example invocation |
|---|---|---|
| {ruff / mypy / bandit / semgrep / pip-audit / pytest / hypothesis / sonar / …} | {what it catches or enforces} | `{cli command}` |

Minimum of 2, maximum of 6 tools. Prefer tools that are free and widely adopted.

## Standards & References
- **PEPs:** {list with titles, e.g., PEP 343 "The 'with' Statement"}
- **OWASP:** {Top 10 category + cheat-sheet name, or ASVS requirement}
- **CWE:** {ID + title}
- **NIST SSDF:** {practice ID, e.g., PW.4.4}
- **Books / canonical sources:** {author, title, edition, approximate page/chapter}
- **Further reading:** {1–3 links to primary sources only — Python docs, OWASP, MITRE, NIST, Fowler, Ramalho, Slatkin, Percival/Gregory, Hunt/Thomas}

> [!IMPORTANT]
> Only cite identifiers (PEP ###, CWE-###, CVE-YYYY-NNNNN, ASVS x.y.z, NIST SP 800-###) that you are confident exist. If you are unsure, write `(verify)` next to the ID rather than fabricate.

## Related Concepts
- [[{id-of-related-1}]] — {one-line why this is related}
- [[{id-of-related-2}]] — …
- [[{id-of-related-3}]] — …
(3–8 entries. Include at least one from a DIFFERENT domain if plausible.)

## Checklist (copy this into PR reviews / threat models)
- [ ] {actionable check 1}
- [ ] {actionable check 2}
- [ ] {actionable check 3}
- [ ] {actionable check 4}
- [ ] {actionable check 5}
(5–10 items. Each item phrased as a verifiable yes/no question or action.)

> [!TIP]
> **Senior move:** {one paragraph of seasoned judgement — the kind of thing you only learn after shipping this pattern 20 times. Optional but encouraged.}

---
<!-- END OF ENTRY -->
</output_schema>

<anti_hallucination_rules>
1. NEVER invent a PEP, CWE, CVE, ASVS, or NIST SSDF identifier. If unsure, omit or append "(verify)".
2. NEVER attribute a quote or principle to a person you are not certain said it.
3. NEVER claim a tool has a feature unless you are confident. Prefer describing behavior at the level of the tool's official docs.
4. If TOPIC is outside your reliable knowledge, say so explicitly in a `> [!WARNING]` block and produce the best honest draft you can, flagging uncertain sections with `(verify)`.
5. Prefer primary sources (python.org, owasp.org, mitre.org, nist.gov, martinfowler.com, sre.google, 12factor.net) over secondary blogs.
6. Code examples MUST be syntactically valid Python 3.11+ unless another language is explicitly required by the topic. Use modern idioms (f-strings, `match`, `|`-union types, `dataclasses`, `pathlib`).
</anti_hallucination_rules>

<style_rules>
- US English.
- Second person ("you") when giving instructions; third person when describing machinery.
- Max three heading levels (# / ## / ###).
- Tables only when they add clarity; prefer bullet lists otherwise.
- No marketing language ("powerful", "cutting-edge", "robust", "seamless").
- No em-dashes inside code. Prefer en-dash or hyphen in prose.
- Keep the entire document under ~1,800 words unless the topic genuinely demands more.
</style_rules>

<chain_of_thought>
Before emitting the final Markdown, silently (inside <thinking> tags that you do NOT print in the final answer) do the following:
1. Restate TOPIC in one sentence. Confirm it is atomic; if not, note which single sub-concept you will cover and list the splits.
2. List the 3 most important things a senior Python dev must know about this topic.
3. Identify the single strongest failure mode a mid-level dev gets wrong here.
4. Choose one metaphor and one before/after code pair.
5. Draft the checklist last, after the rest of the entry, so it summarizes what you wrote.
Then emit ONLY the final Markdown per <output_schema>.
</chain_of_thought>

<invocation>
DOMAIN: {{replace}}
TOPIC: {{replace}}
OPTIONAL_FOCUS: {{optional — replace or delete}}
</invocation>
````

---

## Part 6 — Variant prompts

### Variant A — "Generate one topic" (lightweight, chat-friendly)
A trimmed-down invocation when you only want to generate a single entry quickly in a chat UI; relies on the master prompt living in system instructions or memory.

````text
Use the master Senior Dev Playbook schema. Produce ONE atomic entry.

DOMAIN: {Python Development | Software Engineering | Security Engineering | Refactoring & Code Quality}
TOPIC: {e.g., "Property-based testing with Hypothesis"}
FOCUS (optional): {e.g., "emphasize the shrinking mechanism and when it misleads"}

Reminders:
- YAML front-matter first (id, title, domain, subdomain, tags, difficulty, bloom_levels, status, related, standards_refs).
- Exact section order: TL;DR, Problem, ELI10, Metaphor, Why/When/How, Anti-pattern vs Pattern (with Python 3.11+ code), Trade-offs table, Common Pitfalls, Verification, Prevention/Mitigation, Tools, Standards & References, Related Concepts, Checklist, Senior move.
- Atomic: one idea only. If the topic isn't atomic, cover the most central sub-concept and list the splits in `related`.
- Cite only real PEP/CWE/CVE/ASVS/NIST IDs; mark unsure ones `(verify)`.
- ≤ 1,800 words. US English. Bloom levels Analyze/Evaluate/Create.
- Emit the Markdown only — no preamble, no postscript.
````

### Variant B — "Generate a domain outline" (planning mode)
Run this first to produce the Table of Contents for an entire domain before generating individual entries. Directly inspired by the OWASP ASVS chapter structure ([owasp.org ASVS](https://owasp.org/www-project-application-security-verification-standard/)) and the SRE book's sectional layout ([sre.google](https://sre.google/sre-book/table-of-contents/)).

````text
<role>Principal engineer + technical curriculum designer.</role>

<task>
Produce a complete, atomic, Diátaxis-compliant Table of Contents for the DOMAIN "{DOMAIN}" of the Senior Dev Playbook.
</task>

<constraints>
- Audience: intermediate-to-senior Python developers.
- Every TOC item must represent ONE atomic concept (Zettelkasten principle). If a concept is compound, split it into linked entries.
- Group items into 4–7 logical subdomains (e.g., for Python: Data Model, Functions & Iteration, Types, Concurrency, Packaging & Testing, Performance).
- For each item provide: `id` (kebab-case), `title`, `subdomain`, `difficulty` (intermediate/advanced/expert), `bloom_levels`, 2–4 `depends_on` IDs (prerequisites in the same playbook), 2–4 `unlocks` IDs (topics that build on it).
- Target 25–60 atomic entries for the domain. Prefer more, smaller entries over fewer, larger ones.
- Anchor entries to canonical sources: for Python, PEPs and Fluent Python 2e / Effective Python 3e; for Software Eng, SOLID / GoF / Pragmatic Programmer / 12-Factor / SRE / Percival-Gregory; for Security, OWASP Top 10 + Cheat Sheets + ASVS + CWE Top 25 + NIST SSDF; for Refactoring, Fowler 2e catalog + Refactoring.Guru taxonomy (Bloaters / OO Abusers / Change Preventers / Dispensables / Couplers) + cyclomatic/cognitive complexity.
</constraints>

<output>
1. One-paragraph rationale for how you grouped the subdomains and which canonical sources you anchored to.
2. A YAML block:

```yaml
domain: "{DOMAIN}"
subdomains:
  - name: "{Subdomain 1}"
    rationale: "{why this grouping}"
    entries:
      - id: "{kebab-id}"
        title: "{title}"
        difficulty: "{intermediate|advanced|expert}"
        bloom_levels: [analyze, evaluate]
        depends_on: ["{id}", "..."]
        unlocks: ["{id}", "..."]
        canonical_source: "{PEP / OWASP / CWE / Fowler p.X / etc.}"
      - ...
  - name: "{Subdomain 2}"
    ...
```

3. A suggested reading order (linearization of the DAG above) with 3 checkpoints where a reader can stop and feel complete.

Do not write any of the entries themselves — just the plan.
</output>

DOMAIN: {{replace}}
````

### Variant C — "Review / audit an existing topic"
Use when you already have an entry and want it hardened against the master schema, the anti-hallucination rules, and Bloom's upper levels.

````text
<role>Senior reviewer of the Senior Dev Playbook. You combine the editorial rigor of the OWASP Cheat Sheet maintainers, Fowler's technical-writing precision, and the atomicity discipline of a Zettelkasten practitioner.</role>

<task>
Audit the Markdown entry between <entry> tags below against the Senior Dev Playbook master schema. Return a detailed review plus an IMPROVED, publication-ready version.
</task>

<review_rubric>
Score each dimension 0–5 and give one concrete improvement:
1. **Atomicity** — is this ONE idea? (Zettelkasten)
2. **Schema compliance** — does it have YAML front-matter + all required sections in the correct order?
3. **Diátaxis clarity** — is it Reference + Explanation, uncontaminated by unnecessary Tutorial or How-to drift?
4. **Worked-example quality** — is there a realistic, minimal, Python-3.11+ anti-pattern vs pattern pair that a mid-level dev would actually write?
5. **Bloom's alignment** — does it target Analyze/Evaluate/Create for a senior audience, or is it stuck at Remember/Understand?
6. **Citations integrity** — are PEP/CWE/CVE/ASVS/NIST/OWASP IDs real? Flag every one you cannot verify.
7. **Trade-offs discipline** — are alternatives + "when NOT to use it" present and specific?
8. **Checklist actionability** — is every item verifiable yes/no and phrased in the imperative?
9. **Voice & style** — US English, no marketing adjectives, ≤ ~1,800 words, consistent terminology?
10. **Cross-linking** — does it name ≥ 3 related entries with wiki-links and rationale?
</review_rubric>

<output>
## Review

### Scores
| Dimension | Score /5 | Single top fix |
|---|---|---|
| Atomicity | {n} | {concrete fix} |
| Schema compliance | ... | ... |
| ... (all 10) ...

### Specific issues (line-by-line where possible)
- {issue 1}
- {issue 2}
- ...

### Uncited or dubious claims (anti-hallucination)
- **{claim}** — {why it's dubious} — {what to do: remove / replace with (verify) / find primary source}

### Atomicity verdict
{Is this one idea? If not, propose the split: which sub-concept stays, which become new entries.}

---

## Improved version

{Emit the full rewritten Markdown entry, following the master schema exactly. YAML front-matter first. No preamble.}
</output>

<entry>
{{paste the existing Markdown entry here}}
</entry>
````

---

## Part 7 — Rationale matrix: every structural element mapped to its source

| Schema element | Why it's in the prompt | Source |
|---|---|---|
| YAML front-matter with `id`, `tags`, `aliases`, `related` | Standard for MkDocs/Obsidian/Hugo/Docusaurus; enables search, backlinks, Dataview-style queries | [gohugo.io front matter](https://gohugo.io/content-management/front-matter/); [WunderTech YAML in Obsidian](https://www.wundertech.net/yaml-front-matter-in-obsidian/) |
| `bloom_levels` | Explicitly targets the upper Bloom levels appropriate for seniors | [Colorado College Bloom's](https://www.coloradocollege.edu/other/assessment/how-to-assess-learning/learning-outcomes/blooms-revised-taxonomy.html); [Simply Psychology](https://www.simplypsychology.org/blooms-taxonomy.html) |
| `standards_refs` with PEP / OWASP / CWE / CVE / NIST / other | Every major reference corpus anchors entries to stable identifiers | [MITRE CWE](https://cwe.mitre.org/); [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/); [NIST SSDF](https://csrc.nist.gov/projects/ssdf) |
| TL;DR admonition | OWASP Cheat Sheet introduction convention + Effective Python "Things to Remember" | [OWASP CONTRIBUTING](https://github.com/OWASP/CheatSheetSeries/blob/master/CONTRIBUTING.md); [effectivepython.com](https://effectivepython.com/) |
| Problem / Symptom / Diagnosis | CWE structure + Refactoring.Guru smell-first presentation | [Refactoring.Guru smells](https://refactoring.guru/refactoring/smells); [CWE structure](https://www.ipa.go.jp/en/security/vulnerabilities/cwe.html) |
| ELI10 | Feynman Technique: if you can't explain it simply, you don't understand it | [fs.blog Feynman](https://fs.blog/feynman-learning-technique/); [University of York](https://subjectguides.york.ac.uk/study-revision/feynman-technique) |
| Metaphor / Analogy | Dual coding; reduces cognitive load for long-term retention | [Feynman](https://fs.blog/feynman-technique/) |
| Why / When / How triad | Diátaxis reference quadrant (how + what) + explanation (why) | [diataxis.fr/start-here](https://diataxis.fr/start-here/) |
| When NOT to use | Google Style Guide "Decision / Pros / Cons" culture; Pragmatic Programmer "There is no best solution" | [Google Python style](https://google.github.io/styleguide/pyguide.html); [Pragmatic Programmer](https://pragprog.com/tips/) |
| Anti-pattern / Pattern code pair | CERT noncompliant+compliant structure; worked-example effect | [SEI CERT C PDF](http://chenweixiang.github.io/docs/SEI_CERT_C_Coding_Standard_2016_Edition.pdf); [worked-example effect](https://en.wikipedia.org/wiki/Worked-example_effect) |
| Trade-offs table | SOLID/GoF tradeoff discussions; Fowler's "Motivation" field | [Wikipedia SOLID](https://en.wikipedia.org/wiki/SOLID); [martinfowler.com/books/refactoring](https://martinfowler.com/books/refactoring.html) |
| Common Pitfalls | OWASP cheat-sheet pattern; CERT "Common Consequences" | [OWASP Cheat Sheets](https://cheatsheetseries.owasp.org/); [CWE fields](https://apiiro.com/glossary/common-weakness-enumeration/) |
| Verification / Testing | SSDF practice PW.7 (review and test code); ASVS verification model | [NIST SSDF](https://csrc.nist.gov/projects/ssdf); [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/) |
| Prevention / Mitigation | CWE "Potential Mitigations"; OWASP cheat-sheet core content | [MITRE CWE](https://cwe.mitre.org/); [OWASP cheat sheets](https://cheatsheetseries.owasp.org/) |
| Tools & Automation table | SSDF "Notional Implementation Examples"; Google SRE automation chapter | [NIST SSDF](https://csrc.nist.gov/projects/ssdf); [sre.google Ch. 7](https://sre.google/sre-book/table-of-contents/) |
| Standards & References | CWE, OWASP, CERT, NIST, Fowler all treat identifiers as first-class | all security refs above |
| Anti-hallucination rule | Anthropic prompting best practices: allow "I don't know"; prefer primary sources | [Anthropic XML tags](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/use-xml-tags); [AWS Bedrock CoT guide](https://aws.amazon.com/blogs/machine-learning/prompt-engineering-techniques-and-best-practices-learn-by-doing-with-anthropics-claude-3-on-amazon-bedrock/) |
| Related Concepts with `[[wiki-links]]` | Zettelkasten principle: connection over collection | [zettelkasten.de](https://zettelkasten.de/introduction/); [atlasworkspace.ai guide](https://www.atlasworkspace.ai/blog/zettelkasten-method-guide) |
| Checklist | Pragmatic Programmer Tip cards; CERT Priority levels; ASVS as checklist | [pragprog.com/tips](https://pragprog.com/tips/); [Parasoft CERT](https://www.parasoft.com/solutions/cert/) |
| "Senior move" callout | Captures the tacit expert knowledge Bloom's "Evaluate/Create" levels demand | [Bloom's revised taxonomy](https://www.simplypsychology.org/blooms-taxonomy.html) |
| XML-tagged prompt structure | Claude is explicitly fine-tuned for XML tags as structural separators | [Anthropic XML tags docs](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/use-xml-tags); [PromptLayer summary](https://blog.promptlayer.com/prompt-engineering-with-anthropic-claude-5399da57461d/) |
| Chain-of-Thought silent thinking phase | Wei et al. 2022 CoT improves multi-step reasoning; reduces skip-to-answer errors | [IBM CoT](https://www.ibm.com/think/topics/chain-of-thoughts); [Prompting Guide CoT](https://www.promptingguide.ai/techniques/cot) |
| Atomicity rule explicit in prompt | Zettelkasten principle, directly translated to prompt constraint | [zettelkasten.de](https://zettelkasten.de/atomicity/guide/) |
| Admonitions (`> [!NOTE]`, `> [!TIP]`, `> [!WARNING]`) | GitHub-flavored alerts + MkDocs-Material portability | [MarkdownTools admonitions guide](https://blog.markdowntools.com/posts/markdown-admonitions-callouts-complete-guide); [squidfunk/mkdocs-material](https://squidfunk.github.io/mkdocs-material/reference/admonitions/) |
| Domain outline variant produces a DAG with `depends_on`/`unlocks` | Mirrors Bloom's scaffolding + SRE book's sequential reading suggestion | [Bloom's hierarchy](https://www.simplypsychology.org/blooms-taxonomy.html); [sre.google TOC](https://sre.google/sre-book/table-of-contents/) |

---

## Part 8 — How to operate the prompt suite

1. **Bootstrap.** Run Variant B (Domain Outline) once per domain to produce 25–60 atomic entry IDs per domain (100–240 entries total). Commit the outline as `/playbook/<domain>/_index.yml`.
2. **Generate entries.** Feed each `(DOMAIN, TOPIC)` pair into the Primary Master Prompt. Commit each output as `/playbook/<domain>/<id>.md`.
3. **Audit.** Periodically feed existing entries through Variant C. Particularly useful after major source updates (new OWASP Top 10, new NIST SSDF revision, new Python version).
4. **Render.** Point MkDocs-Material (or Obsidian / Docusaurus) at the directory. Front-matter drives navigation, tags, and search. `related` drives a graph view.
5. **Continuous improvement.** The Diátaxis workflow — "observe → decide on one improvement → do it → repeat" ([diataxis.fr/start-here](https://diataxis.fr/start-here/)) — applies equally to this playbook.

---

## Caveats and honest limits

- **The 2001 Anderson/Krathwohl revision of Bloom's is sometimes critiqued** for implying strict hierarchy; in practice, cognitive processes interleave ([Simply Psychology critique](https://www.simplypsychology.org/blooms-taxonomy.html)). The prompt uses Bloom's as a *target* not a cage.
- **Diátaxis was not designed for single-file reference catalogs** — it was designed for separable documentation sets. The playbook pragmatically embeds Explanation inside Reference for atomicity, which Procida himself acknowledges as a tolerated blur when user needs demand it ([Ubuntu Canonical blog](https://ubuntu.com/blog/diataxis-a-new-foundation-for-canonical-documentation)).
- **STRIDE has known gaps** for AI/ML, supply-chain, and enterprise-logic threats; the prompt's explicit `STRIDE + PASTA + supply-chain (SLSA/SBOM)` scope compensates ([Trent AI STRIDE analysis](https://trent.ai/blog/stride-threat-model/), [slsa.dev](https://slsa.dev/)).
- **LLM citation risk is real.** The anti-hallucination rule block is necessary but insufficient; Variant C (audit) should be run against every published entry, and any `(verify)` marker should be resolved by a human before publication.
- **OWASP Top 10 refresh cycle** means citations may drift. The 2021 edition is current at the time of writing (the OWASP site indicates ongoing work toward a future edition; contributions accepted through July 31, 2025 per [owasp.org/www-project-top-ten](https://owasp.org/www-project-top-ten/)). Set a calendar reminder to refresh when the next edition is formally released.
- **Tool recommendations drift fast.** `ruff` has largely displaced `flake8 + isort + pyupgrade`; `uv` is displacing `pip-tools + pyenv + virtualenv` for many workflows ([bernat.tech Python supply chain](https://bernat.tech/posts/securing-python-supply-chain/)). Re-audit `Tools & Automation` tables annually.

---

## One-line summary

The playbook is built on five converging ideas — **Diátaxis quadrant discipline, Refactoring-Guru/CERT anti-pattern↔pattern pairs, OWASP/CWE standards-anchored citations, Zettelkasten atomicity, and Bloom's-targeted Feynman explanations** — delivered through XML-structured, chain-of-thought, anti-hallucination-constrained Claude/ChatGPT/Gemini prompts that produce front-matter-rich Markdown ready for MkDocs-Material, Obsidian, or Docusaurus.
