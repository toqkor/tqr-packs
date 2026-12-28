---
type: Runbook
title: "Runbook: Static Analysis Stack"
description: "Ruff S rules, Semgrep, Bandit, Mypy strict, and pip-audit in CI."
tags: [coding, python, static-analysis, ruff, semgrep]
status: stable
generated: { by: "process:tqr-import-pipeline", at: "2026-10-20T07:40:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-10-20T07:40:00Z" }
stale_after: "2027-04-20"
ccm_layer: runbooks
domain: coding
subdomain: security
tqr_version: "2026.10.20"
---

# Stage 1h — Static Analysis Stack

> **Time:** ~2 hours · **Prerequisites:** Stage 0 + Stage 1 parent + 02a–02g · **Iceberg quadrant:** AI-augmentable (config) and AI-resistant (rule design)
> **Learning objective:** Layer Ruff, Bandit, mypy, Semgrep and CodeQL so each catches what the others miss; integrate via `pre-commit` locally and CI in production.
> **Environment:** stdlib + `ruff` + `bandit` + `mypy` + `semgrep` + `pre-commit`. CodeQL via GitHub Actions only.

---

## Why this sub-file matters

Stage 1's previous seven sub-files build *reflexes* — the safe pattern is the path of least resistance. Static analysis is the *safety net* for the times when the reflex fails. No single tool is sufficient; together, they catch overlapping but distinct bug classes at increasing cost.

Three concrete payoffs:

1. **Pre-commit refuses bad code at `git commit`** — the developer never even pushes a `pickle.loads`, an `assert` as a runtime check, or an `f"…WHERE id={x}"` SQL string. Defense in depth at the keystroke.
2. **CI runs the slower analyzers** (Semgrep, CodeQL, mypy `--strict`) on every PR. They catch what Ruff and Bandit miss — cross-file taint, type confusion, and patterns specific to your codebase.
3. **Each tool has a different cost / value sweet spot.** Ruff is free at every save; CodeQL takes 10–30 minutes per PR. The right configuration runs each at the right cadence.

This sub-file is intentionally configuration-heavy. The goal is a `pre-commit` config and a CI workflow you can drop into any new project on day one and have the entire Stage 1 discipline enforced automatically.

---

## Concept 1 — Defense in depth across analyzers

Each tool has a sweet spot. Layering produces overlapping coverage so a missed pattern by one is caught by another.

| Tool | Speed | Catches | Misses | Cadence |
|---|---|---|---|---|
| **Ruff** (with `S`-rules from flake8-bandit) | < 1s | hardcoded passwords, `pickle.loads`, `yaml.load`, `subprocess(shell=True)`, weak hashes | inter-procedural taint, semantic bugs | every save, pre-commit |
| **Bandit** | seconds | similar to Ruff S; richer plugins; `assert` detection | taint flow across files | pre-commit, CI |
| **mypy / pyright `--strict`** | seconds–minutes | `Any` leaks, type confusion, signature drift, unbounded protocols | runtime values | pre-commit (changed files), CI (full) |
| **Semgrep** (`p/python`, `p/owasp-top-ten`, custom) | seconds | YAML-pattern matches across files; OWASP rulesets; project-specific patterns | deep semantic bugs | CI |
| **CodeQL** (`security-extended`, `security-and-quality`) | 10–30 min | deep semantic + multi-step taint analysis | speed; false positives on dynamic code | CI nightly + on-demand |
| **Pyre/Pysa** (Meta) | minutes | type-directed taint specific to Python | setup cost; less mature than CodeQL | security-critical repos |

**The rule:** never rely on one layer. Cost-to-value-ordered, *take all five at the cadence they fit.*

---

## Concept 2 — Ruff with `S` rules (the `flake8-bandit` port)

Ruff is the fastest member of the stack — sub-second on most projects. It includes a port of `flake8-bandit` under the `S` prefix; many of the patterns from Stage 1 are caught here.

### Configuration (`pyproject.toml`)

```toml
# pyproject.toml
[tool.ruff]
line-length = 100
target-version = "py313"
extend-exclude = ["build", "dist"]

[tool.ruff.lint]
select = [
    "E",    # pycodestyle errors
    "F",    # pyflakes
    "B",    # flake8-bugbear (broad-except, mutable defaults, etc.)
    "S",    # flake8-bandit (security)
    "C4",   # comprehensions
    "PIE",  # misc bugs
    "PT",   # pytest style
    "RUF",  # ruff-specific
    "UP",   # pyupgrade
    "I",    # isort
    "SIM",  # simplify
    "TCH",  # type-checking imports
]
ignore = [
    "E501",       # line length: leave to formatter
    "S101",       # 'assert' — Bandit catches it; Ruff false-positives in test files
]

[tool.ruff.lint.per-file-ignores]
"tests/**/*.py" = ["S101"]   # tests legitimately use assert
```

### Important `S`-rule examples

| Rule | Catches | Stage 1 sub-file |
|---|---|---|
| `S101` | `assert` (use only in tests) | 02c |
| `S102` | `exec` | 02e |
| `S103` | bad file permissions | 02g |
| `S105` / `S106` / `S107` | hardcoded password constants / arguments / function-default | 02g |
| `S108` | hardcoded `/tmp/` paths | 02e |
| `S110` / `S112` | `try/except/pass`, `try/except/continue` | 02c |
| `S113` | request without timeout | 02e, Stage 3 |
| `S301` | `pickle.loads` | 02d |
| `S307` | `eval` | 02e |
| `S324` | weak hash for security (MD5/SHA-1 without `usedforsecurity=False`) | 02f |
| `S501` | `verify=False` on requests | 02f |
| `S506` | unsafe YAML load | 02d |
| `S602` / `S603` / `S604` / `S605` | `subprocess` with `shell=True`, `os.system`, `Popen` shell true | 02e |
| `S608` | hardcoded SQL in calls (heuristic for SQLi) | 02e |

### Run locally

```bash
$ ruff check --select S .
# >>> All checks passed!

# When a finding is a false positive, suppress with a noqa pointing to the rule:
# subprocess.run(["safe-cmd", arg], shell=True)  # noqa: S602  -- justification here
```

The `# noqa: <rule>` pattern requires a rationale comment for any reviewer to accept it. Treat suppressions as code that must pass review.

---

## Concept 3 — Bandit specifics

Bandit overlaps with Ruff but has plugins Ruff doesn't yet implement, and a richer reporting model.

### Configuration (`.bandit` or `pyproject.toml`)

```toml
# pyproject.toml
[tool.bandit]
exclude_dirs = ["tests", "build", "dist"]
skips = []                # never blanket-skip; accept specific findings via per-file
```

### Run locally

```bash
$ bandit -r src/
# Run 'pip install bandit[toml]' for pyproject.toml support
# >>> ...
# >>> Test results:
# >>> No issues identified.
```

### When Ruff `S` and Bandit overlap

For a given finding:
- If both flag it, fix it.
- If only Ruff flags it (Bandit doesn't have the rule yet) — fix it.
- If only Bandit flags it (e.g., some plugin patterns) — fix it.
- Bandit's HTML / SARIF report is useful when you need to deliver a report to security review.

### Suppression discipline

```python
import subprocess
# nosec B602: shell=True required because the shell built-in 'cd' precedes the binary;
# the argv elements are explicit literals from a closed whitelist.
subprocess.run("cd /opt && my-binary", shell=True)
```

`# nosec` suppresses Bandit. Always include the rule code (B602) and the rationale on the same line. Reviewers reject any `# nosec` without a rationale.

---

## Concept 4 — mypy / pyright `--strict`

Type checking is the safety net for *type confusion* — a category of bug that often wears a security cost. A function that takes `dict[str, Any]` cannot be defended; a function that takes `UserCreate` cannot be confused.

### Configuration (`pyproject.toml`)

```toml
[tool.mypy]
python_version = "3.13"
strict = true                    # turns on every strict flag
disallow_any_explicit = true     # ban `Any` in annotations
warn_return_any = true
warn_unreachable = true
no_implicit_optional = true
plugins = ["pydantic.mypy"]      # if using Pydantic

[[tool.mypy.overrides]]
module = ["tests.*"]
disallow_untyped_decorators = false   # pytest fixtures are dynamically typed
```

### What `strict` enables

`mypy --strict` is shorthand for `--warn-unused-configs --disallow-any-generics --disallow-subclassing-any --disallow-untyped-calls --disallow-untyped-defs --disallow-incomplete-defs --check-untyped-defs --disallow-untyped-decorators --no-implicit-optional --warn-redundant-casts --warn-unused-ignores --warn-return-any --no-implicit-reexport --strict-equality --strict-concatenate`.

Of these, the *security-relevant* flags are:
- `--disallow-any-generics` — `list` becomes a hole; `list[str]` is required.
- `--disallow-untyped-defs` — every function parameter must be annotated.
- `--strict-equality` — comparing `bytes` to `str` is now an error (the source of many encoding-confusion bugs).

### `pyright --strict`

`pyright` is the alternative (Microsoft, Rust-based, faster for incremental checking). Same `strict` philosophy; configured in `pyproject.toml` under `[tool.pyright]`. Either is fine; many teams run both because they catch slightly different things.

### CI vs pre-commit

Mypy on a full project takes seconds-to-minutes. Strategy:
- **Pre-commit:** mypy on changed files only.
- **CI:** mypy on the full project. Block merge on any new error.

```yaml
# .pre-commit-config.yaml — mypy on changed files
- repo: https://github.com/pre-commit/mirrors-mypy
  rev: v1.13.0
  hooks:
    - id: mypy
      args: ["--strict"]
      additional_dependencies: ["pydantic", "structlog"]
      pass_filenames: false      # so mypy can resolve types across changed files
      exclude: ^tests/.*$         # if test infrastructure isn't strict-clean yet
```

(You noted earlier that `pass_filenames: false` interacts with pre-commit's `exclude`; the practical fix is to put excludes inside `pyproject.toml`'s `[tool.mypy]` section as well, where mypy itself enforces them.)

---

## Concept 5 — Semgrep

Semgrep matches *patterns* in code (not just lines): you can express "any call to `subprocess.*` with `shell=True`" once, in YAML, and it matches every call across the codebase.

### Default rulesets to enable

```yaml
# .semgrep.yml — minimal config; add custom rules below
extends:
  - p/python                  # community Python rules
  - p/owasp-top-ten           # OWASP-aligned
  - p/cwe-top-25              # CWE Top 25
  - p/supply-chain            # supply-chain patterns
  - p/command-injection
  - p/insecure-transport
  - p/sql-injection
```

### A custom rule for your codebase

```yaml
# .semgrep.yml — refuse new pickle imports anywhere
rules:
  - id: no-new-pickle-import
    pattern: |
      import pickle
    message: pickle is forbidden; use json + HMAC or safetensors (see Stage 1d)
    languages: [python]
    severity: ERROR
    paths:
      exclude:
        - "tests/**"
```

```yaml
# Refuse f-string SQL anywhere
rules:
  - id: no-fstring-sql
    pattern-either:
      - pattern: $CUR.execute(f"SELECT...")
      - pattern: $CUR.execute(f"INSERT...")
      - pattern: $CUR.execute(f"UPDATE...")
      - pattern: $CUR.execute(f"DELETE...")
    message: parameterize SQL; never f-string interpolation (CWE-89)
    languages: [python]
    severity: ERROR
```

### Run

```bash
$ semgrep --config p/python --config .semgrep.yml --error
# >>> running 100+ rules ...
# >>> 0 findings.
```

Semgrep's `--error` flag exits non-zero on any finding — wire it into CI so failures block merge.

---

## Concept 6 — CodeQL

CodeQL is GitHub's deep-semantic analyzer. It builds a *database* of your codebase and runs queries against it. Slower than every other tool here (10–30 min for a non-trivial repo), but catches multi-step taint flows the lighter tools miss.

### Enable on a public or GitHub-hosted private repo

```yaml
# .github/workflows/codeql.yml
name: CodeQL
on:
  push: { branches: [main] }
  pull_request: { branches: [main] }
  schedule: [{ cron: "37 3 * * 0" }]   # weekly full scan

jobs:
  analyze:
    runs-on: ubuntu-latest
    permissions:
      security-events: write
      contents: read
    steps:
      - uses: actions/checkout@v4
      - uses: github/codeql-action/init@v3
        with:
          languages: python
          queries: security-extended,security-and-quality
      - uses: github/codeql-action/analyze@v3
```

### What CodeQL catches that the others don't

- **Multi-step taint** — user input flows through three function calls into `subprocess.run`. Bandit doesn't track flows; Semgrep tracks limited flows; CodeQL tracks them deeply.
- **Cross-file** — input enters in `views.py`, becomes a query parameter in `models.py`, ends up in `db.py`. Lighter tools see only one file at a time.
- **Variant analysis** — given a known CVE pattern, find every other place in the codebase matching the same pattern. Stage 7 uses this for patch archaeology.

### Cost

CodeQL is free for public repos and GitHub Advanced Security customers. Self-hosted alternatives include the open-source CodeQL CLI (results not uploaded to GitHub).

---

## Concept 7 — `pre-commit` configuration

`pre-commit` is the orchestrator. One config file runs all the fast tools at `git commit` time; the slow tools run in CI.

### `.pre-commit-config.yaml`

```yaml
# .pre-commit-config.yaml — drop into project root
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.7.0
    hooks:
      - id: ruff
        args: ["--fix", "--exit-non-zero-on-fix"]
      - id: ruff-format

  - repo: https://github.com/PyCQA/bandit
    rev: 1.7.10
    hooks:
      - id: bandit
        args: ["-c", "pyproject.toml", "-r", "src"]
        additional_dependencies: ["bandit[toml]"]

  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.13.0
    hooks:
      - id: mypy
        args: ["--strict"]
        additional_dependencies: ["pydantic>=2", "structlog", "types-PyYAML"]
        pass_filenames: false

  - repo: https://github.com/Yelp/detect-secrets
    rev: v1.5.0
    hooks:
      - id: detect-secrets
        args: ["--baseline", ".secrets.baseline"]

  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v5.0.0
    hooks:
      - id: check-added-large-files
      - id: check-merge-conflict
      - id: end-of-file-fixer
      - id: trailing-whitespace
      - id: check-yaml
      - id: check-toml
      - id: detect-private-key

  - repo: local
    hooks:
      - id: no-pickle
        name: refuse new pickle imports
        language: pygrep
        entry: '^import pickle'
        files: '^src/.*\.py$'
```

### Install once per clone

```bash
$ pip install pre-commit
$ pre-commit install
$ pre-commit run --all-files       # initial sweep
```

Subsequent `git commit` runs pre-commit automatically. `pre-commit autoupdate` bumps the rev pins.

---

## Concept 8 — CI integration

The CI workflow runs the same fast checks as pre-commit (defense in depth — pre-commit can be skipped) plus the slow analyzers.

### `.github/workflows/security.yml`

```yaml
name: Security
on:
  push: { branches: [main] }
  pull_request:
  schedule: [{ cron: "0 5 * * *" }]   # nightly

jobs:
  fast:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.13" }
      - run: pip install ruff bandit mypy pydantic structlog
      - run: ruff check --select E,F,B,S,C4,PIE,PT,RUF,UP,I,SIM .
      - run: bandit -c pyproject.toml -r src
      - run: mypy --strict src

  semgrep:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: returntocorp/semgrep-action@v1
        with:
          config: >-
            p/python
            p/owasp-top-ten
            p/supply-chain
            p/command-injection
            p/insecure-transport

  pip-audit:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.13" }
      - run: pip install pip-audit
      - run: pip-audit --strict          # also see Stage 6

  osv-scanner:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: google/osv-scanner-action/osv-scanner-action@v2
        with:
          scan-args: |-
            --lockfile=pylock.toml
            --recursive
            --skip-git

  codeql:
    if: github.event_name != 'pull_request' || github.event.pull_request.head.repo.full_name == github.repository
    runs-on: ubuntu-latest
    permissions: { security-events: write, contents: read }
    steps:
      - uses: actions/checkout@v4
      - uses: github/codeql-action/init@v3
        with:
          languages: python
          queries: security-extended,security-and-quality
      - uses: github/codeql-action/analyze@v3
```

The `if:` guard on the CodeQL job avoids running it on forks (which won't have access to the security-events permission anyway).

---

## Anti-pattern ↔ Safe-pattern catalog

### Pair 1 — No pre-commit (CWE-1059)

```bash
# Noncompliant — no automated check; relies on developer memory
$ git commit -m "fix"
```

```bash
# Compliant
$ pre-commit install                   # one-time
$ git commit -m "fix"                  # ruff/bandit/mypy/detect-secrets all run
```

### Pair 2 — Ruff without `S` rules

```toml
# Noncompliant
[tool.ruff.lint]
select = ["E", "F"]
```

```toml
# Compliant
[tool.ruff.lint]
select = ["E", "F", "B", "S", "C4", "PIE", "RUF", "I"]
```

### Pair 3 — `# noqa` without rationale

```python
# Noncompliant
subprocess.run(cmd, shell=True)  # noqa
```

```python
# Compliant
subprocess.run(cmd, shell=True)  # noqa: S602 — required for shell built-in `cd`; argv whitelisted upstream
```

### Pair 4 — mypy without `--strict`

```toml
# Noncompliant
[tool.mypy]
python_version = "3.13"
```

```toml
# Compliant
[tool.mypy]
python_version = "3.13"
strict = true
disallow_any_explicit = true
```

### Pair 5 — CI without security gate

```yaml
# Noncompliant — only runs unit tests; no security gate
jobs:
  test:
    steps: [{ run: pytest }]
```

```yaml
# Compliant
jobs:
  test: ...
  security:
    steps:
      - run: ruff check --select S .
      - run: bandit -r src
      - run: mypy --strict src
      - run: semgrep --config p/python --error
      - run: pip-audit
```

### Pair 6 — `# type: ignore` everywhere

```python
# Noncompliant — broad ignore; permanent
def f(x):  # type: ignore
    ...
```

```python
# Compliant — precise; explained; tracked
def f(x: SomeType) -> ReturnType:
    return cast(ReturnType, x.foo)  # type: ignore[no-any-return]  # external lib lacks stubs
```

### Pair 7 — Disabled Bandit rule without rationale

```toml
# Noncompliant
[tool.bandit]
skips = ["B301", "B602"]              # nope — those are critical
```

```toml
# Compliant
[tool.bandit]
skips = []
# Per-file overrides via per-file-ignores in Ruff, or # nosec on the line, with rationale
```

### Pair 8 — No CodeQL

The fix here is enabling CodeQL — for any project of meaningful size, CodeQL is free for public repos and worth its weight for private ones.

---

## Try-it-yourself prompts

```bash
# 1. Run Ruff on a deliberately unsafe file. Predict findings.
$ cat > /tmp/bad.py <<'EOF'
import pickle, subprocess
def load(b): return pickle.loads(b)
def run(cmd): subprocess.run(cmd, shell=True)
EOF
$ ruff check --select S /tmp/bad.py
# Predict: how many findings? which rule codes?
```

```bash
# 2. Bandit on the same file.
$ bandit /tmp/bad.py
# Compare findings to Ruff's.
```

```bash
# 3. Mypy --strict on a file with implicit Any.
$ cat > /tmp/anys.py <<'EOF'
def handle(data):
    return data["name"]
EOF
$ mypy --strict /tmp/anys.py
# Predict the error.
```

```bash
# 4. Semgrep with a single custom rule.
$ cat > /tmp/no-eval.yml <<'EOF'
rules:
  - id: no-eval
    pattern: eval(...)
    message: never use eval
    languages: [python]
    severity: ERROR
EOF
$ echo "x = eval(input())" > /tmp/has-eval.py
$ semgrep --config /tmp/no-eval.yml /tmp/has-eval.py
# Predict the rule match.
```

(Answers: 1 → S301 pickle.loads, S602 subprocess shell=True. 2 → similar findings (B301, B602) plus possibly more. 3 → "Function is missing a type annotation" for `handle`. 4 → matches `eval(input())`.)

---

## Hands-on lab — the standard project scaffold

**Goal.** Build a `secure-python-template/` directory you can `cookiecutter` (or just copy) into every new project. It should include:

1. `pyproject.toml` with Ruff, Bandit, mypy strict configurations.
2. `.pre-commit-config.yaml` running all the Stage 1h tools.
3. `.github/workflows/security.yml` with the four-job security workflow.
4. `.semgrep.yml` with custom rules for the patterns you care about (no pickle, no f-string SQL, no `verify=False`, no `assert` in src/).
5. `.gitignore` with `.env`, `*.key`, etc.
6. `.secrets.baseline` (run `detect-secrets scan > .secrets.baseline` once).
7. `SECURITY.md` template (Stage 7 fleshes this out).
8. A README documenting how to install and what each tool catches.

**Time:** ~60 minutes.

### Verify

Drop a deliberately-bad file into `src/`:

```python
# src/bad_demo.py
import pickle, subprocess, hashlib
def load(b): return pickle.loads(b)               # S301
def run(cmd): subprocess.run(cmd, shell=True)     # S602
def hash_pw(p): return hashlib.md5(p).hexdigest() # S324
HARDCODED = "sk_live_abc123"                      # S105 (in some configs)
```

Run:
```bash
$ pre-commit run --all-files
# Expect failures from ruff, bandit, mypy, detect-secrets.
```

Each tool flags different aspects:
- Ruff: `S301`, `S602`, `S324`, `S105`.
- Bandit: `B301`, `B602`, `B324`, `B105`.
- mypy: at least the missing annotations.
- detect-secrets: the `sk_live_abc123` literal.

The artifact: drop the scaffold into `conda-helpers/templates/secure-python/`. Reused on every new project.

---

## Tools used in this sub-file

| Tool | Purpose | Install | Catches | Misses | Docs |
|---|---|---|---|---|---|
| Ruff | All-in-one fast linter incl. flake8-bandit (`S`) | `conda install ruff` | static patterns | inter-procedural | docs.astral.sh/ruff |
| Bandit | Security-focused linter | `conda install bandit` | static patterns; `assert` | taint flow | bandit.readthedocs.io |
| mypy | Static type checker | `conda install mypy` | type confusion, `Any` leaks | runtime | mypy.readthedocs.io |
| pyright | Microsoft's Rust-based type checker | `npm i -g pyright` or `conda install pyright` | similar to mypy | runtime | github.com/microsoft/pyright |
| Semgrep | YAML-pattern matching across files | `conda install -c conda-forge semgrep` | patterns; OWASP rulesets | deep semantics | semgrep.dev |
| CodeQL | Deep semantic + multi-step taint | GitHub Action | wide; deep | speed | codeql.github.com |
| pre-commit | Orchestrator | `conda install pre-commit` | runs all of the above at commit | nothing on its own | pre-commit.com |
| detect-secrets | Secret scanning | `pip install detect-secrets` | known token formats | unknown | github.com/Yelp/detect-secrets |

---

## References

- Ruff documentation, `S` rules: `docs.astral.sh/ruff/rules/#flake8-bandit-s`
- Bandit rule index: `bandit.readthedocs.io/en/latest/plugins/index.html`
- mypy command line reference: `mypy.readthedocs.io/en/stable/command_line.html`
- mypy `--strict` flags: `mypy.readthedocs.io/en/stable/command_line.html#cmdoption-mypy-strict`
- pyright: `github.com/microsoft/pyright`
- Semgrep docs: `semgrep.dev/docs`
- Semgrep rule registry: `semgrep.dev/explore`
- CodeQL: `codeql.github.com`
- CodeQL Python queries: `github.com/github/codeql/tree/main/python/ql/src/Security`
- pre-commit: `pre-commit.com`
- pre-commit hooks index: `pre-commit.com/hooks.html`
- detect-secrets: `github.com/Yelp/detect-secrets`
- Pyre / Pysa: `pyre-check.org/docs/pysa-basics/`
- Real Python — *Linting Python with Ruff*: `realpython.com/ruff-python/`
- Trail of Bits — *Effective static analysis at scale* (general guidance): `blog.trailofbits.com`

---

## Connections

- **Back to all of Stage 1** — every sub-file's discipline is enforced by some combination of these tools.
- **Forward to Stage 2** — Hypothesis and Atheris add *dynamic* analysis to complement these *static* analyzers.
- **Forward to Stage 6** — `pip-audit` and `osv-scanner` join this CI workflow as the supply-chain layer.
- **Forward to Stage 7** — CodeQL variant analysis is the AI-augmented fix for "find every place this CVE pattern occurs in our codebase."

---

## Self-check

1. Why isn't Bandit alone sufficient?
2. What does mypy `--strict` enable that the default doesn't?
3. Why run pre-commit *and* CI checks?
4. When would you write a custom Semgrep rule?
5. What does CodeQL catch that Semgrep does not?
6. Why is `# noqa` without a rule code or rationale a bad practice?
7. What's the right place to put mypy excludes — `.pre-commit-config.yaml` or `pyproject.toml`?
8. Which two scanners overlap most heavily, and why is the overlap intentional?

<details>
<summary>Answers</summary>

1. Bandit catches static patterns but doesn't follow taint across functions or files; mypy catches type confusion Bandit ignores; Semgrep adds custom and OWASP rulesets; CodeQL adds deep semantic taint. Each catches a category the others miss.
2. The strict aggregate enables: disallowed-`Any`-generics, disallow-untyped-defs, disallow-incomplete-defs, check-untyped-defs, no-implicit-optional, warn-redundant-casts, warn-unused-ignores, warn-return-any, no-implicit-reexport, strict-equality, strict-concatenate. The default permits implicit `Any`; strict makes them errors.
3. Pre-commit can be bypassed with `--no-verify`. CI is the non-bypassable gate. Defense in depth — both run; if either catches, the bad code is stopped.
4. When you have a project-specific anti-pattern (e.g., "never use this internal API outside this module"), or when an OWASP/community rule doesn't exist for your concern. Custom rules also encode incident learnings — every CVE you ship gets a Semgrep rule that prevents recurrence.
5. Multi-step inter-procedural taint flows; cross-file dataflow; full-AST queries that go deeper than pattern matching. Semgrep is fast pattern matching; CodeQL is slow semantic analysis.
6. The rule code documents what was suppressed (so reviewers can decide if the suppression is right). The rationale documents why. Without both, future maintainers have no way to revisit the decision; suppressions accumulate and erode the analyzer's value.
7. `pyproject.toml` (under `[tool.mypy]`). Pre-commit's `exclude` interacts oddly with `pass_filenames: false`; mypy's own config is authoritative and traveled-with-code.
8. Ruff (`S` rules) and Bandit. Both port the same flake8-bandit ruleset; Ruff is faster and more comprehensive day-to-day, Bandit has additional plugins and is the established name in security tooling. Running both is intentional belt-and-suspenders — sometimes one ships a fix the other lags on.

</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** static analysis is the safety net; the reflexes from 02a–02g are the first net. Both. Always.
- **For future →** every new project starts from the `secure-python-template/` scaffold. The pre-commit and CI configurations are committed before the first feature line.
- **Automate it →** this entire sub-file is automation. The artifact is the scaffold; the daily benefit is the analyzers running without you thinking about them.
- **Utility improvement →** `conda-helpers/templates/secure-python/` from the lab. Reused on every new project; updated quarterly when tools rev. Cross-platform (pure-config, pure Python).
- **Watch out for →** suppression rot. `# noqa` and `# type: ignore` accumulate; review them in PR. A repo with 100+ unexplained suppressions has effectively no static analysis.
- **Post-mortem →** every quarter, run `git grep -nE "noqa|nosec|type: ignore"` and audit. Each entry should have a rule code and a one-line rationale. Treat the unexplained ones as findings.

---

**Docs →** Store this sub-file at `docs/learning/security/02h-static-analysis-stack.md`. Cross-link from `02-stage1-defensive-python.md`.

---

**Stage 1 complete.** You now have the eight reflexes, the safety net, and the lab artifacts that should land in `conda-helpers/security/` (`safe_types.py`, `boundary/`, `error_handlers.py`, `signed_json_cache.py`, `safetensors_io.py`, `safe_shell.py`, `safe_paths.py`, `passwords.py`, `tokens.py`, `secret_logging/`, `secure-python-template/`).

**Next:** [`03-stage2-test-as-defense.md`](./03-stage2-test-as-defense.md) — Test as Defense.
