---
type: Runbook
title: "Runbook: Defensive Python Core Hub"
description: "Stage 1 hub: boundary parsing, error handling, injection defense, and crypto."
tags: [coding, python, security, defensive-programming]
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

# Stage 1 — Defensive Python (parent hub)

> **Time:** ~30 hours total across 8 sub-files · **Prerequisites:** Stage 0 · **Iceberg quadrant:** AI-augmentable
> **Learning objective:** Make untrusted input *survivable* in pure Python before any framework touches it. By the end of Stage 1, the safe pattern should be your reflex; the unsafe pattern should require effort.
> **Environment:** sub-files declare their own; the parent uses stdlib + Pydantic v2, pyca/cryptography, argon2-cffi, Bandit, Ruff, mypy. Conda env at the bottom of this file.

---

## Why this stage matters

Stage 0 was about principles. Stage 1 is about *reflexes*. The Stage 0 principles tell you what to want; Stage 1 builds the muscle memory to do it without thinking.

Most Python CVEs are reflex failures — the developer knew, in some abstract sense, that `pickle.loads` on untrusted data is dangerous, but their hands typed it anyway because the surrounding code was using pickle for trusted data and the boundary blurred. Stage 1 fixes the reflex by making the safe pattern *the default that costs no extra typing*.

Three concrete examples that motivate the eight sub-files:

1. **Pickle RCE.** A Python data-science project shipped a pickle-based cache, then later added a "share my model" feature. Untrusted bytes flowed into `pickle.loads`. The fix was not "validate the pickle" — there is no such thing. The fix was *use a format that is by-construction RCE-safe* (Stage 1d).
2. **PyJWT algorithm confusion (CVE-2022-29217).** A library called `jwt.decode(token, key)` without an explicit `algorithms=` list, and the token's `alg` header chose for them. The fix was a one-line type discipline: always pass `algorithms=["RS256"]` (Stage 1f and Stage 4).
3. **`subprocess(shell=True)` with f-string interpolation.** A developer wrote `subprocess.run(f"convert {filename}", shell=True)` for a feature that only ever ran on trusted filenames in dev — until a customer-uploaded filename containing `;` reached production. The fix was the default safe pattern: `subprocess.run(["convert", filename], shell=False)` (Stage 1e).

In all three cases, the developer *knew* the rule. The rule failed because it was not the path of least resistance. Stage 1 makes the rule the path of least resistance.

---

## Stage 1 sub-files

Read in order on the first pass. Each sub-file is self-contained on a second pass.

| Sub-file | Topic | One-line takeaway | Time |
|---|---|---|---|
| [`02a-type-driven.md`](./02a-type-driven-design.md) | Type-driven design | Make illegal states unrepresentable. | ~5 h |
| [`02b-boundary-parsing.md`](./02b-boundary-parsing.md) | Boundary parsing | Parse at the edge with `extra="forbid"`; trust the type within. | ~4 h |
| [`02c-error-handling.md`](./02c-error-handling.md) | Error handling | Narrow `except`, `raise … from`, `assert` is not a runtime check. | ~3 h |
| [`02d-safe-deserialization.md`](./02d-safe-deserialization.md) | Safe deserialization | Pickle is RCE; safetensors and tomllib instead. | ~4 h |
| [`02e-injection-prevention.md`](./02e-injection-prevention.md) | Injection prevention | `shell=False`, parameterized SQL, `Path.resolve().is_relative_to`, autoescape. | ~5 h |
| [`02f-cryptography.md`](./02f-cryptography.md) | Cryptography | `secrets`, `hmac.compare_digest`, pyca/cryptography. | ~4 h |
| [`02g-secrets-hygiene.md`](./02g-secrets-hygiene.md) | Secrets hygiene | Redacting `__repr__`, env vars, structlog filters. | ~3 h |
| [`02h-static-analysis-stack.md`](./02h-static-analysis-stack.md) | Static analysis | Ruff S + Bandit + mypy `--strict` + Semgrep + CodeQL. | ~2 h |

---

## How the eight reflexes connect

Stage 1 is not eight independent skills — it is one skill seen from eight angles. The unifying spine is **Parse, don't validate** (Stage 0, Concept 3) extended in two directions:

1. **Inward** — once parsed, internals trust the type. (02a, 02b, 02c, 02d.)
2. **Outward** — when crossing a trust boundary in the *other* direction (calling out to subprocesses, databases, templates, the OS, the network, the user's filesystem), encode safely. (02e, 02f, 02g.)

The static-analysis stack (02h) is the safety net that catches the rare moment your reflex fails.

```
                          [Untrusted input]
                                 │
                       ┌─────────▼─────────┐
                       │  Pydantic strict, │  ◀─ 02a (types) + 02b (boundary)
                       │  extra="forbid",  │
                       │  frozen=True      │
                       └─────────┬─────────┘
                                 │
                          [Typed, parsed value]
                                 │
                       ┌─────────▼─────────┐
                       │ Internal logic    │  ◀─ 02c (errors)
                       │ trusts the type   │
                       └─────────┬─────────┘
                                 │
              ┌──────────────────┼──────────────────┐
              ▼                  ▼                  ▼
        [Disk / pickle?]   [Subprocess?]      [DB / template?]
            02d                02e                 02e
              │                  │                   │
              ▼                  ▼                   ▼
        [Crypto / secrets at every step] ◀─ 02f + 02g
```

The static analysis stack (02h) wraps the whole picture in pre-commit and CI gates so you catch a slipped reflex before review.

---

## Stage 1 hands-on lab — `safeconf`

A 60–90 minute synthesis lab that exercises all eight sub-files. Build a small library that loads a config file safely.

### Goal

A `safeconf.load(path)` function that:

1. Detects the file type from extension (`.toml`, `.yaml`/`.yml`, `.json`).
2. Parses with the **stdlib-first** safe parser for that type:
   - `.toml` → `tomllib`
   - `.json` → `json`
   - `.yaml`/`.yml` → `yaml.safe_load` only (PyYAML must be installed for this branch)
3. Validates the result against a Pydantic model with `strict=True, extra="forbid", frozen=True`.
4. Raises a custom `ConfigError` hierarchy on any failure — never a bare `Exception`.
5. Emits a structured audit-log line on every load attempt (success or failure) using `structlog`, with file path, parse type, and outcome — but **never** the parsed values (those may contain secrets).
6. Has a function-level invariant: if the file declares `tls: true`, then `cert_path` and `key_path` must be present and absolute. Encode the invariant in a `model_validator(mode="after")`.

### Starter code — drop into a `safeconf/` directory

```python
# safeconf/errors.py — custom exception hierarchy (Stage 1c)
class ConfigError(Exception): ...
class ConfigParseError(ConfigError): ...
class ConfigValidationError(ConfigError): ...
class ConfigInvariantError(ConfigError): ...
```

```python
# safeconf/model.py — Pydantic model with invariant (Stage 1a, 1b)
from pathlib import Path
from typing import Annotated
from pydantic import BaseModel, ConfigDict, Field, model_validator

class AppConfig(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    host: Annotated[str, Field(min_length=1, max_length=253)]
    port: Annotated[int, Field(ge=1, le=65535)]
    tls: bool = False
    cert_path: Path | None = None
    key_path: Path | None = None

    @model_validator(mode="after")
    def _tls_invariant(self):
        if self.tls and (self.cert_path is None or self.key_path is None):
            raise ValueError("tls=true requires cert_path and key_path")
        if self.tls:
            for p in (self.cert_path, self.key_path):
                if not p.is_absolute():
                    raise ValueError(f"{p} must be absolute under tls=true")
        return self
```

```python
# safeconf/loader.py — safe parsing + audit log (Stage 1b, 1d, 1g)
from __future__ import annotations
import json, tomllib
from pathlib import Path
import structlog
from .errors import ConfigError, ConfigParseError, ConfigValidationError
from .model import AppConfig

log = structlog.get_logger("safeconf")

def _parse(path: Path) -> dict:
    suffix = path.suffix.lower()
    if suffix == ".toml":
        with path.open("rb") as f:
            return tomllib.load(f)
    if suffix == ".json":
        with path.open("rb") as f:
            return json.load(f)
    if suffix in (".yaml", ".yml"):
        try:
            import yaml  # only required when YAML is used
        except ImportError as e:
            raise ConfigParseError("PyYAML required for .yaml/.yml") from e
        with path.open("rb") as f:
            return yaml.safe_load(f) or {}
    raise ConfigParseError(f"unsupported config format: {suffix}")

def load(path: str | Path) -> AppConfig:
    p = Path(path)
    try:
        raw = _parse(p)
    except (OSError, ValueError, ConfigParseError) as e:
        log.warning("config_load_failed", path=str(p), stage="parse", error=type(e).__name__)
        raise ConfigParseError(str(e)) from e
    try:
        cfg = AppConfig.model_validate(raw)
    except Exception as e:
        log.warning("config_load_failed", path=str(p), stage="validate", error=type(e).__name__)
        raise ConfigValidationError(str(e)) from e
    log.info("config_loaded", path=str(p), kind=p.suffix.lower())
    return cfg
```

### Build steps

1. Create the package layout with `safeconf/__init__.py`, `errors.py`, `model.py`, `loader.py`.
2. Write `tests/test_safeconf.py` with at least:
   - one happy-path test per format,
   - one parse-error test (malformed file),
   - one validation-error test (extra field, wrong type, port out of range),
   - one invariant test (`tls: true` without cert/key).
3. Add Hypothesis property tests for `_parse` (Stage 2 preview): given any byte string, `_parse` raises `ConfigParseError` *or* returns a dict — never any other exception type.
4. Configure `pyproject.toml` with `ruff = ["E", "F", "S", "B"]`, mypy `--strict`, Bandit.
5. Run all the verification commands below.

### Verification commands

```bash
$ pytest -q
# >>> .....                                              [100%]

$ ruff check --select S .
# >>> All checks passed!

$ bandit -r safeconf
# >>> No issues identified.

$ mypy --strict safeconf
# >>> Success: no issues found in 4 source files

$ python -c "from safeconf.loader import load; print(load('app.toml'))"
# >>> AppConfig(host='localhost', port=8443, tls=True, cert_path=PosixPath('/etc/cert.pem'), ...)
```

### Reference solution

Living in `examples/safeconf/` — but write yours first. The reference solution is for comparison after you ship.

---

## Stage 1 environment

Conda env that covers all eight sub-files plus this lab:

```yaml
# environment.yml
name: sec-stage1
channels: [conda-forge]
dependencies:
  - python=3.13
  - pydantic=2.*
  - cryptography=44.*
  - argon2-cffi
  - pyjwt
  - structlog
  - pyyaml             # only if you'll exercise the YAML path of safeconf
  - ruff
  - bandit
  - mypy
  - pre-commit
  - pytest
  - hypothesis         # for the Stage 2 preview tests
```

Create with:
```bash
conda env create -f environment.yml
conda activate sec-stage1
```

---

## Stage 1 self-check (cumulative across sub-files)

After all eight sub-files, you should be able to answer these without notes. Predict, then confirm by re-reading the relevant sub-file.

1. What does `extra="forbid"` defend against, in CWE/OWASP terms?
2. Why is `assert x is not None` not a security control?
3. Name three Python types that, when fed an untrusted byte string, will execute attacker code.
4. What is the difference between `subprocess.run(["a", "b"])` and `subprocess.run("a b", shell=True)` *security-wise* (not just behaviorally)?
5. Why is `==` unsafe for comparing secrets?
6. Why is `random.randbytes(32)` unsafe for tokens?
7. Why is `hashlib.sha256(password.encode()).hexdigest()` an anti-pattern, even with a salt?
8. What does `Path("/srv/uploads").resolve() / user_input` *not* protect against, and what does fix it?
9. Which Ruff rule category (single letter) catches most Stage 1 patterns?
10. If a Bandit finding is a false positive, what is the right way to silence it?

Answers are seeded inline through 02a–02h.

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** untrusted bytes get a *type*, not a `dict`. Once typed, internals trust; outbound calls re-encode at the boundary.
- **For future →** every new public function in your codebase gets a Pydantic boundary or a typed dataclass. No `dict[str, Any]` at module APIs.
- **Automate it →** Ruff S-rules + Bandit + mypy `--strict` in pre-commit on every project. The `pre-commit` config from Stage 1h is the durable artifact.
- **Utility improvement →** create `conda-helpers/security/safeconf.py` from this lab — it becomes the config loader you reuse across `perseverance-python-buildout`, `aggregate-duct-tape`, and any new project. Cross-platform-aware: pure Python, no platform-specific paths.
- **Watch out for →** the comfortable middle. "It's just an internal API, we control the input" is the sentence that ships every CVE in this stage. Every input is external eventually.
- **Post-mortem →** for every Stage 1 bug you find in your own past code, write a one-line entry to your personal CVE corpus (introduced in Stage 9): which sub-file would have caught it, and which static-analysis rule should have flagged it?

---

**Docs →** Store this hub at `docs/learning/security/02-stage1-defensive-python.md`. Sub-files at `docs/learning/security/02a-…` through `02h-…`. Cross-link from `00-master-index.md`.

---

**Next:** [`02a-type-driven.md`](./02a-type-driven-design.md) — Type-Driven Design.
