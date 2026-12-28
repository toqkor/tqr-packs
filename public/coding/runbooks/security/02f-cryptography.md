---
type: Runbook
title: "Runbook: Cryptography & Randomness"
description: "secrets module, constant-time compare, Argon2id hashing, and AES-GCM."
tags: [coding, python, cryptography, secrets]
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

# Stage 1f — Cryptography

> **Time:** ~4 hours · **Prerequisites:** Stage 0 + Stage 1 parent + 02a–02e · **Iceberg quadrant:** AI-augmentable
> **Learning objective:** Use the right standard library or `pyca/cryptography` API for every cryptographic need; never roll your own; never use deprecated primitives.
> **Environment:** stdlib + `cryptography` + `argon2-cffi`. PyJWT for the token examples.

---

## Why this sub-file matters

Two failure modes dominate Python cryptography bugs:

1. **Rolling your own** — concatenating SHA-256 with a salt, designing a "lightweight" cipher, or implementing AES-GCM by hand. Schneier's Law applies: anyone can design a cipher they themselves cannot break. The fix is to use *exactly* the libraries that have been peer-reviewed for the use case (`pyca/cryptography`, `argon2-cffi`, `secrets`, `hmac`).
2. **Using deprecated primitives** — MD5, SHA-1, ECB-mode AES, `random.random()` for tokens, `==` for digest comparison. These primitives are historical, not safe; the cost of replacing them is small and the cost of leaving them is the next CVE.

This sub-file walks the cryptographic primitives a Python service typically needs:
- Random tokens and identifiers
- Constant-time comparison
- Password hashing
- Symmetric encryption (everyday use case)
- Asymmetric encryption and signing
- Hash functions for non-secret integrity
- TLS basics in Python clients

The rule throughout is: **use the documented, audited, library API. If it's not in `pyca/cryptography` or `argon2-cffi` or stdlib `secrets`/`hmac`, don't write it yourself.**

---

## Concept 1 — Random: `secrets`, never `random`

The stdlib `random` module is a Mersenne Twister — fast, deterministic, *not cryptographically secure*. Knowing a few outputs lets an attacker predict the rest. Never use it for tokens, IDs, salts, nonces, or anything an attacker should not be able to guess.

The right tool is `secrets` (PEP 506, Python 3.6+).

```python
# >>> stdlib only
import secrets

# Tokens
print(secrets.token_urlsafe(32))    # ~43 chars; URL-safe base64
print(secrets.token_hex(16))        # 32 hex chars
print(secrets.token_bytes(32))      # raw bytes for HMAC keys, etc.

# Choosing from a sequence (e.g., generating a recovery code)
alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # ambiguous chars removed
code = "".join(secrets.choice(alphabet) for _ in range(8))
print(code)
```

`secrets` reads from the OS CSPRNG (`/dev/urandom` on Linux/macOS, `BCryptGenRandom` on Windows). On every platform it gives unpredictable bytes; that is exactly what tokens need.

### When to use which

| Need | Function |
|---|---|
| URL-safe ID (e.g., session token, password-reset link) | `secrets.token_urlsafe(n)` |
| Hex string (e.g., shown in UI) | `secrets.token_hex(n)` |
| Raw bytes (e.g., HMAC key, AES key) | `secrets.token_bytes(n)` |
| Pick from a sequence | `secrets.choice(seq)` |
| Random integer in a range | `secrets.randbelow(n)` |
| Random for *simulation*, never security | `random.*` |

### Common bugs

```python
# Noncompliant — random for tokens (CVE-2023-23930 class)
import random, string
token = "".join(random.choices(string.ascii_letters + string.digits, k=32))
# An attacker who observes a few token-generation events can recover the
# Mersenne Twister state and predict future tokens.
```

```python
# Compliant
import secrets
token = secrets.token_urlsafe(32)
```

```python
# Noncompliant — uuid.uuid1() embeds MAC address and timestamp
import uuid
print(uuid.uuid1())     # leaks host MAC; predictable
```

```python
# Compliant — uuid4 is random; or use secrets directly
import uuid
print(uuid.uuid4())     # 122 bits of randomness from the OS CSPRNG
```

`uuid.uuid4()` is fine; `uuid.uuid1()` leaks information.

---

## Concept 2 — Constant-time comparison

When comparing a secret to a candidate (token, MAC, signature), the standard `==` operator short-circuits on the first mismatched byte. An attacker timing many requests can recover the secret one byte at a time (CWE-208 — Observable Timing Discrepancy).

```python
# Noncompliant — short-circuits; timing leaks per-byte equality
def check_token(received, expected):
    return received == expected
```

```python
# Compliant — runs in time proportional to the longer string, regardless of where mismatch is
import hmac
def check_token(received: bytes, expected: bytes) -> bool:
    return hmac.compare_digest(received, expected)
```

`hmac.compare_digest` accepts both `str` and `bytes`. Use it for every comparison of:
- API tokens
- MACs / HMACs
- Password hashes (when not using a library that does this for you)
- Activation/reset tokens
- Anything an attacker is trying to guess

```python
# >>> stdlib only
import hmac, secrets

expected = secrets.token_bytes(32)
print(hmac.compare_digest(expected, expected))         # True — identical
print(hmac.compare_digest(expected, b"\x00" * 32))     # False — different
print(hmac.compare_digest(expected, b"\x00" * 16))     # False — different lengths
```

Note: differing-length comparisons leak length, which `compare_digest` cannot prevent. Use comparisons where both sides have the same expected length (always true for fixed-size MACs).

---

## Concept 3 — Password hashing

The single most common Python cryptography mistake is **hashing passwords with general-purpose hash functions** like SHA-256.

### Why SHA-256 is wrong for passwords

General-purpose hashes are *fast by design*. A modern GPU computes billions of SHA-256 hashes per second. An attacker who steals your hash file can brute-force every password in days regardless of salt.

Password hashes need to be *deliberately slow*, with adjustable cost, and ideally memory-hard so GPUs lose their advantage. The current consensus is **Argon2id** (winner of the Password Hashing Competition, 2015); the long-standing alternative is **bcrypt**.

### Argon2id with `argon2-cffi`

```python
# >>> requires argon2-cffi; conda install argon2-cffi
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError, InvalidHash

ph = PasswordHasher()    # sensible defaults: argon2id, t=3, m=64MB, p=4

# Hashing
h = ph.hash("correct horse battery staple")
print(h)
# >>> $argon2id$v=19$m=65536,t=3,p=4$<salt>$<hash>

# Verification
try:
    ph.verify(h, "correct horse battery staple")
    print("ok")
except VerifyMismatchError:
    print("wrong password")
# >>> ok

try:
    ph.verify(h, "wrong")
except VerifyMismatchError:
    print("wrong password")
# >>> wrong password

# Re-hash if parameters drift (e.g., you raised cost)
if ph.check_needs_rehash(h):
    new_h = ph.hash(password)   # store new hash; user-visible "ok"
```

Three properties make this safe:
1. **Memory-hard** — argon2 needs many MB of memory per hash; GPUs choke.
2. **Tunable** — `t` (time), `m` (memory), `p` (parallelism) raise as hardware speeds up.
3. **Self-describing** — the encoded hash includes parameters; future verifiers know how to verify old hashes.

### bcrypt (acceptable alternative)

```python
# >>> requires bcrypt; conda install bcrypt
import bcrypt

password = b"correct horse battery staple"
salt = bcrypt.gensalt(rounds=12)               # 2**12 iterations
hashed = bcrypt.hashpw(password, salt)
print(hashed)
# >>> b'$2b$12$...'

print(bcrypt.checkpw(password, hashed))        # True
print(bcrypt.checkpw(b"wrong", hashed))        # False
```

bcrypt is older but still acceptable; default to argon2id on new code.

### Anti-patterns

```python
# Noncompliant
import hashlib
h = hashlib.sha256(password.encode()).hexdigest()       # GPU-cracked in hours
```

```python
# Noncompliant — even with salt, fast hashing is wrong
import hashlib, secrets
salt = secrets.token_hex(16)
h = hashlib.sha256((salt + password).encode()).hexdigest()
```

```python
# Noncompliant — even slow algorithms must be password-specific (PBKDF2 minimum)
# pbkdf2_hmac is acceptable but argon2id is preferred for new code.
import hashlib, secrets
salt = secrets.token_bytes(16)
h = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, iterations=600_000)
# OK; ≥600k iterations recommended by OWASP for SHA-256-based PBKDF2 in 2026
```

PBKDF2 is the fallback when you cannot install argon2 or bcrypt (e.g., constrained embedded environment). For server code, install argon2-cffi.

---

## Concept 4 — Symmetric encryption: `Fernet`

For "encrypt this small blob with one key, decrypt later," the canonical Python tool is `cryptography.fernet`. It bundles AES-128-CBC + HMAC-SHA-256 with a versioned format and rejects tampered ciphertext.

```python
# >>> requires cryptography; conda install cryptography
from cryptography.fernet import Fernet, InvalidToken

# Key generation (do this once; store securely)
key = Fernet.generate_key()
print(len(key), key[:10])
# >>> 44 b'...'

f = Fernet(key)

token = f.encrypt(b"my plaintext")
print(token[:20], "...")

plaintext = f.decrypt(token)
print(plaintext)
# >>> b'my plaintext'

# Tampered ciphertext is rejected
try:
    f.decrypt(token[:-2] + b"AA")
except InvalidToken:
    print("tampered")
# >>> tampered
```

Fernet's properties:
- **AES-128-CBC + HMAC-SHA-256** — bundled symmetric encryption + authentication.
- **Versioned format** — first byte is the version; future-proof.
- **Timestamp** — `f.decrypt(token, ttl=3600)` rejects tokens older than the TTL (useful for ephemeral signed URLs).
- **No nonce reuse risk** — Fernet generates a random IV per call.

Fernet is appropriate for: small blobs (cookies, signed URLs, in-process secrets at rest), single-tenant cases, and "I have one key and need round-trip integrity."

### When you outgrow Fernet — `cryptography.hazmat`

For high-throughput, AEAD with associated data, key rotation, or specific protocol requirements (TLS, JWE, age), descend to `cryptography.hazmat`.

```python
# >>> requires cryptography
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import os

key = AESGCM.generate_key(bit_length=256)    # 32-byte key
aesgcm = AESGCM(key)
nonce = os.urandom(12)                       # 96-bit nonce; MUST NEVER REUSE
aad = b"context-binding"                     # associated data — authenticated, not encrypted
ciphertext = aesgcm.encrypt(nonce, b"plaintext", aad)

print(aesgcm.decrypt(nonce, ciphertext, aad))
# >>> b'plaintext'
```

The fragile parts of `hazmat`:
- **Nonce reuse** — repeating a (key, nonce) pair under AES-GCM destroys confidentiality and authenticity. Generate every nonce randomly *or* use a counter that you provably never repeat.
- **Padding** — AES-CBC requires padding. Don't use AES-CBC; use AES-GCM or ChaCha20-Poly1305 (both AEAD).
- **Associated data** — bind the ciphertext to its context (e.g., user ID) so an attacker can't move it.

The name "hazmat" is the library author warning you. Use Fernet by default.

---

## Concept 5 — Asymmetric: signing and encryption

### Signing — Ed25519

> **[NSA Advisory 2026-12-02 Update]:** Migrate new asymmetric signatures to **ML-DSA** (`ML-DSA-65`/`87` via OpenSSL 3.5+) or use **ECDSA P-384 (`SECP384R1`) / RSA-3072+ PSS** as an interim stopgap. Avoid new `Ed25519`, `P-256`, or standalone `X25519` keys.

Ed25519 is the modern default for digital signatures: small keys, small signatures, fast, and free of curve-choice footguns.

```python
# >>> requires cryptography
from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.exceptions import InvalidSignature

private = ed25519.Ed25519PrivateKey.generate()
public = private.public_key()

message = b"important release: v1.2.3"
signature = private.sign(message)
print(len(signature), "byte signature")
# >>> 64 byte signature

public.verify(signature, message)               # raises InvalidSignature on bad sig

try:
    public.verify(signature, b"important release: v1.2.4")
except InvalidSignature:
    print("verification failed")
# >>> verification failed
```

Use Ed25519 for: signing releases, signing internal tokens (when not using JWT), package signing. ECDSA on P-256 is the standard fallback when Ed25519 is unsupported.

### RSA-OAEP (encryption) and RSA-PSS (signing)

When interoperating with systems that require RSA, use OAEP for encryption and PSS for signing — never PKCS#1 v1.5 padding (CWE-780, multiple CVEs over the years).

```python
# >>> requires cryptography
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes

private = rsa.generate_private_key(public_exponent=65537, key_size=3072)
public = private.public_key()

# Encrypt with OAEP
ciphertext = public.encrypt(
    b"secret",
    padding.OAEP(
        mgf=padding.MGF1(algorithm=hashes.SHA256()),
        algorithm=hashes.SHA256(),
        label=None,
    ),
)

plaintext = private.decrypt(
    ciphertext,
    padding.OAEP(
        mgf=padding.MGF1(algorithm=hashes.SHA256()),
        algorithm=hashes.SHA256(),
        label=None,
    ),
)
print(plaintext)
# >>> b'secret'
```

Key sizes: **RSA-3072 minimum** for new code (RSA-2048 is acceptable but no longer recommended for new long-lived keys per NIST SP 800-57).

### Hybrid encryption

For real-world "encrypt this large file with public-key crypto" needs, use a hybrid scheme: generate a random AES-GCM key, encrypt the file with AES-GCM, encrypt the AES key with RSA-OAEP. The protocol-level recipe is `age` (`pyrage` in Python) — and the right answer is usually to use age rather than build it.

---

## Concept 6 — Hashing for non-secret integrity

Hash functions for *integrity* (not passwords): use SHA-256 or SHA-3-256 or BLAKE2 / BLAKE3. **Never** MD5 or SHA-1 for security.

```python
# >>> stdlib only
import hashlib

# Content-addressable identifier
h = hashlib.sha256(b"contents of the file").hexdigest()
print(h)

# BLAKE2 — fast, secure, stdlib
h2 = hashlib.blake2b(b"contents", digest_size=32, key=b"namespace-key").hexdigest()
print(h2)
```

### Why MD5 and SHA-1 are out for security

- MD5 — collisions producible in seconds on commodity hardware (since 2008). Useless for signatures, integrity-against-attacker, or HMAC. CWE-327.
- SHA-1 — full collision (SHAttered, 2017). Deprecated by NIST since 2011 for new uses. Browser CAs stopped accepting SHA-1 certs in 2017.

Both are still acceptable for **non-security** integrity (e.g., a fast checksum to detect random corruption in a CI cache). Bandit B324 flags `hashlib.md5(...)`; the standard fix is `hashlib.md5(..., usedforsecurity=False)` (Python 3.9+) to mark the intent explicitly.

```python
# Acceptable — explicit non-security use
checksum = hashlib.md5(data, usedforsecurity=False).hexdigest()    # CI cache only
```

### Keyed hashing — BLAKE2 vs HMAC

For "fast keyed hash" (e.g., per-tenant cache keys that should not be guessable across tenants), BLAKE2 with `key=` is the right tool — faster than HMAC-SHA-256, same security goal.

```python
import hashlib
mac = hashlib.blake2b(b"data", key=b"namespace-secret", digest_size=32).digest()
```

For protocol-level MACs, `hmac.new(key, msg, hashlib.sha256)` remains the standard.

---

## Concept 7 — TLS in Python clients

Python's HTTP clients verify TLS certificates *by default*. The danger is when developers turn it off "for testing" and it ships.

### `requests` and `httpx`

```python
# >>> requires requests; conda install requests
import requests

# Compliant — verify=True is the default
r = requests.get("https://example.com")
```

```python
# Noncompliant — verify=False; no cert validation; MITM trivial
r = requests.get("https://example.com", verify=False)        # B501 in Bandit
```

```python
# Compliant — pin to a specific CA bundle (e.g., corporate CA)
r = requests.get("https://internal.example.com", verify="/etc/ssl/corporate-ca.pem")
```

`httpx` is the same: `verify=True` default, `verify="path"` for a custom CA bundle.

### Certificate pinning (when justified)

For high-assurance pinning, use `urllib3.util.SSLContext` with a bundled CA, or `httpx.HTTPTransport` with a custom verify path. Public-key pinning at application level is rarely worth the operational cost; CA-level pinning to your private root is the more practical pattern.

### Modern TLS settings

Python 3.13's `ssl` module rejects TLS 1.0 and 1.1 by default. If you have to interoperate with a service that requires older TLS, document the trade-off in a `# nosec` comment with rationale; do not set it as a default.

---

## Anti-pattern ↔ Safe-pattern catalog

### Pair 1 — `random` for tokens (CWE-330)

```python
# Noncompliant
import random
token = "".join(random.choices("abcdef", k=32))
```

```python
# Compliant
import secrets
token = secrets.token_urlsafe(32)
```

### Pair 2 — `==` on secret comparison (CWE-208)

```python
# Noncompliant
if token == expected: grant_access()
```

```python
# Compliant
import hmac
if hmac.compare_digest(token, expected): grant_access()
```

### Pair 3 — SHA-256 for passwords (CWE-916)

```python
# Noncompliant
import hashlib
h = hashlib.sha256(password.encode()).hexdigest()
```

```python
# Compliant
from argon2 import PasswordHasher
h = PasswordHasher().hash(password)
```

### Pair 4 — DIY symmetric encryption (CWE-327)

```python
# Noncompliant — XOR with a "key"; trivial to break
def encrypt(plaintext, key):
    return bytes(p ^ key[i % len(key)] for i, p in enumerate(plaintext))
```

```python
# Compliant
from cryptography.fernet import Fernet
f = Fernet(Fernet.generate_key())
ct = f.encrypt(plaintext)
```

### Pair 5 — `verify=False` (CWE-295)

```python
# Noncompliant
requests.get("https://internal.example.com", verify=False)
```

```python
# Compliant
requests.get("https://internal.example.com", verify="/etc/ssl/corporate-ca.pem")
```

### Pair 6 — RSA PKCS#1 v1.5 (CWE-780)

```python
# Noncompliant
public.encrypt(b"secret", padding.PKCS1v15())
```

```python
# Compliant
public.encrypt(b"secret", padding.OAEP(mgf=padding.MGF1(hashes.SHA256()),
                                        algorithm=hashes.SHA256(), label=None))
```

### Pair 7 — `uuid.uuid1` for tokens (CWE-330)

```python
# Noncompliant
import uuid
session_id = str(uuid.uuid1())     # leaks MAC + timestamp; predictable
```

```python
# Compliant
import secrets
session_id = secrets.token_urlsafe(32)
```

### Pair 8 — MD5 / SHA-1 for security (CWE-327)

```python
# Noncompliant
sig = hashlib.md5(payload).hexdigest()
```

```python
# Compliant
sig = hashlib.sha256(payload).hexdigest()
# OR for non-security use, mark intent:
checksum = hashlib.md5(payload, usedforsecurity=False).hexdigest()
```

---

## Try-it-yourself prompts

```python
# 1. Predict the difference in output character set.
import secrets
print(secrets.token_hex(8))         # 16 hex chars
print(secrets.token_urlsafe(8))     # base64-url, ~11 chars
print(secrets.token_bytes(8))       # raw bytes
```

```python
# 2. Predict whether compare_digest accepts mixed types.
import hmac
print(hmac.compare_digest(b"abc", b"abc"))
print(hmac.compare_digest("abc", "abc"))
# print(hmac.compare_digest("abc", b"abc"))   # what happens? Predict.
```

```python
# 3. Predict argon2 verify behavior on a corrupted hash.
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, InvalidHash
ph = PasswordHasher()
h = ph.hash("hunter2")
print(ph.verify(h, "hunter2"))                # what does verify return on success?
try:
    ph.verify(h[:-1], "hunter2")              # corrupted hash
except (InvalidHash, VerifyMismatchError) as e:
    print("rejected:", type(e).__name__)
```

```python
# 4. Predict whether Fernet detects tampering after one byte flipped.
from cryptography.fernet import Fernet, InvalidToken
f = Fernet(Fernet.generate_key())
ct = f.encrypt(b"hello")
tampered = ct[:-1] + bytes([ct[-1] ^ 1])
try:
    f.decrypt(tampered)
except InvalidToken:
    print("rejected")
```

(Answers: 1 — three representations, all 8 bytes of entropy. 2 — `compare_digest` raises `TypeError` on mixed `str`/`bytes`. 3 — `verify` returns `True` on success, raises on failure; corrupted hash raises `InvalidHash`. 4 — `InvalidToken` raised; Fernet's HMAC catches the flip.)

---

## Hands-on lab — `passwords.py` module

**Goal.** A minimal password module that encapsulates argon2-cffi behind a typed API:

1. `hash_password(password: str) -> str` — returns an encoded hash.
2. `verify_password(stored_hash: str, password: str) -> bool` — constant-time, returns `True`/`False`, never raises on a wrong password.
3. `needs_rehash(stored_hash: str) -> bool` — exposes argon2's parameter-drift check.
4. Refuses passwords < 12 characters at hash time (Stage 1a + 1b discipline: parse-don't-validate).
5. Hides the hash in `__repr__` so it doesn't leak in logs (preview of 02g).

**Time:** ~45 minutes.

### Starter code

```python
# passwords.py
from __future__ import annotations
from dataclasses import dataclass, field
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, InvalidHash, VerificationError

_PH = PasswordHasher()    # tweak parameters here if needed; document any deviation

class WeakPasswordError(ValueError): ...

@dataclass(frozen=True, slots=True)
class HashedPassword:
    encoded: str = field(repr=False)            # never appears in repr
    def __str__(self) -> str: return "***"      # never appears in str either

def hash_password(password: str) -> HashedPassword:
    if len(password) < 12:
        raise WeakPasswordError("password must be ≥ 12 characters")
    return HashedPassword(encoded=_PH.hash(password))

def verify_password(stored: HashedPassword, candidate: str) -> bool:
    try:
        _PH.verify(stored.encoded, candidate)
    except (VerifyMismatchError, VerificationError, InvalidHash):
        return False
    return True

def needs_rehash(stored: HashedPassword) -> bool:
    return _PH.check_needs_rehash(stored.encoded)
```

### Tests

```python
# tests/test_passwords.py
import pytest
from passwords import hash_password, verify_password, needs_rehash, HashedPassword, WeakPasswordError

def test_roundtrip():
    h = hash_password("correct horse battery staple")
    assert verify_password(h, "correct horse battery staple") is True

def test_wrong_password_returns_false():
    h = hash_password("correct horse battery staple")
    assert verify_password(h, "wrong-password") is False

def test_short_password_rejected():
    with pytest.raises(WeakPasswordError):
        hash_password("short")

def test_repr_does_not_leak_hash():
    h = hash_password("correct horse battery staple")
    assert "$argon2" not in repr(h)
    assert str(h) == "***"
```

### Verification

```bash
$ pytest -q tests/test_passwords.py
# >>> ....                                            [100%]

$ ruff check --select S passwords.py
# >>> All checks passed!

$ bandit passwords.py
# >>> No issues identified.
```

The artifact: drop into `conda-helpers/security/passwords.py`.

---

## Tools used in this sub-file

| Tool | Purpose | Install | Catches | Misses | Docs |
|---|---|---|---|---|---|
| `secrets` (stdlib) | CSPRNG; tokens, choice, randbelow | included | predictable RNG | nothing structural | docs.python.org/3/library/secrets.html |
| `hmac` (stdlib) | HMAC + constant-time compare | included | timing attacks; tampering | algorithm choice (SHA-256+) | docs.python.org/3/library/hmac.html |
| `hashlib` (stdlib) | SHA-2/3, BLAKE2; `usedforsecurity=False` for non-security | included | nothing automatically | flags via Bandit B324/B303 | docs.python.org/3/library/hashlib.html |
| `argon2-cffi` | Argon2id password hashing | `conda install argon2-cffi` | password cracking | hash-parameter drift (use `check_needs_rehash`) | argon2-cffi.readthedocs.io |
| `bcrypt` | Bcrypt password hashing | `conda install bcrypt` | password cracking | parameter drift | github.com/pyca/bcrypt |
| `cryptography` (pyca) | All other crypto: Fernet, AES-GCM, RSA, Ed25519 | `conda install cryptography` | DIY-crypto bugs | misuse (nonce reuse, etc.) | cryptography.io |
| Bandit B105/B106/B107/B324/B501/B505 | Hardcoded keys, weak hashes, `verify=False` | `conda install bandit` | static patterns | runtime values | bandit.readthedocs.io |
| Ruff `--select S` | Lint-speed equivalents | `conda install ruff` | static patterns | runtime values | docs.astral.sh/ruff |

---

## References

- PEP 506 — `secrets` module: `peps.python.org/pep-0506/`
- Python `secrets` docs: `docs.python.org/3/library/secrets.html`
- Python `hmac` docs: `docs.python.org/3/library/hmac.html`
- Python `hashlib` docs: `docs.python.org/3/library/hashlib.html`
- pyca/cryptography: `cryptography.io`
- argon2-cffi: `argon2-cffi.readthedocs.io`
- OWASP Cheat Sheet — Password Storage: `cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html`
- OWASP Cheat Sheet — Cryptographic Storage: `cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html`
- OWASP Cheat Sheet — Transport Layer Security: `cheatsheetseries.owasp.org/cheatsheets/Transport_Layer_Security_Cheat_Sheet.html`
- NIST SP 800-57 (Key Management): `csrc.nist.gov/pubs/sp/800/57/pt1/r5/final`
- NIST SP 800-132 (PBKDF2): `csrc.nist.gov/pubs/sp/800/132/final`
- IETF RFC 9106 — Argon2: `datatracker.ietf.org/doc/rfc9106/`
- IETF RFC 8032 — Ed25519/Ed448: `datatracker.ietf.org/doc/html/rfc8032`
- CWE-327 Use of Broken/Risky Crypto: `cwe.mitre.org/data/definitions/327.html`
- CWE-330 Use of Insufficiently Random Values: `cwe.mitre.org/data/definitions/330.html`
- CWE-295 Improper Certificate Validation: `cwe.mitre.org/data/definitions/295.html`
- CWE-916 Use of Password Hash With Insufficient Computational Effort: `cwe.mitre.org/data/definitions/916.html`
- CWE-208 Observable Timing Discrepancy: `cwe.mitre.org/data/definitions/208.html`
- Real Python — *Generating Random Data in Python*: `realpython.com/python-random/`
- *age* file encryption: `age-encryption.org` (and pyrage for Python)

---

## Connections

- **Back to Stage 0** — *Open design* (Saltzer 4): library APIs are public and audited; secrecy lives in the keys. Never roll your own.
- **Back to 02d** — `hmac.compare_digest` was first introduced for verifying signatures on serialized payloads.
- **Forward to 02g** — secrets generated here must never appear in logs, exception messages, or `__repr__`.
- **Forward to Stage 4** — PyJWT with explicit `algorithms=["RS256"]` and `verify_signature=True`; CVE-2022-29217 algorithm confusion lives at this junction.
- **Forward to Stage 6** — sigstore / cosign / gitsign apply Ed25519 signing to releases.
- **Forward to Stage 8** — model artifact signing (verify before load) uses the same Ed25519/cosign pattern.

---

## Self-check

1. Why is `random.choices(..., k=32)` unsafe for tokens?
2. What does `hmac.compare_digest` do that `==` does not?
3. Why is SHA-256 wrong for password storage?
4. Name three differences between Argon2id and PBKDF2-SHA256.
5. What does Fernet bundle, and what does it not handle?
6. Why is RSA-OAEP preferred over RSA-PKCS#1 v1.5?
7. When is MD5 still acceptable, and how do you mark the intent?
8. What is the right minimum RSA key size for new code?

<details>
<summary>Answers</summary>

1. `random.choices` uses Mersenne Twister, which is deterministic given the state. An attacker who observes a few outputs can recover state and predict future outputs. CSPRNG (`secrets`) is required for unpredictability.
2. Constant-time comparison: runs in time proportional to the length of the longer input regardless of where any mismatch occurs, defeating per-byte timing inference. CWE-208.
3. SHA-256 is fast by design (billions of hashes per second on a GPU). Password hashes need to be deliberately slow and memory-hard so brute force is uneconomical. CWE-916.
4. (a) Argon2id is memory-hard; PBKDF2 is not (GPU-friendly). (b) Argon2id has `t`, `m`, `p` parameters; PBKDF2 has only iterations. (c) Argon2id is the PHC winner (2015); PBKDF2 is older and acceptable mainly when Argon2 is unavailable.
5. Fernet bundles AES-128-CBC + HMAC-SHA-256 + a versioned format + timestamp + random IV per call. It does not handle: large data efficiently (use streaming AEAD via `hazmat`), key rotation across multiple keys (use `MultiFernet`), or arbitrary AEAD with associated data (use AES-GCM in `hazmat`).
6. PKCS#1 v1.5 padding has been the source of multiple oracle attacks (Bleichenbacher, ROBOT). OAEP is provably IND-CCA2 secure under standard assumptions and is the modern default.
7. MD5 is acceptable for **non-security** integrity checks (e.g., quick CI cache key, content addressing where attacker manipulation is not in the threat model). Mark intent with `hashlib.md5(data, usedforsecurity=False)` (Python 3.9+) so Bandit / Ruff understand and don't flag it.
8. RSA-3072 minimum for new long-lived keys per NIST SP 800-57; RSA-2048 still acceptable for short-lived (≤2030) but moving toward deprecation.

</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** crypto is a library-selection problem, not a coding problem. Pick the audited API, use it as documented, and let `pyca/cryptography` and `argon2-cffi` handle what you cannot.
- **For future →** every project's `passwords.py` and `tokens.py` are the same three or four functions. Once they exist as `conda-helpers/security/passwords.py` and `…/tokens.py`, every later project imports them.
- **Automate it →** Bandit (B105/B106/B107/B324/B501/B505), Ruff `--select S`, and a CI `grep -rE "hashlib\.(md5|sha1)\(" --include="*.py"` outside `usedforsecurity=False` contexts catch most regressions. Also: pre-commit refuses any `verify=False` on `requests` / `httpx` calls.
- **Utility improvement →** `conda-helpers/security/passwords.py` (this lab), `conda-helpers/security/tokens.py` (a tiny wrapper around `secrets.token_urlsafe` with a typed `Token` `dataclass(frozen=True)` that hides itself in repr), and `conda-helpers/security/symmetric.py` (Fernet wrapper with key-loading from a secret manager). Three small, durable artifacts.
- **Watch out for →** "I just need a quick hash for this token" — that's how MD5 ends up in production. Use SHA-256 by default; mark non-security use explicitly.
- **Post-mortem →** for every cryptography CVE you read, name (a) the primitive that was wrong, (b) the audited library API that should have been used, (c) the lint rule that should have caught it. Pattern: 90% of the time the audited API existed and the developer didn't use it.

---

**Docs →** Store this sub-file at `docs/learning/security/02f-cryptography.md`. Cross-link from `02-stage1-defensive-python.md`.

---

**Next:** [`02g-secrets-hygiene.md`](./02g-secrets-hygiene.md) — Secrets Hygiene.
