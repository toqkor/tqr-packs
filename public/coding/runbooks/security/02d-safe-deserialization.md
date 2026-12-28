---
type: Runbook
title: "Runbook: Safe Deserialization & Anti-Pickle"
description: "Pickle RCE mitigation, safe JSON/msgpack/YAML parsing, and defusedxml."
tags: [coding, python, deserialization, cwe-502]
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

# Stage 1d — Safe Deserialization

> **Time:** ~4 hours · **Prerequisites:** Stage 0 + Stage 1 parent + 02a–02c · **Iceberg quadrant:** AI-augmentable
> **Learning objective:** Recognize that *deserialization is the #1 RCE vector in Python*. Replace pickle with format-appropriate, code-free serializers everywhere untrusted bytes reach your process. Use HMAC for trusted round-trips when you must.
> **Environment:** stdlib + `cryptography` (HMAC examples) + `safetensors` (ML examples). PyYAML for the YAML demonstration.

---

## Why this sub-file matters

The single most catastrophic Python security pattern is `pickle.loads(untrusted_bytes)`. It is *equivalent* to `eval(untrusted_string)`. The pickle format includes opcodes that call arbitrary Python callables — including `os.system`, `subprocess.Popen`, and any other function the attacker can name. There is no "safe pickle"; there are no validators, sandboxes, or whitelists that reliably stop a determined attacker.

Recent (2025) examples demonstrate that the problem is not retiring:

- **CVE-2025-1716** (and three siblings) — bypasses of *picklescan*, the most popular pickle-scanner. The lesson: scanners cannot reliably detect malicious pickles; the only safe answer is "do not unpickle untrusted data." (Sonatype, *Exposing 4 Critical Vulnerabilities in Python Picklescan*, 2025.)
- **CVE-2025-69872** — `python-diskcache` deserializes pickled values from a SQLite-backed cache; an attacker who can write to the cache file achieves RCE on next read.
- **The PyTorch `.pt`/`.bin` problem** — `torch.load(path)` is `pickle.load` underneath. Every "model from the internet" is a code-execution risk; this is why Hugging Face introduced **safetensors** as a by-construction RCE-safe alternative.

The fix is *structural*: replace pickle with formats that cannot represent code. The rest of this sub-file walks the format choices and shows what to do when serialization is genuinely unavoidable.

---

## Concept 1 — Why pickle is RCE

Pickle is a stack-based virtual machine. The unpickle process executes opcodes that include `REDUCE`, which calls a callable with arguments. Any object that defines `__reduce__` controls the unpickling.

### Demonstration (run only in a throwaway VM or container)

```python
# >>> stdlib only — proof-of-concept, runs an OS command on unpickle
import pickle, os, tempfile, pathlib

class RCE:
    def __reduce__(self):
        # __reduce__ returns (callable, args). On unpickle, callable(*args) is invoked.
        return (os.system, (f"echo PWNED > {tempfile.gettempdir()}/proof.txt",))

payload = pickle.dumps(RCE())
print(f"payload size: {len(payload)} bytes")

# Now imagine `payload` arrived from network, file, queue, or DB:
pickle.loads(payload)

# Verify:
print(pathlib.Path(tempfile.gettempdir(), "proof.txt").read_text())
# >>> PWNED
```

The unpickle ran `os.system("echo PWNED > /tmp/proof.txt")`. If `os.system` were `subprocess.Popen("malicious-binary", ...)` or a more elaborate payload, the consequences scale arbitrarily.

### Why "validators" don't work

Several libraries claim to "scan" pickles for safety:
- `picklescan` (the most popular) was bypassed multiple times in 2025 (CVE-2025-1716, sibling CVEs).
- Hugging Face's previous scanner produced false negatives against polyglots and packed payloads.

Pickle's opcode set is too rich to validate by signature. Even if you could enumerate every "safe" opcode, an attacker needs only one path the scanner missed. **The only safe pickle is no pickle on untrusted data.**

---

## Concept 2 — The unsafe-on-untrusted family

Treat **all** of these as RCE-class on untrusted input:

| Module / function                                  | Why it's unsafe                                                   | Stdlib?          |
| -------------------------------------------------- | ----------------------------------------------------------------- | ---------------- |
| `pickle.load` / `pickle.loads`                     | Executes `__reduce__`-defined callables                           | yes              |
| `pickle.Unpickler` (without `find_class` override) | Same as above                                                     | yes              |
| `marshal.load` / `marshal.loads`                   | Designed for trusted CPython internal use; no security guarantees | yes              |
| `shelve.open` (default)                            | Uses pickle internally                                            | yes              |
| `dill.load` / `dill.loads`                         | Pickle superset; serializes more types, equally unsafe            | no (third-party) |
| `jsonpickle.decode`                                | Reconstructs arbitrary Python objects via class import            | no               |
| `yaml.load` / `yaml.full_load`                     | Constructs Python objects via `!!python/object` tags              | no (PyYAML)      |
| `torch.load` (default `weights_only=False`)        | Pickle underneath                                                 | no               |

### A reminder for `yaml.load`

```python
# Noncompliant — yaml.load on untrusted YAML
import yaml
yaml.load(b"!!python/object/apply:os.system [echo PWNED]")
```

The fix is the same in spirit: use the safe loader.

```python
# Compliant
import yaml
yaml.safe_load(b"!!python/object/apply:os.system [echo PWNED]")
# >>> Traceback ... yaml.constructor.ConstructorError: could not determine a constructor for the tag '!!python/object/apply:os.system'
```

PyYAML's `safe_load` parses only YAML's safe subset and refuses Python-object tags.

### Why `marshal` is on the list

`marshal` is for CPython internal use (`.pyc` files). Its docs explicitly say: *"This is not a general 'persistence' module. ... The marshal module is not intended to be secure against erroneous or maliciously constructed data."* If you find `marshal.loads` in a PR, treat it as a security finding and ask the author what problem they are solving.

---

## Concept 3 — Format-appropriate safe alternatives

For every "I need to persist X" problem, there is a code-free format. Match the format to the use case.

### Use case → format → reason

| Use case | Right format | Reason |
|---|---|---|
| Config files | `tomllib` (stdlib) or `yaml.safe_load` | No executable surface; human-editable |
| Service-to-service messages (you control both sides, latency matters) | JSON (stdlib) or MessagePack / CBOR | Code-free; well-supported; schema-validated |
| Public APIs | JSON | Universal; everyone validates |
| ML model weights | `safetensors` | By construction tensor-only; no `__reduce__` analog |
| Tabular data | Parquet / Arrow / CSV | Code-free; self-describing schema in Parquet |
| Trusted in-process cache | JSON + HMAC signature | Adds integrity check; still no code path |
| Untrusted in-process cache | Don't deserialize untrusted | The cache is not trusted if the disk isn't |

### JSON for everyday persistence

```python
# >>> stdlib only
import json

data = {"name": "alice", "items": [1, 2, 3], "active": True}
b = json.dumps(data).encode("utf-8")
print(b)
# >>> b'{"name": "alice", "items": [1, 2, 3], "active": true}'

# Roundtrip
back = json.loads(b)
print(back == data)
# >>> True
```

JSON's type system is small (string, number, bool, null, list, object). It cannot represent a callable. That is the security feature.

### CBOR / MessagePack — when JSON is too slow or too verbose

Both are binary formats with the same code-free guarantee as JSON. CBOR is RFC-standardized; MessagePack is ubiquitous in microservices.

```python
# >>> requires cbor2; conda install cbor2  (similar API for msgpack)
import cbor2
b = cbor2.dumps({"name": "alice", "n": 42})
print(len(b), "bytes")
back = cbor2.loads(b)
print(back)
# >>> 21 bytes
# >>> {'name': 'alice', 'n': 42}
```

Both are safe by construction; the same boundary discipline applies (parse with `Pydantic.model_validate(back)` afterward).

---

## Concept 4 — `safetensors` for ML model weights

The ML community converged on `safetensors` (developed by Hugging Face) as the by-construction RCE-safe alternative to PyTorch's pickle-based `.pt`/`.bin`.

### What it does

- Stores tensors only — no Python objects, no callables.
- Header is a fixed-format JSON document describing tensor shapes, dtypes, and byte offsets.
- Body is raw tensor bytes.
- No `__reduce__`, no opcodes, no code execution path.

### How to use it (PyTorch)

```python
# >>> requires safetensors and torch; conda install safetensors pytorch
import torch
from safetensors.torch import save_file, load_file

# Save
weights = {"linear.weight": torch.randn(512, 256), "linear.bias": torch.zeros(512)}
save_file(weights, "model.safetensors")

# Load
loaded = load_file("model.safetensors")
print(list(loaded.keys()))
# >>> ['linear.weight', 'linear.bias']
```

### How to use it without PyTorch (raw)

```python
# >>> requires safetensors; conda install safetensors
import numpy as np
from safetensors.numpy import save_file, load_file

arrays = {"a": np.zeros((8, 8), dtype=np.float32), "b": np.eye(4, dtype=np.float32)}
save_file(arrays, "arrays.safetensors")

back = load_file("arrays.safetensors")
print({k: v.shape for k, v in back.items()})
# >>> {'a': (8, 8), 'b': (4, 4)}
```

### Migration from `.pt` to `.safetensors`

```python
# Migrate a single PyTorch checkpoint
import torch
from safetensors.torch import save_file

ckpt = torch.load("old_model.pt", map_location="cpu", weights_only=True)
# weights_only=True (PyTorch 2.x default in newer versions) restricts unpickling — use it!
# Even so, the migration target is safetensors:
save_file(ckpt, "model.safetensors")
```

PyTorch 2.6+ defaults `weights_only=True` for `torch.load`, restricting the pickle to a small set of safe types. This is a meaningful improvement, but **safetensors remains the only format with a *structural* guarantee**: there is no code path. Use it for any model you redistribute.

**Connection to Stage 8.** The ML-supply-chain attack surface (poisoned model on Hugging Face, malicious LoRA adapter, compromised checkpoint) is mostly a deserialization problem. Safetensors plus signature verification is the structural defense.

---

## Concept 5 — HMAC-signed JSON for trusted round-trips

Sometimes you control both the writer and the reader, and the data must round-trip through an untrusted medium (browser cookie, signed URL, distributed cache). The right tool is **JSON + HMAC signature**, not pickle.

### The pattern

```python
# >>> stdlib only — HMAC-signed JSON token
import json, hmac, hashlib, secrets, base64

SECRET = secrets.token_bytes(32)   # in production: load from secret manager

def sign(payload: dict) -> str:
    body = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    sig = hmac.new(SECRET, body, hashlib.sha256).digest()
    return f"{base64.urlsafe_b64encode(body).decode()}.{base64.urlsafe_b64encode(sig).decode()}"

def verify(token: str) -> dict:
    body_b64, sig_b64 = token.rsplit(".", 1)
    body = base64.urlsafe_b64decode(body_b64)
    sig = base64.urlsafe_b64decode(sig_b64)
    expected = hmac.new(SECRET, body, hashlib.sha256).digest()
    if not hmac.compare_digest(sig, expected):           # constant-time compare!
        raise ValueError("bad signature")
    return json.loads(body)

# Round-trip
token = sign({"user_id": 42, "role": "member", "exp": 1735689600})
print("token len:", len(token))

claims = verify(token)
print(claims)
# >>> {'exp': 1735689600, 'role': 'member', 'user_id': 42}

# Tampered token
tampered = token[:-4] + "AAAA"
try:
    verify(tampered)
except ValueError as e:
    print("rejected:", e)
# >>> rejected: bad signature
```

Three security points:
1. **`hmac.compare_digest`** — constant-time comparison, defeats timing-attack inference of the signature.
2. **Sorted keys + canonical separators** — same dict serializes identically across platforms; signatures are reproducible.
3. **JSON, not pickle** — the body cannot trigger code execution even if the signature were wrong.

### When to use vs JWT

This is essentially a poor-cousin JWT. For real systems, use **PyJWT** (Stage 1f and Stage 4) — same idea, with standard claim names (`exp`, `iat`, `aud`, `iss`), proper algorithm negotiation, and library-tested code.

The HMAC-JSON pattern above is appropriate for:
- In-process / single-tenant signed-URL tokens.
- Internal service-to-service tokens where you control the format.
- Tests, mocks, and pedagogy (this section).

For everything else, use PyJWT with `algorithms=["RS256"]` explicit.

---

## Concept 6 — When you must deserialize Python objects

If the requirement is *truly* "round-trip arbitrary Python objects in a single trust domain" (e.g., `multiprocessing` worker IPC, where both ends are your own code), the safe approach has three parts:

1. **Constrain the type** — use Pydantic models, not arbitrary classes. `model_dump_json()` produces JSON; `Model.model_validate_json()` re-parses. No pickle in sight.
2. **Sign or authenticate the channel** — Unix-domain sockets owned by your user; named pipes with `0o600` permissions; an HMAC over the wire if the channel is shared.
3. **Refuse to broaden** — if a caller asks "but what about numpy arrays?", route them through `safetensors` or Arrow rather than relax to pickle.

The rare legitimate use of pickle is `multiprocessing` itself — and even there the trust boundary is the OS-level credential check on the socket, not pickle's safety. If your code is reading a pickle from disk that "any user could have written," you have a vulnerability regardless of who you trust.

### `pickle.Unpickler.find_class` is not a defense

`pickle.Unpickler` lets you override `find_class(module, name)` to whitelist allowed classes. This *reduces* but does not *eliminate* the attack surface. `find_class` runs *after* the opcodes that called arbitrary built-ins; an attacker who can chain pickle opcodes can often bypass the whitelist. Treat `find_class` as defense in depth on a trusted channel, never as a "safe pickle."

---

## Anti-pattern ↔ Safe-pattern catalog

### Pair 1 — `pickle.loads` on untrusted bytes (CWE-502)

```python
# Noncompliant
import pickle
state = pickle.loads(request.body)
```

```python
# Compliant
import json
state = SafeModel.model_validate_json(request.body)
```

### Pair 2 — `yaml.load` (CWE-502)

```python
# Noncompliant
import yaml
cfg = yaml.load(open("user-uploaded.yaml"))
```

```python
# Compliant
import yaml
cfg = yaml.safe_load(open("user-uploaded.yaml", "rb"))
```

### Pair 3 — `torch.load(...)` on a downloaded checkpoint (CWE-502)

```python
# Noncompliant
import torch
weights = torch.load("/tmp/downloaded.pt")          # pickle underneath
```

```python
# Compliant
from safetensors.torch import load_file
weights = load_file("/tmp/downloaded.safetensors")  # by-construction safe
```

### Pair 4 — Pickle in disk cache (CWE-502)

```python
# Noncompliant
import pickle
def cached(key):
    p = f"/var/cache/{key}.pkl"
    if exists(p):
        return pickle.loads(open(p, "rb").read())   # any local attacker → RCE
```

```python
# Compliant
import json, hmac, hashlib
def cached(key):
    p = f"/var/cache/{key}.json"
    body, sig = open(p, "rb").read().split(b".", 1)
    expected = hmac.new(SECRET, body, hashlib.sha256).digest()
    if not hmac.compare_digest(sig, expected):
        raise CacheTamperingError
    return json.loads(body)
```

### Pair 5 — `jsonpickle.decode` on third-party JSON (CWE-502)

```python
# Noncompliant
import jsonpickle
state = jsonpickle.decode(api_response)             # reconstructs arbitrary Python objects
```

```python
# Compliant
state = StateModel.model_validate_json(api_response)
```

### Pair 6 — `shelve` for cross-trust persistence (CWE-502)

```python
# Noncompliant
import shelve
with shelve.open("state.db") as s:
    user_obj = s["alice"]                           # pickle underneath
```

```python
# Compliant — use a real DB or JSONL with explicit schema
import sqlite3, json
with sqlite3.connect("state.db") as c:
    row = c.execute("SELECT data FROM users WHERE name=?", ("alice",)).fetchone()
    user = UserModel.model_validate_json(row[0])
```

### Pair 7 — Naive comparison of MAC (CWE-208)

```python
# Noncompliant
if sig == expected_sig:                              # leaks via timing
    accept()
```

```python
# Compliant
import hmac
if hmac.compare_digest(sig, expected_sig):
    accept()
```

### Pair 8 — Pickling for IPC across users (CWE-502)

```python
# Noncompliant — using pickle on a shared-tenant queue
import pickle
queue.publish(pickle.dumps(task))
```

```python
# Compliant — typed JSON over the queue
queue.publish(TaskModel.model_validate(task).model_dump_json().encode())
```

---

## Try-it-yourself prompts

```python
# 1. Predict what unpickling does. Run only in a throwaway shell.
import pickle, os
class Boom:
    def __reduce__(self):
        return (os.system, ("echo dangerous-but-harmless-test",))
b = pickle.dumps(Boom())
print("payload bytes:", len(b))
# pickle.loads(b)   # uncomment in a throwaway VM only — predict what runs first
```

```python
# 2. Predict whether yaml.safe_load accepts a Python-object tag.
import yaml
try:
    yaml.safe_load("!!python/object/apply:os.system ['true']")
except yaml.constructor.ConstructorError as e:
    print("blocked:", str(e)[:60])
```

```python
# 3. Predict the result of a tampered HMAC.
import hmac, hashlib
SECRET = b"k"
ok = hmac.new(SECRET, b"hello", hashlib.sha256).digest()
print("compare ok:", hmac.compare_digest(ok, ok))
print("compare bad:", hmac.compare_digest(ok, b"\x00" * 32))
```

```python
# 4. Predict json.loads behavior on bytes vs str.
import json
print(json.loads(b'{"x": 1}'))      # bytes accepted? (UTF-8/16/32 auto)
print(json.loads('{"x": 1}'))       # str accepted
# Both work. JSON spec requires UTF-8 for bytes.
```

(Answers: 1 → `os.system("echo dangerous-but-harmless-test")` runs *before* `loads` returns. 2 → `safe_load` raises `ConstructorError` on `!!python/object/apply`. 3 → `True`, `False`. 4 → both work; JSON expects UTF-8 by default for bytes.)

---

## Hands-on lab — replace a pickle cache with HMAC-signed JSON

**Goal.** Take a small "memo" function that uses pickle for disk caching and rewrite it to use HMAC-signed JSON. Verify that:
1. A tampered cache file is rejected with a typed `CacheTamperingError`.
2. Cache misses fall through to the underlying function and re-write the cache.
3. The cache directory is `0o700` and individual files are `0o600` (Unix).
4. Bandit no longer flags B301 (pickle).
5. The new code passes Hypothesis property tests for "any input round-trips through cache."

**Time:** ~60 minutes.

### Starter code (replace the pickle internals)

```python
# memo/cache.py
from __future__ import annotations
import json, hmac, hashlib, os, pathlib, secrets
from typing import Callable, Any

class CacheError(Exception): ...
class CacheTamperingError(CacheError): ...
class CacheMissError(CacheError): ...

class SignedJsonCache:
    def __init__(self, dir: str | pathlib.Path, secret: bytes):
        if len(secret) < 32:
            raise ValueError("secret must be ≥ 32 bytes")
        self.dir = pathlib.Path(dir)
        self.dir.mkdir(mode=0o700, parents=True, exist_ok=True)
        self._secret = secret

    def _path(self, key: str) -> pathlib.Path:
        # Hash the key to avoid path traversal even if a caller sends `../../etc/passwd`
        h = hashlib.blake2b(key.encode("utf-8"), digest_size=32).hexdigest()
        return self.dir / f"{h}.json.sig"

    def get(self, key: str) -> Any:
        p = self._path(key)
        if not p.exists():
            raise CacheMissError(key)
        raw = p.read_bytes()
        try:
            body, sig_b64 = raw.rsplit(b".", 1)
            sig = bytes.fromhex(sig_b64.decode())
        except (ValueError, UnicodeDecodeError) as e:
            raise CacheTamperingError("malformed entry") from e
        expected = hmac.new(self._secret, body, hashlib.sha256).digest()
        if not hmac.compare_digest(sig, expected):
            raise CacheTamperingError(f"bad signature for {key!r}")
        return json.loads(body)

    def set(self, key: str, value: Any) -> None:
        p = self._path(key)
        body = json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")
        sig = hmac.new(self._secret, body, hashlib.sha256).digest()
        p.write_bytes(body + b"." + sig.hex().encode())
        os.chmod(p, 0o600)
```

### Tests to add

```python
# tests/test_cache.py
import json, secrets, pathlib, pytest
from memo.cache import SignedJsonCache, CacheTamperingError

def test_roundtrip(tmp_path):
    c = SignedJsonCache(tmp_path, secret=secrets.token_bytes(32))
    c.set("k", {"x": [1, 2, 3]})
    assert c.get("k") == {"x": [1, 2, 3]}

def test_tampering_detected(tmp_path):
    c = SignedJsonCache(tmp_path, secret=secrets.token_bytes(32))
    c.set("k", {"x": 1})
    p = next(tmp_path.glob("*.json.sig"))
    raw = p.read_bytes()
    p.write_bytes(raw[:-2] + b"00")        # corrupt last byte of hex sig
    with pytest.raises(CacheTamperingError):
        c.get("k")

def test_path_traversal_resistance(tmp_path):
    c = SignedJsonCache(tmp_path, secret=secrets.token_bytes(32))
    c.set("../../etc/passwd", {"safe": True})    # the hash sandboxes the filename
    files = list(tmp_path.glob("*"))
    assert len(files) == 1
    assert ".." not in files[0].name
```

### Verification

```bash
$ pytest -q tests/test_cache.py
# >>> ...                                             [100%]

$ bandit -r memo
# >>> No issues identified.

$ ruff check --select S memo
# >>> All checks passed!

$ python -c "import memo.cache as m; print('clean module:', 'pickle' not in dir(m))"
# >>> clean module: True
```

The artifact: drop `memo/cache.py` into `conda-helpers/security/signed_json_cache.py` for reuse.

---

## Tools used in this sub-file

| Tool | Purpose | Install | Catches | Misses | Docs |
|---|---|---|---|---|---|
| `json` (stdlib) | Universal safe serialization | included | type confusion via `Pydantic.model_validate` | semantics | docs.python.org/3/library/json.html |
| `tomllib` (stdlib) | Config; no executable surface | included | malformed TOML | dict-level constraints | docs.python.org/3/library/tomllib.html |
| `hmac` (stdlib) | Constant-time comparison; signed bodies | included | timing attacks; tampering | algorithm choice (use SHA-256+) | docs.python.org/3/library/hmac.html |
| `safetensors` | RCE-safe ML weights | `conda install safetensors` | pickle-class RCE in model files | content correctness | huggingface.co/docs/safetensors |
| `cbor2` / `msgpack` | Compact binary code-free serialization | `conda install cbor2 msgpack-python` | size and speed | semantics | (resp. github / msgpack.org) |
| Bandit B301/B302/B403 | Static check for `pickle.loads`, `yaml.load`, `marshal.loads` | `conda install bandit` | most direct usages | aliased imports | bandit.readthedocs.io |
| Ruff `--select S` (S301, S506, etc.) | Same as Bandit at lint speed | `conda install ruff` | as above | aliased imports | docs.astral.sh/ruff |

---

## References

- Python `pickle` module security warning: `docs.python.org/3/library/pickle.html`
- Python `marshal` security note: `docs.python.org/3/library/marshal.html`
- CWE-502 — Deserialization of Untrusted Data: `cwe.mitre.org/data/definitions/502.html`
- OWASP Cheat Sheet — Deserialization: `cheatsheetseries.owasp.org/cheatsheets/Deserialization_Cheat_Sheet.html`
- OWASP Top 10:2025 A08 Software & Data Integrity Failures: `owasp.org/Top10/2025/`
- Sonatype, *Exposing 4 Critical Vulnerabilities in Python Picklescan* (2025): `sonatype.com/blog/bypassing-picklescan-sonatype-discovers-four-vulnerabilities`
- CVE-2025-69872 — diskcache pickle RCE: `nvd.nist.gov/vuln/detail/CVE-2025-69872`
- safetensors docs: `huggingface.co/docs/safetensors`
- safetensors security audit (Trail of Bits / EleutherAI summary): `blog.eleuther.ai/safetensors-security-audit/`
- Hugging Face, *Pickle Scanning is not enough*: `huggingface.co/docs/hub/security-pickle`
- PyTorch `weights_only` migration guide: `pytorch.org/docs/stable/notes/serialization.html`
- PyYAML safe_load: `pyyaml.org/wiki/PyYAMLDocumentation`
- `hmac.compare_digest` docs: `docs.python.org/3/library/hmac.html#hmac.compare_digest`
- Real Python — *Python Pickle Module: Why Use It and What for*: `realpython.com/python-pickle-module/` (read for context; apply this sub-file's discipline on top)

---

## Connections

- **Back to Stage 0** — *Fail-safe defaults* (Saltzer 2): the safe loader is the default; the unsafe loader requires opt-in.
- **Back to 02b** — once you commit to typed boundaries, pickle has no place to live; everything round-trips through Pydantic + JSON.
- **Forward to 02f** — HMAC and constant-time compare are the entry point to the cryptography sub-file.
- **Forward to 02h** — Bandit B301/B302/B403, Ruff S301/S506 catch the patterns from this sub-file.
- **Forward to Stage 6** — supply-chain integrity (SLSA, signed releases) extends the same trust-the-signature philosophy to downloads.
- **Forward to Stage 8** — model-supply-chain attacks are mostly deserialization attacks; safetensors + signature is the structural defense.

---

## Self-check

1. What is the security difference between `pickle.loads` and `json.loads`?
2. Why are pickle scanners insufficient?
3. Name three Python modules that, when fed untrusted bytes, can execute attacker code.
4. What does `hmac.compare_digest` defend against that `==` does not?
5. Why does PyTorch's `weights_only=True` improve safety, and why is safetensors still preferable?
6. Is `find_class` override a "safe pickle"?
7. What is the right serializer for an in-process cache where you control both ends?
8. Name a recent CVE that demonstrates the diskcache-pickle problem.

<details>
<summary>Answers</summary>

1. `pickle.loads` runs `__reduce__`-defined callables; the unpickle process is a code-execution path. `json.loads` produces only JSON primitives (string, number, bool, null, list, dict); no callable can be reconstructed from JSON. JSON cannot represent code; pickle can.
2. The pickle opcode set is rich enough that scanners cannot reliably distinguish malicious from benign payloads; multiple bypasses (CVE-2025-1716 family, 2025) demonstrate this. Scanners reduce *some* attack surface; they do not eliminate it.
3. `pickle`, `marshal`, `shelve` (stdlib); plus `dill`, `jsonpickle`, `yaml.load(...)` without `Loader=SafeLoader`, `torch.load(..., weights_only=False)`, all of `numpy.load(..., allow_pickle=True)`.
4. Constant-time comparison; defeats timing-based inference of the correct value (CWE-208).
5. `weights_only=True` restricts the unpickle to a small whitelist of safe types — meaningful improvement that PyTorch 2.6+ defaults to. Safetensors goes further: there is no pickle path at all. The structural guarantee survives any future `weights_only` bypass.
6. No. `find_class` is defense-in-depth on a trusted channel; it cannot reliably stop a determined attacker chaining opcodes.
7. JSON + HMAC signature, or Pydantic models with `model_dump_json` / `model_validate_json` over the chosen transport. Pickle remains off-limits even when both ends are yours, unless the channel is OS-credential-bounded (e.g., `multiprocessing` over a Unix socket your user owns).
8. CVE-2025-69872 — `python-diskcache` deserialized pickled values from a SQLite-backed cache; an attacker who could write to the cache file achieved RCE on next read.

</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** *deserialization is the #1 RCE vector in Python.* Pick code-free formats by default; reach for code-bearing formats only when you control both ends *and* the channel is OS-credential-bounded. Even then, prefer typed JSON over pickle.
- **For future →** every new project's `requirements.txt` / `environment.yml` includes `safetensors` for any model files; every new disk cache uses HMAC-signed JSON; every new IPC defaults to typed JSON.
- **Automate it →** Bandit B301 (pickle), B302 (marshal), B403 (`yaml.load`), B505 (weak hashes) on; Ruff `--select S` on; CI grep for `pickle.loads(` in non-test code; pre-commit blocks new pickle imports.
- **Utility improvement →** add `conda-helpers/security/signed_json_cache.py` (the lab artifact) and `conda-helpers/security/safetensors_io.py` (a tiny wrapper around `safetensors.torch.load_file` that verifies a co-located `.sig` file before loading). Cross-platform-safe (pure Python).
- **Watch out for →** "we'll just whitelist the classes" — `find_class` overrides leak. "We'll add a scanner" — scanners get bypassed. The structural fix is the only durable fix.
- **Post-mortem →** for every CVE in the deserialization class you read about, ask: did the project use a code-free format, or did they try to "fix" pickle? Pattern in the answer is the lesson.

---

**Docs →** Store this sub-file at `docs/learning/security/02d-safe-deserialization.md`. Cross-link from `02-stage1-defensive-python.md`.

---

**Next:** [`02e-injection-prevention.md`](./02e-injection-prevention.md) — Injection Prevention.
