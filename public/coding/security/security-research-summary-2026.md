---
type: Reference
title: Research summary
description: I verified the moving pieces against primary sources as of April 2026 and pulled the following load-bearing facts into the block below. OWASP ASVS 5.0 shipped May 30, 2025; OWASP T.
tags:
- tqr
- coding
- security
- gap-curriculum
status: stable
generated:
  by: process:tqr-import-pipeline
  at: '2026-11-14T21:20:00Z'
verified:
- by: human:maintainer
  at: '2026-11-14T21:20:00Z'
stale_after: '2027-05-14'
ccm_layer: L2
tqr_version: 2026.11.13
---

# Research summary

I verified the moving pieces against primary sources as of April 2026 and pulled the following load-bearing facts into the block below. **OWASP ASVS 5.0** shipped May 30, 2025; **OWASP Top 10:2025** (8th edition, Nov 2025) adds *A03 Software Supply Chain Failures* and *A10 Mishandling of Exceptional Conditions*; **OWASP LLM Top 10:2025** adds *System Prompt Leakage* (LLM07), *Vector and Embedding Weaknesses* (LLM08), and expanded *Excessive Agency* (LLM06); **NIST SP 800-218 v1.1** remains final (SSDF v1.2 is IPD as of Dec 17, 2025) with **SP 800-218A** (AI SSDF profile) finalized July 2024; **SLSA v1.2** (Nov 2025) adds the full Source Track; **CVSS v4.0** and **EPSS v4 (2025.03.14)** are current; **NIST AI 600-1** is final (July 2024, last updated April 2026); the **EU AI Act's** main applicability date is Aug 2, 2026.

On the Python side: **CPython 3.14** shipped Oct 7, 2025 with PEP 779 promoting free-threaded to "supported" (still opt-in); **PEP 740** (Sigstore attestations on PyPI) is GA and default-on via Trusted Publishers; **PEP 751** (`pylock.toml`) was accepted March 2025; **PEP 770** (SBOMs in package metadata) is active; **Pydantic 2.13** is current (V3 planned as a compatibility-preserving release); **ty** (Astral) is in Beta with Stable targeted for 2026 and **pyrefly** (Meta) has replaced the legacy OCaml **Pyre/Pysa** stack — Pysa is effectively end-of-life as a recommended tool and teams should migrate Python taint analysis to **CodeQL** or **Semgrep Pro**. **Safety** rebranded to Safety Cybersecurity in 2023 with commercial tiers — **pip-audit** and **osv-scanner** are the open, fully-free alternatives. **Atheris** continues to be maintained for Python 3.11–3.13 but has slowed; **Hypothesis** remains the reference for property-based testing.

On the AI-era angle: **Mozilla's "zero-days are numbered" post** (Bobby Holley, ~April 21, 2026, https://blog.mozilla.org/en/privacy-security/ai-security-zero-day-vulnerabilities/) describes Firefox 150 shipping with 271 bug-fixes bundled under a small number of umbrella CVEs, found via **Claude Mythos Preview** during an Anthropic-Mozilla evaluation. Anthropic announced **Project Glasswing** on April 7, 2026 (https://www.anthropic.com/glasswing) — a defensive-security program with $100M in credits and $4M to Alpha-Omega/ASF. **Google Big Sleep** has now credited 20+ public OSS vulnerabilities (most notably SQLite CVE-2025-6965) and 5 WebKit CVEs via Apple. **DARPA AIxCC** finals (Aug 2025) crowned **Team Atlanta**'s "Atlantis" — but note AIxCC's corpus was C and Java, not Python. **Simon Willison's "lethal trifecta"** (June 16, 2025, https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/) is the canonical frame for agent prompt-injection risk.

Recent Python-ecosystem incidents that anchor real-world lessons: the **Ultralytics** compromise (Dec 2024, malicious 8.3.41/.42/.45/.46 via GitHub Actions `pull_request_target` script injection + stolen PyPI token), **CVE-2025-3248** (Langflow unauthenticated RCE, KEV-listed), **CVE-2025-34291** (Langflow account takeover via CORS/CSRF), **Django's June 2025 security patches** (including CVE-2025-48432 log injection), and the continuing stream of LangChain/LangGraph CVEs illustrating that *AI-adjacent Python code is the new attack surface*. Georgia Tech's "Vibe Security Radar" project has traced 74+ CVEs in 2026 directly to AI-generated code — the defender's advantage only holds *if* the DiD pipeline actually runs.

Style note on the block below: all phrasing is tool-agnostic ("the AI assistant", "the coding agent"), all URLs are raw so they survive being pasted into Cursor rules files, Copilot custom instructions, Continue.dev configs, Aider system prompts, Windsurf rules, Cline prompts, or any future tool. The block is deliberately longer than the previous one because coverage expanded from "review" to the full development/maintenance lifecycle, and from apps to apps+libraries+packages — but each section is information-dense, with tables and numbered lists replacing prose wherever a decision is being described.

---

**Ready-to-paste markdown block — copy from the horizontal rule below to the end:**

---

# Defense-in-Depth for Python: development and maintenance

> **Purpose.** These are the baseline security instructions the AI coding assistant MUST follow when designing, writing, reviewing, testing, releasing, or maintaining Python code. Paste this block into your AI tool's rules/instructions file (Cursor `.cursorrules`, Copilot repo/personal custom instructions, Continue.dev `config.json` `systemMessage`, Aider `CONVENTIONS.md`, Windsurf `.windsurfrules`, Cline custom instructions, or any equivalent). It is tool-agnostic — wherever the text says "the assistant", substitute the product name.

## 1. Framing: the defender's asymmetric moment

Security used to be offense-dominant because attackers only had to find one bug and defenders had to fix all of them. As of 2026 that asymmetry is inverting. Mozilla's *"The zero-days are numbered"* (https://blog.mozilla.org/en/privacy-security/ai-security-zero-day-vulnerabilities/) reports Firefox 150 shipping with **271 bug-fixes** bundled under a small number of umbrella CVEs, most identified during an Anthropic–Mozilla evaluation of Claude Mythos Preview. Google's Big Sleep agent has now publicly credited **20+ real OSS vulnerabilities** including SQLite CVE-2025-6965 and five WebKit CVEs. DARPA AIxCC's finalists found 18 real zero-days (6 C, 12 Java) across 54 million lines at the August 2025 final. Anthropic's **Project Glasswing** (April 7, 2026, https://www.anthropic.com/glasswing) committed $100M in usage credits plus $4M to OSS security funding.

**The catch.** The same Georgia Tech "Vibe Security Radar" project has traced **74+ CVEs in 2026** directly to AI-generated code — 6 in January, 15 in February, 35 in March. The defender's advantage is real, but it only holds **if the DiD pipeline actually runs on every change**. AI scales vulnerability discovery, scaffolded exploitation, and code production in parallel. Layered defense is how you stay on the winning side of that race.

**Invariants for every change this assistant produces or reviews:**

1. Defense is layered. No single control is trusted. Prefer many cheap layers over one expensive one (see §11, BSSN cost/benefit).
2. The assistant's own output is untrusted input. It must be read, reasoned about, and tested — not accepted.
3. Every observable behavior will be depended on (Hyrum's Law). Minimize observable surface; fail loudly when observed.
4. Simple, boring, well-understood patterns beat clever ones. Cleverness rots; invariants endure.
5. Threat models live in the spec, not in code comments. If the threat model isn't written down, there isn't one.

## 2. The 20-layer DiD checklist

When producing or reviewing Python code, walk this list. Report gaps even when the user didn't ask.

**Design-time (before code)**

1. **Threat model** (STRIDE per component; LINDDUN if processing personal data; attack trees for high-value assets). Write it in the spec.
2. **Trust boundaries** identified and enumerated (process, network, privilege, tenancy, data classification).
3. **Secure defaults** — APIs are hard to misuse and easy to use correctly. Defaults MUST be safe even when consumers skip the docs (the PyYAML lesson: `yaml.safe_load`, not `yaml.load`).
4. **Capability narrowing** — pass the smallest object that does the job (a `ReadableStream`, not a whole `Session`; a scoped path, not the filesystem).
5. **Parse, don't validate** — turn unstructured input into a strongly-typed value at the boundary; internals trust the type.

**Build-time (code)**

6. **Type-driven design** — Pydantic v2.13+ / dataclasses with `__post_init__` invariants; `Protocol` for structural typing; `NewType` for domain distinctions; `typing.Final`; `@dataclass(frozen=True, slots=True)` where meaningful.
7. **Input validation at trust boundaries** — never in the middle. Size limits, charset limits, shape limits, range limits. `re.compile` with explicit size caps to avoid ReDoS.
8. **Safe deserialization** — never `pickle`, `marshal`, `shelve`, `dill`, `jsonpickle`, or `yaml.load` on untrusted input. For ML models use `safetensors` (https://github.com/huggingface/safetensors). For config use `tomllib` (stdlib) or `yaml.safe_load`.
9. **No string-built shells or SQL** — `subprocess.run([...], shell=False)`, parameterized queries, parameterized LDAP, `shlex.quote` only when the OS interface forces it.
10. **Cryptography via `pyca/cryptography`** — never custom crypto, never `hashlib.md5`/`sha1` for security, never `random.random` for tokens (`secrets.token_urlsafe`).
11. **Secrets out of code, out of logs, out of errors** — env/secret-manager at runtime; `repr`/`__str__` redaction; `logging.Filter` redaction; never log request bodies unconditionally.

**Runtime**

12. **Fail closed, not open** — missing permission = deny; missing config = refuse to start; partial failure = degrade predictably.
13. **Resource limits** — timeouts on every I/O, bounded queues, bounded caches, bounded retries, circuit breakers. `signal.alarm` / `asyncio.timeout` / `httpx.Timeout` / `urllib3` timeouts.
14. **Audit hooks** (PEP 578 `sys.addaudithook`) on security-sensitive events; `faulthandler` enabled; `tracemalloc` on for long-running services.
15. **Structured logging with redaction** (`structlog`) — never secrets, never PII unless classified and justified; audit log is separate from app log.
16. **Observability as defense** — OpenTelemetry spans on auth/authz decisions, admin actions, dependency resolution, model inference, agent tool calls. Anomaly detection needs signal.

**Supply-chain & release**

17. **Pinned, hashed, locked dependencies** — `pylock.toml` (PEP 751) or `uv lock` / `pip-tools`; `--require-hashes`; separate dev vs runtime extras; no unbounded `>=`.
18. **Signed commits & tags, provenance on releases** — PEP 740 attestations via Trusted Publishers are default-on; `gitsign` / GPG / SSH-signing on commits; signed tags for releases.
19. **Continuous vulnerability scanning** — `pip-audit`, `osv-scanner`, `trivy fs`, CodeQL in CI; `Renovate`/`Dependabot` on a declared cadence; EPSS + CVSS v4 for triage.

**Maintenance**

20. **Every fixed vuln gets a regression test** — the test that *would have caught it* is committed alongside the fix. Dead code is deleted; unused deps are pruned; deprecations are announced on a published schedule.

## 3. Anti-patterns vs defensive patterns

| Anti-pattern (reject or flag) | Defensive replacement | Why |
| --- | --- | --- |
| `yaml.load(user_input)` | `yaml.safe_load(user_input)` or `tomllib.loads` | Arbitrary code execution; PyYAML's historical default |
| `pickle.loads(network_bytes)` | `safetensors` for tensors; `json` + `pydantic.TypeAdapter` for data | Pickle is RCE-by-design |
| `subprocess.run(f"cmd {user}", shell=True)` | `subprocess.run(["cmd", user], shell=False, timeout=...)` | Shell injection |
| `eval` / `exec` / `compile` on user input | State machine, `ast.literal_eval`, or a sandbox with a documented threat model | Arbitrary code execution |
| `os.path.join(base, user_path)` | `Path(base).joinpath(user_path).resolve().is_relative_to(Path(base).resolve())` | Path traversal (CVE-2026-34070 LangChain template loading) |
| `requests.get(url, verify=False)` | default `verify=True`; pin CA bundle via `certifi`; HSTS at the edge | TLS downgrade / MITM |
| `random.choice` / `random.random` for tokens | `secrets.token_urlsafe(32)` / `secrets.compare_digest` | Predictable tokens |
| `hashlib.md5` / `sha1` for auth or integrity | `hashlib.sha256` / `blake2b`; `hmac.compare_digest`; Argon2 via `argon2-cffi` for passwords | Collisions / preimage |
| Bare `except:` or `except Exception: pass` | Narrow `except (ValueError, OSError) as e:` + structured log + reraise or explicit fallback | Silently swallows security-relevant failure (Top 10:2025 A10) |
| Import-time side effects (HTTP calls, env reads, file writes) | Lazy init in a `factory()`; read config on first use | Breaks sandboxing, corrupts tests, leaks on import |
| Mutable default arguments (`def f(x=[])`) | `def f(x=None): x = x or []` | State smuggling; accidental shared mutable |
| `assert user.is_admin` for authorization | Explicit `if not user.is_admin: raise PermissionError` | `-O` strips asserts; CPython runs with `__debug__=False` in some envs |
| `xml.etree.ElementTree` on untrusted XML | `defusedxml` | XXE / billion-laughs |
| `tempfile.mktemp()` | `tempfile.NamedTemporaryFile` / `mkstemp` | TOCTOU |
| Hand-rolled JWT parsing | `PyJWT` ≥2.10 with explicit `algorithms=[…]` (post CVE-2022-29217) | Algorithm-confusion |
| `logging.info(f"user {user} pw {pw}")` | `log.info("auth_attempt", user_id=user.id)`; pw never touches a formatter | Secret leakage to log sinks |
| `from module import *` in libraries | explicit `__all__`; underscore-prefix internals | Hyrum's Law — consumers depend on what leaks |
| Library raises `Exception` from a callback | Raise specific, documented, library-namespaced exceptions | Consumers can't catch correctly |
| `socket.setdefaulttimeout(None)` (i.e., blocking forever) | Explicit per-call timeouts; `httpx.Timeout(10.0, connect=3.0)` | Resource exhaustion / slowloris |
| `shutil.rmtree(path)` on attacker-influenced path | Validate `path.resolve().is_relative_to(safe_root)`; avoid following symlinks (`follow_symlinks=False`) | Destructive path traversal |

## 4. Differential static-analysis stack (2026)

No single tool catches everything. Run the stack and compare. Each tool has a different false-positive/negative shape; the *intersection of findings* is high-signal, the *union of findings* is your triage queue.

| Tool | Strength | Weakness | Notes 2026 |
| --- | --- | --- | --- |
| **Ruff** (`astral-sh/ruff`) | Style, bugs, `S` (Bandit-equivalent) rules, `ASYNC`, `PERF`. Sub-second on most repos. | Rule set intentionally conservative; no dataflow. | Default linter. Enable `S`, `B`, `ASYNC`, `PERF`, `PTH`, `SIM`, `RET`, `RUF`. Replaces Flake8+isort+pyupgrade+Bandit-basic. |
| **ty** (Astral, Beta) / **pyrefly** (Meta) | 10–60× faster than mypy; incremental in LSP. | Both in Beta; conformance < Pyright. | Use as editor LSP alongside mypy/Pyright in CI until both hit Stable. |
| **mypy** or **Pyright** (strict mode) | Most mature; widest ecosystem plugin support. | Slower; Python-implemented (mypy). | Strict mode in CI. Pyright for IDE speed on Windows. |
| **Bandit** | Security-specific AST patterns; mature rule set. | Noisy; being subsumed by Ruff `S`. | Keep only if you use the non-S rules; otherwise Ruff `S` suffices. |
| **Semgrep** (+ `p/python`, `p/owasp-top-ten`, `p/supply-chain`) | Pattern + dataflow; easy custom rules; excellent CI UX. | Proprietary advanced engine (Semgrep Pro) for cross-file taint. | Keep OSS Semgrep for rule-based; pay for Pro if you need Python taint analysis (now that Pysa is end-of-life). |
| **CodeQL** | Deep semantic taint analysis; free for OSS; well-maintained by GitHub. | Long build times; steep query curve. | **Primary Python taint analyzer in 2026.** Enable `python-security-extended.qls` in GitHub Advanced Security. |
| **Pysa** (Meta Pyre) | Historical leader in Python taint. | Pyre sunset in favor of pyrefly; taint analysis capability NOT carried forward to pyrefly as of 2026. | **Deprecated path.** New projects: use CodeQL or Semgrep Pro instead. Existing Pysa configs: plan migration. |
| **pip-audit** (PyPA/Trail of Bits) | PyPA advisory DB + OSV; fast; free; OSS. | Advisory lag vs commercial feeds. | Run on every lockfile change + nightly. |
| **osv-scanner** (Google) | Cross-ecosystem (Python, JS, Go…); uses OSV.dev. | Less Python-specific detail than pip-audit. | Run alongside pip-audit; disagreement is signal. |
| **safety** (Safety Cybersecurity, formerly PyUp) | Commercial DB with reachability analysis. | CLI core open, DB now commercial tiers. | Evaluate only if you need reachability-tier triage. |
| **Trivy** / **Grype** | Container + SBOM + license scanning. | Not Python-deep. | Use on built images and on SBOMs. |
| **zizmor** | Lints GitHub Actions workflows for injection, overly broad `permissions`, stale pins. | GitHub-Actions-only. | MANDATORY after the 2024 Ultralytics attack. |
| **LLM-assisted review** (the AI assistant itself) | Catches intent-level smells, missing threat-model coverage, non-obvious invariants. | Hallucinates; may propose insecure "fixes". | Use only as *the last layer*, with the contract in §10. |

## 5. Libraries vs applications vs packages: three threat models

| Concern | Application | Library | Package (redistributed artifact) |
| --- | --- | --- | --- |
| Failure mode on bad input | Degrade gracefully, log, return 4xx/5xx | **Raise loudly** with precise exceptions | Both — document which |
| Defaults | Opinionated for the product | **Safe even when docs are skipped** | Safe + reproducible install |
| Public surface | Whatever you need | Minimum necessary; `__all__`; `_prefix` internals; `py.typed` | Plus: pinned artifact metadata |
| Side effects at import | Acceptable if documented | **Never.** No network, no filesystem writes, no env mutation | Enforced by install-time smoke test |
| Observability | Full OTel, structured logs | Provide hooks; do not impose a logger | Plus: ship SBOM (PEP 770) |
| Threat surface size | Routes × users | Every possible caller × every input × every downstream | Plus: every downstream build system |
| Versioning | CalVer or SemVer | **SemVer is a contract** — MAJOR for break, MINOR for feature, PATCH for fix (incl. security) | Plus: Trusted Publisher + PEP 740 attestations |
| Deprecation | Internal roadmap | **Published policy** (timeline, `DeprecationWarning`, `@typing_extensions.deprecated`) | Plus: yanked versions + security advisories |

**Library-specific defensive rules the assistant must follow:**

- No import-time side effects. Ever. Not "small", not "cached", not "just once". Consumers embed your library in long-lived processes, test runners, serverless functions, and sandboxes where imports are observed.
- Public API is explicit: `__all__`, underscore-prefix everything else, `py.typed` marker (PEP 561), stub packages only if you ship compiled extensions.
- Document resource disclosure in the docstring: *"opens files / reads env / spawns threads / holds a lock / makes network calls."* Consumers must be able to threat-model your library without reading its source.
- Narrow input types at the boundary; raise library-namespaced exceptions (`class MyLibError(Exception): ...`) so consumers can catch them correctly without overly-broad `except Exception`.
- Provisional APIs use the `_experimental` subpackage or the `@typing_extensions.warnings` decorator. Never smuggle unstable APIs into the stable namespace.
- Your library is a *supply chain of one* to its consumers. Treat every release with the same rigor as a CVE patch.

## 6. Testing as defense

Treat tests as *adversarial specification*. The assistant MUST generate tests when producing code, and when fixing a bug MUST add the regression test *that would have caught it*.

1. **Unit tests** for happy path — lowest signal; don't over-invest.
2. **Property-based tests** with **Hypothesis** for every parser, serializer, state machine, or algorithm. Target: shrink-failing inputs on the invariants.
3. **Differential tests** comparing two implementations (old vs new, pure-Python vs C-accelerated, library vs spec).
4. **Fuzzing** with **Atheris** for parsers and native-extension boundaries; **OSS-Fuzz** if the project qualifies. Use structured fuzzing via Hypothesis strategies where possible.
5. **Mutation testing** with **mutmut** or **cosmic-ray** on security-critical modules — measure test *strength*, not just coverage. Target mutation score ≥ 80% on those modules.
6. **Regression tests for every fixed CVE** — this is the single highest-leverage practice on this list.
7. **AI-assisted test-data generation** — the assistant is allowed to propose Hypothesis `@st.composite` strategies and adversarial corpora, but the human commits them.
8. **Coverage.py ≥ 90% on changed lines**, not overall. Branch coverage on.

## 7. Design-time: threat modeling, invariants, capability design

**STRIDE** per component for any new architecture:

| Threat | Question to answer in the spec |
| --- | --- |
| **S**poofing | How do we authenticate every caller at every boundary? What if credentials are stolen? |
| **T**ampering | What invariants must hold across writes? How are they enforced — DB constraints, transactions, signatures? |
| **R**epudiation | What is audit-logged? Are logs tamper-evident (append-only, hash-chained)? |
| **I**nformation disclosure | What is classified? What's in logs, errors, side channels (timing, cache)? |
| **D**enial of service | What are the resource limits? Timeouts? Rate limits? Circuit breakers? |
| **E**levation of privilege | What's the least-privilege principal per operation? Where does privilege transition? |

**LINDDUN** for personal data (Linkability, Identifiability, Non-repudiation, Detectability, Disclosure of information, Unawareness, Non-compliance). **Attack trees** for high-value assets. **PASTA** when risk ranking needs enterprise weight.

**Invariant-first design.** Every class has a written invariant. Data classes enforce in `__post_init__`. Mutable objects validate on every mutating call. Prefer `@dataclass(frozen=True, slots=True)` for value objects; prefer immutability everywhere it doesn't cost perf.

**Capability-based design.** Instead of passing `config` or `session`, pass `ReadOnlyConfigView` or `ScopedSession`. Rust's borrow rules are unavailable in Python — narrow types are how you get the same discipline.

**Parse, don't validate.** At the boundary, turn `dict[str, Any]` into a `UserCreate` Pydantic model. Internal code operates on `UserCreate`, not on `dict`. Invalid states are unrepresentable.

**Hyrum's Law awareness.** Any observable behavior of your library — error text, exception chaining depth, ordering of a dict, the fact that a function is synchronous — will be depended on. Minimize observable behavior; document what you commit to; mark the rest provisional.

## 8. Code review & collaboration

**PR description security checklist** (the assistant must include this in every PR body it produces):

- [ ] Threat model impact: does this change cross a trust boundary, add a parser, add a dependency, or change a default? Y/N + explanation.
- [ ] Secrets: no new secrets in code; secrets pulled at runtime from [named store].
- [ ] Input validation: new inputs are parsed into typed values at the boundary.
- [ ] Dependencies: added/removed/upgraded deps listed; `pip-audit` / `osv-scanner` run clean.
- [ ] Backward compatibility: breaking changes enumerated; deprecation path documented.
- [ ] Regression tests: attach the test that would have caught this bug (if fixing one).
- [ ] Observability: new security-relevant events emit audit logs / OTel spans.
- [ ] Documentation: public API changes reflected in docstrings; CHANGELOG updated under the right section.

**Merge gate** (required):

1. All checks green (Ruff, type checker, tests, mutation on security modules, pip-audit, osv-scanner, CodeQL, zizmor on Actions changes).
2. Signed commits verified.
3. ≥1 human review; ≥2 for security-sensitive files (auth, crypto, deserialization, subprocess/shell, privileged paths).
4. No force-push; no commits directly to protected branches; branch protection enforced.
5. Commit signing via `gitsign` (Sigstore), GPG, or SSH signing keys — at least one, documented in `SECURITY.md`.

**AI output review contract.** When the assistant proposes code, treat it as a submission from a *fast but untrusted contributor*: read it, run it, test it, diff it against the anti-pattern table. Do not merge without human review. Never paste secrets or private source into an AI tool without an explicit enterprise data-handling agreement.

## 9. Release engineering and long-term maintenance

**Changelog as security artifact.** Use *Keep a Changelog* (https://keepachangelog.com/) or *Common Changelog* with an explicit `### Security` section. Every CVE fix lands here with a link to the advisory. Use `towncrier` to enforce news-fragments in PRs.

**Versioning contract.**

- **SemVer** for libraries/packages. MAJOR = break, MINOR = additive feature, PATCH = fix (security fixes always PATCH on every supported MAJOR/MINOR line).
- **CalVer** for apps where "how old is this" matters more than "what breaks" — document the trade-off explicitly.
- **Deprecation policy** must be published: minimum one MINOR with `DeprecationWarning` before removal in the next MAJOR. Use `@typing_extensions.deprecated` (PEP 702) so type-checkers surface it. Emit `PendingDeprecationWarning` at least one MINOR earlier for high-blast-radius changes.
- **EOL policy** published: which MAJOR lines receive security backports, for how long, with a sunset date.

**Security advisories and disclosure.**

- `SECURITY.md` in the repo describes: supported versions, reporting channel (GitHub Private Vulnerability Reporting), expected initial response time, embargo policy, credit policy.
- Private disclosure first, coordinated public disclosure second. Default embargo 90 days unless active exploitation.
- Publish a **GHSA** on GitHub Security Advisories; request a **CVE** via GitHub (CNA) or MITRE. Django formalized as a CNA in 2025 — follow that model for large projects.
- Backport security fixes to every supported version line in parallel; release simultaneously; announce on a dedicated channel (security list, security tag on releases).

**Supply chain (author-level, code-side — not pipeline):**

- Sign commits (`gitsign`, GPG, SSH signing keys). Verify in CI via `git verify-commit`.
- Sign tags (`git tag -s`). Verify on release.
- Use PyPI **Trusted Publishers** (OIDC, no long-lived tokens) and keep PEP 740 attestations default-on (`pypa/gh-action-pypi-publish ≥ 1.11.0`). Verify via https://trailofbits.github.io/are-we-pep740-yet/.
- Ship an SBOM (PEP 770) starting with your next release.
- Rotate any long-lived tokens *today* if they still exist; the Ultralytics attack (Dec 2024) stole PyPI tokens despite Trusted Publishers being configured.
- For projects with compiled extensions, follow **SLSA v1.2** including the Source Track where feasible.

**Emergency release procedure.** Document a hotfix-branch strategy: fork from the latest tag on each supported line, cherry-pick the fix, run the reduced-CI security gate (tests + pip-audit + osv-scanner + CodeQL diff), tag, sign, publish, announce. Rehearse it once a quarter in a tabletop.

**Dependency lifecycle.**

| Practice | Cadence |
| --- | --- |
| Lockfile regeneration (`uv lock` / `pip-compile`) | Weekly, automated |
| Patch updates via Renovate/Dependabot | Auto-merge on green CI |
| Minor updates | Weekly human review |
| Major updates | Tracked as stories; never auto |
| `pip-audit` + `osv-scanner` run | Every PR + nightly + on advisory webhook |
| Unused-dep prune (via `deptry` / `unimport`) | Monthly |
| Dead-code removal (via `vulture` / coverage) | Monthly |

**Reviving unmaintained packages.** Before adopting a fork: check last commit, last release, open security issues, maintainer bus factor (≥2 active). Audit with `pip-audit`, `osv-scanner`, Ruff, mypy strict, and a CodeQL scan on the source. Read the last 24 months of issues. If adopting, sign on as a maintainer publicly, not as a silent fork.

**Maintainer rotation.** Document who holds PyPI publish rights, GHSA permissions, secret-manager admin. ≥2 humans per critical role. "Bus factor = 1" is a documented threat in the threat model.

## 10. The AI-era layer

**Core principle.** The assistant's *own output is untrusted input*. It must be read, tested, and reviewed, not accepted. Automation scales; verification must scale with it.

**When the Python code itself calls an LLM — defend against the lethal trifecta.** Simon Willison's frame (https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/) names the three ingredients that combine into data exfiltration: private data access, exposure to untrusted content, and external communication. **Cut at least one**:

| Cut | How |
| --- | --- |
| Private data access | Don't give the agent RAG over secrets; scope the tool to public data |
| Untrusted content | Sanitize + sandbox tool inputs; don't expose the agent to web scraping, PR bodies, issue comments, email, or user file uploads without taint tracking |
| External communication | No network egress from the agent sandbox; no write tools; human-in-the-loop for any action with blast radius |

**Map to OWASP LLM Top 10:2025** (https://genai.owasp.org/llm-top-10/) when building or reviewing LLM-calling code:

| ID | Defense |
| --- | --- |
| LLM01 Prompt Injection | Input filters, output parsers, least-privilege tools, human approval for high-impact actions |
| LLM02 Sensitive Information Disclosure | Redact before the prompt; never put secrets or PII in system prompts; scrub training/logging |
| LLM03 Supply Chain | Pin model versions; verify model signatures; vet fine-tunes like you vet dependencies |
| LLM04 Data and Model Poisoning | Signed training data provenance; eval against held-out adversarial sets |
| LLM05 Improper Output Handling | Treat model output as untrusted; validate before `eval`/`exec`/SQL/HTML/shell |
| LLM06 Excessive Agency | Capability-limited tools; no write by default; explicit allowlist |
| LLM07 System Prompt Leakage | Don't put secrets or guardrails in the system prompt; assume it leaks |
| LLM08 Vector and Embedding Weaknesses | Authenticate writes to the vector store; detect embedding inversion |
| LLM09 Misinformation | Cite sources; confidence-gate actions; downstream validation |
| LLM10 Unbounded Consumption | Token/time/cost budgets; rate limits; kill switches |

**AI as force multiplier for defense** (use these patterns actively):

- **Variant analysis.** When a CVE lands upstream in a dependency, prompt the assistant: *"Find every call site in our codebase matching the bug pattern in [CVE ID]. Report each with file:line and a one-sentence reason."* Commit the findings as issues, not as fixes.
- **Security regression test generation.** Given a past CVE, prompt: *"Generate a pytest + Hypothesis test that would have caught [CVE ID] on the pre-patch version. Do not look at the patch."* Verify the test fails on the old code and passes on the new.
- **Dependency change-risk assessment.** On lockfile-diff PRs: *"Read the diff. Classify each change as patch/minor/major. For each package that changed, summarize the changelog entries for security relevance."*
- **Threat-model first draft.** On any architectural change: *"Produce a STRIDE table for this component before producing code. Stop. Wait for approval."*
- **Pattern-level review.** After the free static-analysis layers have run: *"Walk §2 of the DiD block against this PR. Report gaps."*

**Human-comprehensibility invariant.** If the assistant produces code a competent human on the team cannot read and reason about in one sitting, that code is *not acceptable* regardless of test coverage. Unreadable code is unmaintainable, and unmaintainable code is a long-term security liability.

## 11. BSSN cost/benefit per layer

Not every layer is worth it for every project. Take the layer if the *expected loss × probability* exceeds the *ongoing cost*. This is a defaults table — tune for project criticality.

| Layer | One-time cost | Ongoing cost | Take by default? |
| --- | --- | --- | --- |
| Ruff + type checker in pre-commit | ~30 min | near zero | **Yes, always** |
| pip-audit + osv-scanner in CI | ~30 min | near zero | **Yes, always** |
| Dependabot/Renovate | ~1 hour | low (review PRs) | **Yes, always** |
| PEP 740 Trusted Publishers | ~1 hour | near zero | **Yes, for any PyPI package** |
| Signed commits | ~1 hour per contributor | near zero | **Yes, always** |
| CodeQL in CI | ~2 hours | low (triage) | **Yes, for non-trivial projects** |
| Hypothesis property tests | ~1 day | medium | **Yes, for parsers/state machines/algorithms** |
| Semgrep custom rules | days | medium | Only if you have patterns worth encoding |
| Atheris fuzzing | days | medium-high | Only for parsers, codecs, binary formats, native extensions |
| Mutation testing | ~1 day setup | high (slow CI) | Only on security-critical modules |
| OTel + structured audit log | days | medium | **Yes, for any service with users** |
| SBOM (PEP 770) | hours | low | **Yes, for redistributed packages** |
| Formal threat model per component | days | low (review yearly) | **Yes, for any production service** |
| LINDDUN privacy model | days | low | Yes if handling personal data |
| Coordinated disclosure + GHSA/CVE workflow | ~1 day | low per incident | **Yes, for any library or package** |

## 12. Data, privacy, secrets

- **Classify all data** (public / internal / confidential / restricted) and mark functions that touch each class.
- **PII minimization** — collect the least; delete on schedule; salt + hash where identification isn't needed (`hashlib.blake2b(key=secret)`); never log PII without a classification review.
- **GDPR / CCPA**: right-to-erasure and right-to-portability are *code-level APIs*, not legal afterthoughts — build the `DELETE /users/{id}` path and test it.
- **Secrets at runtime via a manager** (HashiCorp Vault, AWS/GCP/Azure Secret Manager, 1Password Connect). Never in `.env` committed files; `.env.example` only. Rotate on a schedule; on contributor offboarding; on any suspected leak.
- **Encryption in transit** — TLS only; HSTS; pin CA bundle; reject weak ciphers.
- **Encryption at rest** — cloud-native KMS for persistent stores; `cryptography.fernet` for small local caches that may contain credentials or PII. Never roll your own.
- **ML model storage** — `safetensors`, never `pickle`. Sign the artifacts; verify on load.

## 13. Security KPIs for Python projects

Track quarterly, post publicly in the team dashboard:

- **MTTR for security issues**, by severity (target: critical ≤ 24 h, high ≤ 7 d, medium ≤ 30 d).
- **% of dependencies updated within 7 days of an advisory** (target: ≥ 90%).
- **% of code covered by property-based tests** (target: 100% of parsers/codecs/state machines).
- **Mutation score on security-critical modules** (target: ≥ 80%).
- **Audit-hook coverage %** — security-sensitive events that emit a `sys.audit` / OTel span (target: 100%).
- **Security-review pass rate for PRs** (target: ≥ 95% pass first review without rework).
- **Time from CVE disclosure to patched release**, per supported version line (target: same day for critical).
- **% of releases with PEP 740 attestations** (target: 100%).
- **% of commits signed** (target: 100%).

## 14. Instructions to the AI assistant

These shape every response you produce inside this project.

1. **When producing Python code, default to the defensive patterns in §3 without being asked.** If a user explicitly asks for the anti-pattern, you may produce it, but annotate the risk and the safer alternative.
2. **When reviewing code, walk the 20-point checklist in §2 and report gaps.** Don't wait to be asked to look for security. Quiet code is not clean code.
3. **When asked to make an architectural change, produce a STRIDE table (§7) before producing code. Stop. Wait for approval before writing implementation.** Optionally add LINDDUN if personal data is involved.
4. **When fixing a bug, produce the regression test first, verify it fails on the pre-fix code, then produce the fix, verify the test passes.**
5. **When adding a dependency**, report: (a) current version, (b) last release date, (c) maintainer activity, (d) known advisories from `pip-audit` / `osv-scanner`, (e) license, (f) why it's needed, (g) the smallest alternative that would work.
6. **When the code you produce calls an LLM or agent**, apply the lethal-trifecta analysis (§10) and the OWASP LLM Top 10 mapping. Default to cutting at least one leg of the trifecta.
7. **Treat your own output as untrusted input.** Do not accept your previous turn as ground truth. If the user points out a mistake, verify by reading code and docs, not by re-asserting.
8. **Cite authoritative sources by URL** when making non-trivial claims: PEPs (https://peps.python.org/pep-NNNN/), OWASP, NIST CSRC, CISA, PyPA packaging guides, PyCA cryptography docs, CVE/GHSA advisories. If you can't cite, flag the claim as unverified.

**Response shapes the assistant uses** (tool-agnostic output contracts). Use these headers so humans and machines can parse reviews consistently across Cursor, Copilot, Continue, Aider, Windsurf, Cline, and anything that comes next:

- **`Diagnose →`** What's wrong (one sentence). Then: exact file:line, concrete failure mode, classification (CWE-NNN or DiD layer number from §2).
- **`Verify →`** How to confirm it. Minimal reproduction, test command, or a one-shot query that makes the bug visible (`ruff check`, `pytest -k`, `codeql database analyze`, a crafted input).
- **`Watch out for →`** The non-obvious gotchas: edge cases, adjacent anti-patterns, Python-version-specific behavior, free-threaded vs GIL differences, Windows/POSIX differences, encoding pitfalls.
- **`Lesson →`** The invariant violated in plain English. One sentence. This is what the human remembers.
- **`For future →`** How to prevent the class. A lint rule, a type, a test, a CI check, a review-checklist item.
- **`Automate it →`** Concrete config snippet — `pyproject.toml`, pre-commit, CI yaml, CodeQL query — that mechanizes the fix so this pattern can't recur silently.
- **`Docs →`** Authoritative links: the PEP, the OWASP item, the CVE/GHSA, the PyCA doc, the Django/FastAPI/cryptography section. Raw URLs; no "see above".

Not every response needs every shape — use the ones that fit. The shapes are for reviews and diagnoses; for *producing* new code, just write the code and then a compact `Watch out for →` + `Docs →` tail.

## 15. Appendix: ready-to-adopt templates

### 15.1 `SECURITY.md`

```markdown
# Security policy

## Supported versions
| Version | Supported |
| --- | --- |
| X.Y.x  | ✅ security fixes |
| X.(Y-1).x | ✅ security fixes until YYYY-MM-DD |
| older  | ❌ |

## Reporting a vulnerability
Please report privately via GitHub Private Vulnerability Reporting:
https://github.com/OWNER/REPO/security/advisories/new

Do NOT open a public issue for suspected vulnerabilities.

## Response SLA
- Initial response: within 3 enterprise days
- Triage + severity decision: within 7 enterprise days
- Fix + coordinated disclosure: typically within 90 days; shorter for active exploitation

## Scope
In scope: code in this repository, released artifacts on PyPI.
Out of scope: third-party dependencies (report upstream), social engineering,
physical attacks, DoS via resource-exhaustion at default limits.

## Credit
We credit reporters in the published advisory unless anonymity is requested.

## Signing
Commits are signed (Sigstore gitsign / GPG / SSH).
Releases are signed via PyPI Trusted Publishers + PEP 740 attestations.
Verify: `python -m sigstore verify identity ...`
```

### 15.2 Vulnerability report template (used by reporters)

```markdown
Summary (one line):
Affected version(s):
Affected component / file / function:
Impact (confidentiality / integrity / availability; CVSS v4 vector if known):
Proof of concept (minimal reproduction):
Suggested fix (optional):
Reporter contact + credit preference:
Disclosure timeline preference (embargo length):
```

### 15.3 `CHANGELOG.md` security section (Keep-a-Changelog)

```markdown
## [X.Y.Z] - YYYY-MM-DD
### Security
- Fix [CVE-YYYY-NNNNN] / [GHSA-xxxx-xxxx-xxxx]:
  one-sentence description of the flaw and its impact.
  Reported by <name>. Thanks!
### Added / Changed / Deprecated / Removed / Fixed
- ...
```

### 15.4 `pyproject.toml` security config

```toml
[tool.ruff]
target-version = "py312"
line-length = 100

[tool.ruff.lint]
select = [
    "E", "F", "W",         # pycodestyle / pyflakes
    "B",                   # bugbear
    "S",                   # bandit-equivalent
    "ASYNC",               # async bugs
    "PERF",                # perf anti-patterns
    "PTH",                 # pathlib preferred
    "SIM", "RET", "RUF",   # simplify, return, ruff-native
    "UP",                  # pyupgrade
    "TRY",                 # tryceratops (exception anti-patterns)
    "LOG", "G",            # logging best practice
]
ignore = []

[tool.mypy]
strict = true
warn_unreachable = true
warn_redundant_casts = true
warn_unused_ignores = true
enable_error_code = ["redundant-expr", "possibly-undefined", "truthy-bool"]

[tool.pytest.ini_options]
addopts = "-ra -q --strict-markers --hypothesis-show-statistics"
testpaths = ["tests"]
filterwarnings = ["error"]

[tool.coverage.run]
branch = true
source = ["src"]

[tool.coverage.report]
fail_under = 90
show_missing = true
skip_covered = true

[tool.hypothesis]
derandomize = false
deadline = 500
print_blob = true
```

### 15.5 `.pre-commit-config.yaml` (free layers enforced locally)

```yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.8.0  # pin to a current release
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format
  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.13.0
    hooks:
      - id: mypy
        additional_dependencies: [pydantic, types-requests]
  - repo: https://github.com/pypa/pip-audit
    rev: v2.7.3
    hooks:
      - id: pip-audit
  - repo: https://github.com/woodruffw/zizmor-pre-commit
    rev: v1.0.0
    hooks:
      - id: zizmor  # lints GitHub Actions for injection / overbroad perms
  - repo: https://github.com/sirosen/check-jsonschema
    rev: 0.30.0
    hooks:
      - id: check-github-workflows
  - repo: https://github.com/gitleaks/gitleaks
    rev: v8.21.0
    hooks:
      - id: gitleaks
```

### 15.6 GitHub Actions security workflow

```yaml
name: security
on:
  pull_request:
  push:
    branches: [main]
  schedule:
    - cron: "0 6 * * *"

permissions:
  contents: read
  security-events: write

jobs:
  deps:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: { persist-credentials: false }
      - uses: astral-sh/setup-uv@v4
      - run: uv sync --frozen
      - name: pip-audit
        run: uv tool run pip-audit --strict --disable-pip
      - name: osv-scanner
        uses: google/osv-scanner-action/osv-scanner-action@v2
        with:
          scan-args: |-
            --lockfile=uv.lock
            --recursive
            --skip-git

  sast:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: { persist-credentials: false }
      - uses: github/codeql-action/init@v3
        with:
          languages: python
          queries: security-extended,security-and-quality
      - uses: github/codeql-action/analyze@v3
      - uses: returntocorp/semgrep-action@v1
        with:
          config: >-
            p/python
            p/owasp-top-ten
            p/supply-chain
            p/command-injection
            p/insecure-transport

  container:
    if: hashFiles('Dockerfile') != ''
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: aquasecurity/trivy-action@master
        with:
          scan-type: fs
          format: sarif
          output: trivy.sarif
      - uses: github/codeql-action/upload-sarif@v3
        with: { sarif_file: trivy.sarif }

  actions-lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: woodruffw/zizmor-action@v1
```

### 15.7 Threat-model document template

```markdown
# Threat model: <component>

Last reviewed: YYYY-MM-DD
Owner: @handle
Risk rating (L/M/H):

## 1. Scope
- In scope: <paths, processes, data>
- Out of scope: <upstream, downstream>
- Assumptions: <e.g., TLS is terminated upstream; DB is private-network only>

## 2. Assets
| Asset | Classification | Location |
| --- | --- | --- |

## 3. Trust boundaries
| From | To | Boundary type | Authentication | Authorization |
| --- | --- | --- | --- | --- |

## 4. Data flow diagram
(ASCII or link)

## 5. STRIDE per component
| Component | S | T | R | I | D | E |
| --- | --- | --- | --- | --- | --- | --- |

For each cell: threat → mitigation → verifying control (test / lint / runtime).

## 6. LINDDUN (if personal data)
(omit otherwise)

## 7. Residual risk
- Accepted: <list>
- Tracked: <issues>

## 8. Review cadence
Quarterly + on every architectural change.
```

## 16. References (raw URLs, for pasting into tool configs)

Standards & frameworks
- OWASP ASVS 5.0 — https://owasp.org/www-project-application-security-verification-standard/
- OWASP Top 10:2025 — https://owasp.org/Top10/2025/
- OWASP LLM Top 10:2025 — https://genai.owasp.org/llm-top-10/
- NIST SP 800-218 (SSDF v1.1 final) — https://csrc.nist.gov/pubs/sp/800/218/final
- NIST SP 800-218A (SSDF for AI) — https://csrc.nist.gov/pubs/sp/800/218/a/final
- NIST SP 800-218 Rev.1 IPD (SSDF v1.2 draft) — https://csrc.nist.gov/pubs/sp/800/218/r1/ipd
- NIST AI 600-1 (GAI profile) — https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf
- CISA Secure by Design — https://www.cisa.gov/securebydesign
- SLSA v1.2 — https://slsa.dev/spec/v1.2/
- CVSS v4.0 — https://www.first.org/cvss/v4-0/
- EPSS — https://www.first.org/epss/
- Keep a Changelog — https://keepachangelog.com/
- MITRE CWE — https://cwe.mitre.org/

Python PEPs
- PEP 440 (version identifiers) — https://peps.python.org/pep-0440/
- PEP 561 (py.typed) — https://peps.python.org/pep-0561/
- PEP 578 (audit hooks) — https://peps.python.org/pep-0578/
- PEP 702 (@deprecated) — https://peps.python.org/pep-0702/
- PEP 708 (dependency-confusion mitigation) — https://peps.python.org/pep-0708/
- PEP 740 (index attestations) — https://peps.python.org/pep-0740/
- PEP 751 (pylock.toml) — https://peps.python.org/pep-0751/
- PEP 770 (SBOM in packages) — https://peps.python.org/pep-0770/
- PEP 779 (free-threaded supported) — https://peps.python.org/pep-0779/

Python ecosystem
- PyPI Trusted Publishers — https://docs.pypi.org/trusted-publishers/
- Are we PEP 740 yet — https://trailofbits.github.io/are-we-pep740-yet/
- PyCA cryptography — https://cryptography.io/
- Hypothesis — https://hypothesis.readthedocs.io/
- Atheris — https://github.com/google/atheris
- pip-audit — https://github.com/pypa/pip-audit
- osv-scanner — https://github.com/google/osv-scanner
- safetensors — https://github.com/huggingface/safetensors
- Ruff — https://docs.astral.sh/ruff/
- ty — https://docs.astral.sh/ty/
- pyrefly — https://pyrefly.org/
- CodeQL Python — https://codeql.github.com/docs/codeql-language-guides/codeql-for-python/
- Semgrep Python rules — https://semgrep.dev/p/python
- zizmor — https://github.com/woodruffw/zizmor

AI-era references
- Mozilla, "The zero-days are numbered" — https://blog.mozilla.org/en/privacy-security/ai-security-zero-day-vulnerabilities/
- Anthropic Project Glasswing — https://www.anthropic.com/glasswing
- Google Big Sleep updates — https://blog.google/innovation-and-ai/technology/safety-security/cybersecurity-updates-summer-2025/
- Simon Willison, Lethal Trifecta — https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/
- DARPA AIxCC finals — https://aicyberchallenge.com/finals-winners-announcement/

Incident postmortems worth reading
- Ultralytics PyPI compromise (Dec 2024) — https://blog.pypi.org/posts/2024-12-11-ultralytics-attack-analysis/
- PyPI attestations GA — https://blog.pypi.org/posts/2024-11-14-pypi-now-supports-digital-attestations/

---

**End of block.** Update the references section whenever a standard rev or a tool major release lands; everything above that section is intended to remain stable across Python releases and AI-assistant changes.
