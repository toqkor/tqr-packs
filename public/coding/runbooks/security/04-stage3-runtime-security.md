---
type: Runbook
title: "Runbook: Runtime Security & Audit Hooks"
description: "PEP 578 sys.addaudithook, Seccomp sandboxing, and structured telemetry."
tags: [coding, python, runtime, pep-578, audit-hooks]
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

# Stage 3 — Runtime Security

> **Time:** ~10 hours · **Prerequisites:** Stage 1, especially 02c (error handling) and 02g (secrets hygiene) · **Iceberg quadrant:** AI-augmentable
> **Learning objective:** Make the running process *observable, bounded, and fail-closed*. Every I/O has a timeout; every privileged decision is logged; every untrusted code path is isolated.
> **Environment:** stdlib + `structlog`, `opentelemetry-sdk`, `httpx`, `tenacity`, `pybreaker`. Sandbox examples: `pyseccomp` (Linux only), containers.

---

## Why this stage matters

Code that is correct in dev becomes a CVE in prod when the production environment is hostile in ways the test environment was not — slow networks, malicious inputs, unbounded queues, exhausted file descriptors, denial-of-service traffic. Stage 1 made the *static* code defensive; Stage 3 makes the *running* process defensive.

Three concrete failure modes Stage 3 eliminates:

1. **Unbounded resource consumption.** A request handler that calls `requests.get(url)` (no timeout) blocks a worker thread forever when the upstream hangs. Multiplied across a load balancer's worker pool, this is the entire DoS attack. **CWE-400** — Uncontrolled Resource Consumption.
2. **Silent privileged actions.** A successful authorization check fires no log, so a successful but suspicious access leaves no audit trail. When the breach is discovered six months later, there's no signal to identify the compromised account. **CWE-778** — Insufficient Logging. **OWASP A09:2025 — Security Logging and Alerting Failures.**
3. **Trusting the Python interpreter as a sandbox.** A "sandboxed eval" in pure Python is not a security boundary; *no* feature of the CPython interpreter is a security boundary. Untrusted code execution requires OS-level isolation: subprocess + `setrlimit`, seccomp, containers, or VMs. **CWE-693** — Protection Mechanism Failure.

The Stage 3 disciplines are: PEP 578 audit hooks, OpenTelemetry as security telemetry, structured logging with redaction (Stage 2 covered the *what*; here we wire it to runtime), explicit timeouts and circuit breakers, bounded queues and caches, fail-closed authorization paths, and OS-level sandboxing for untrusted code.

---

## Concept 1 — PEP 578 audit hooks (`sys.addaudithook`)

PEP 578 (accepted, Python 3.8) added "audit events" — callbacks fired by CPython at security-sensitive points. Examples include `open`, `import`, `compile`, `exec`, `subprocess.Popen`, `pickle.find_class`, `urllib.Request`, `socket.connect`, `os.system`. The full list is at `docs.python.org/3/library/audit_events.html`.

A *hook* is a function called for every audit event. You install hooks at process start; they cannot be removed.

### Minimal example

```python
# >>> stdlib only
import sys

HIGH_RISK = {
    "subprocess.Popen", "os.system", "os.exec",
    "compile", "exec",
    "import",
    "pickle.find_class",
    "urllib.Request",
}

def audit(event: str, args):
    if event in HIGH_RISK:
        # Print is intentional here; in real code emit to structlog + OTel
        print(f"AUDIT {event}: {args}", file=sys.stderr)

sys.addaudithook(audit)

# Trigger an event
import subprocess
subprocess.Popen(["echo", "hello"])
# >>> AUDIT subprocess.Popen: (b'echo', ['echo', 'hello'], None, -1)
```

Run any code; CPython fires the audit events for you. The hook receives `(event_name, args_tuple)`.

### Hook installation rules

1. **Hooks added before `Py_Initialize` cannot be removed.** Practical version: install your hook at the top of your `main()` function, before any third-party code runs.
2. **Hooks see *all* events from *all* code in the process.** That's the point — even compromised code triggers the same events.
3. **Hooks must be lightweight.** They run synchronously on the audit-firing thread. Don't do I/O in the hook itself; queue events for an async worker.

### Wiring to structlog + OpenTelemetry

```python
# >>> requires structlog and opentelemetry-sdk
import sys, structlog
from opentelemetry import trace

tracer = trace.get_tracer("audit")
log = structlog.get_logger("audit")

HIGH_RISK = {
    "subprocess.Popen", "os.system", "compile", "exec",
    "pickle.find_class", "urllib.Request", "socket.connect",
}

def audit(event: str, args):
    if event in HIGH_RISK:
        log.info("audit_event", event=event, args=str(args)[:200])
        # Span + attribute is searchable in Tempo/Jaeger
        with tracer.start_as_current_span("audit.event") as sp:
            sp.set_attribute("audit.event", event)
            sp.set_attribute("audit.args_preview", str(args)[:200])

sys.addaudithook(audit)
```

Every `subprocess.Popen` now creates a log line *and* an OpenTelemetry span. Anomaly detection in your SIEM has signal to work with — a sudden spike in `subprocess.Popen` from a service that should never run subprocesses is a real alert.

### Defining your own audit events

Beyond CPython's built-in events, you can fire custom events:

```python
import sys

def grant_admin(user_id: int):
    sys.audit("myapp.admin.grant", user_id)
    # ... rest of grant logic
```

Custom events follow the convention `<package>.<subsystem>.<action>`. Hooks can match on prefix.

### Bandit catches absent audit hooks

Bandit doesn't yet flag missing audit hooks, but you can add a Semgrep rule:

```yaml
# Refuse main() that doesn't call sys.addaudithook
rules:
  - id: missing-audit-hook
    pattern: |
      def main():
        ...
    pattern-not: |
      def main():
        ...
        sys.addaudithook(...)
        ...
    message: main() should install an audit hook (Stage 3)
    languages: [python]
    severity: WARNING
```

---

## Concept 2 — OpenTelemetry as security telemetry

OpenTelemetry (OTel) gives you traces, metrics, and logs that flow into a backend (Tempo, Jaeger, DataDog, Honeycomb). Used right, every privileged decision is a span attribute that anomaly-detects itself.

### Instrumenting authorization decisions

```python
# >>> requires opentelemetry-api
from opentelemetry import trace

tracer = trace.get_tracer("authz")

def can_view(user, resource) -> bool:
    with tracer.start_as_current_span("authz.can_view") as span:
        span.set_attribute("user.id", user.id)
        span.set_attribute("resource.type", resource.kind)
        span.set_attribute("resource.id", resource.id)
        try:
            result = policy.check(user, resource)
        except Exception:
            span.set_attribute("authz.outcome", "error")
            raise
        span.set_attribute("authz.outcome", "allow" if result else "deny")
        return result
```

Now every authorization decision is a span. Filter the trace store by:
- `authz.outcome = "deny"` — every denied access. Anomaly: a user with hundreds of denials per minute is enumerating resources.
- `authz.outcome = "allow" AND user.id IN <list of compromised>` — what did the suspected-compromised account access?
- `authz.outcome = "error"` — every fail-closed event. Spike means the policy service is degraded.

### Spans on every external call

```python
# Every outbound HTTP call is a span automatically — install the instrumentation
# pip install opentelemetry-instrumentation-httpx
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
HTTPXClientInstrumentor().instrument()

# Now every httpx call creates a span with method, URL, status, duration
```

Attribute on every span: `http.url`, `http.method`, `http.status_code`, `http.target`. Filter for unusual destinations (CIDR ranges that should never appear, internal services no service should be calling).

### Don't put PII or secrets in span attributes

Spans flow to the trace backend. The redaction discipline from 02g applies:

```python
# Noncompliant
span.set_attribute("request.body", json.dumps(req.body))    # might contain secrets
```

```python
# Compliant
span.set_attribute("request.size_bytes", len(req.body))     # shape, not contents
span.set_attribute("user.id", req.user.id)                   # not username, not email
```

### Sampling

OTel samples by default — most spans get dropped to keep volume manageable. For *security* spans (audit events, authz decisions, admin actions), use **always-on sampling**:

```python
from opentelemetry.sdk.trace.sampling import ParentBased, ALWAYS_ON
sampler = ParentBased(ALWAYS_ON)
```

Performance spans can sample at 1%; security spans cannot.

---

## Concept 3 — Resource limits: every I/O is bounded

The single most over-occurring runtime bug: I/O without a timeout.

### HTTP timeouts

```python
# Noncompliant — no timeout; one slow upstream blocks the worker forever
import requests
response = requests.get(url)
```

```python
# Compliant — explicit timeouts
import requests
response = requests.get(url, timeout=(5, 10))    # (connect, read)
```

```python
# Better — httpx with named timeouts
import httpx
client = httpx.Client(timeout=httpx.Timeout(connect=2, read=5, write=5, pool=5))
response = client.get(url)
```

Every HTTP client in your codebase gets a default timeout. Audit periodically with:

```bash
$ grep -rn "requests\.\(get\|post\|put\|delete\|patch\)" --include="*.py" src/
$ grep -rn "httpx\." --include="*.py" src/
# Inspect each call; if no timeout argument and no client-default, it's a finding
```

Bandit B113 catches `requests.*` without timeout; add to your config.

### Async timeouts

```python
# >>> stdlib + asyncio
import asyncio

async def fetch_with_timeout(client, url):
    async with asyncio.timeout(5.0):     # raises TimeoutError after 5s
        return await client.get(url)
```

The `asyncio.timeout` context manager (Python 3.11+) is the modern primitive. Pre-3.11 used `asyncio.wait_for`.

### Subprocess timeouts

```python
# Noncompliant
subprocess.run(["build-tool"], check=True)
```

```python
# Compliant
subprocess.run(["build-tool"], check=True, timeout=600)  # bounded
```

If `timeout` is exceeded, `subprocess.TimeoutExpired` is raised; the child is killed. Stage 1e's `safe_run` already applied this.

### Retries with exponential backoff (`tenacity`)

```python
# >>> requires tenacity; conda install tenacity
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

class TransientError(Exception): ...

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=0.2, min=0.2, max=2.0),
    retry=retry_if_exception_type(TransientError),
    reraise=True,
)
def call_external():
    response = httpx.get("https://api.example.com/x", timeout=5)
    if response.status_code >= 500:
        raise TransientError(response.status_code)
    return response.json()
```

Three properties:
1. **Bounded attempts.** Three retries; the request fails fast rather than retrying forever.
2. **Exponential backoff.** Each retry waits longer; spreads load on the upstream.
3. **Selective retry.** Only `TransientError` retries; programming bugs and authorization errors surface immediately.

### Circuit breakers (`pybreaker`)

When an upstream is *systematically* failing, retrying with backoff is the wrong answer; you should **stop calling it** for a while. That's a circuit breaker.

```python
# >>> requires pybreaker; pip install pybreaker
import pybreaker

breaker = pybreaker.CircuitBreaker(
    fail_max=5,           # 5 failures in a row...
    reset_timeout=30,     # ... open the breaker for 30s
)

@breaker
def call_external():
    return httpx.get("https://api.example.com/x", timeout=5)

# After 5 failures: pybreaker.CircuitBreakerError is raised on every call for 30s
# After 30s: half-open — one call is allowed; success closes the breaker, failure re-opens
```

### Bounded queues, caches, retries

```python
# >>> stdlib
import asyncio

queue = asyncio.Queue(maxsize=1000)         # bounded; enqueue blocks (or fails) when full
```

```python
# >>> stdlib — bounded LRU
from functools import lru_cache

@lru_cache(maxsize=1024)        # never grows beyond 1024 entries
def expensive(x): ...
```

The general rule: every cache, queue, retry counter, connection pool gets a documented upper bound. Unbounded resources are DoS vectors.

---

## Concept 4 — Fail closed in runtime (recap from 02c)

In production, every privileged path must default to *deny* on any unexpected error. The pattern from Stage 1c gets reinforced here because the production failure modes (network partition to the policy service, OOM in the auth library, stale credentials cache) only show up at runtime.

```python
# >>> stdlib + structlog
import structlog
log = structlog.get_logger("authz")

class PolicyDown(Exception): ...

def can_view(user, resource) -> bool:
    try:
        return policy.check(user, resource)
    except PolicyDown:
        log.warning("policy_down_failing_closed", user_id=user.id, resource_id=resource.id)
        return False
    except Exception:
        log.exception("unexpected_authz_error_failing_closed", user_id=user.id)
        return False
```

The two-tier `except` is intentional: known-degradation events log at `warning`; truly unexpected errors log at `error` with full traceback. The SIEM gets clear signals for two distinct alerting paths.

### Health-check-driven fail-closed

```python
# >>> async health gate; if the policy service is down, deny new admin actions
import asyncio
last_policy_health = {"ok": True, "since": 0.0}

async def policy_healthy() -> bool:
    return last_policy_health["ok"]

async def admin_action(user, action):
    if not await policy_healthy():
        log.warning("admin_path_disabled_unhealthy_policy")
        raise ServiceDegradedError("admin actions temporarily disabled")
    if not await can_view(user, action.resource):
        raise AuthorizationError
    return await perform(action)
```

When the policy service is unhealthy, *all* admin actions fail closed with a clear, distinct error. Read paths can continue with cached decisions; write paths cannot.

---

## Concept 5 — Bounded everything (defense against DoS)

OWASP API4:2023 — Unrestricted Resource Consumption — is largely solved by bounding every resource at every layer.

### HTTP request sizes

```python
# >>> FastAPI / Starlette
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

MAX_BYTES = 1_000_000

class BodySizeLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        cl = int(request.headers.get("content-length", 0))
        if cl > MAX_BYTES:
            return JSONResponse({"detail": "request too large"}, status_code=413)
        return await call_next(request)
```

For services without a Content-Length header, read in chunks and abort if the total exceeds `MAX_BYTES`.

### Pagination caps

```python
# >>> requires pydantic
from pydantic import BaseModel, ConfigDict, Field
from typing import Annotated

class Pagination(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    limit: Annotated[int, Field(ge=1, le=100)] = 20      # max 100, default 20
    offset: Annotated[int, Field(ge=0, le=10_000)] = 0
```

Stage 1a's typed parameters prevent unbounded page sizes by construction.

### Per-user rate limiting

```python
# >>> requires slowapi (FastAPI/Starlette compatible)
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.post("/login")
@limiter.limit("5/minute")
async def login(...): ...
```

Per-user (or per-IP) rate limits cap the work an attacker can demand. Pair with circuit breakers on the database.

### Concurrency caps

```python
# >>> stdlib
import asyncio

semaphore = asyncio.Semaphore(50)        # at most 50 concurrent calls

async def call_external(client, url):
    async with semaphore:
        return await client.get(url, timeout=5)
```

Without the semaphore, your service can have ten thousand outstanding HTTP calls; with it, never more than fifty.

---

## Concept 6 — Runtime isolation when running untrusted code

If your service must execute untrusted Python (user-submitted scripts, dynamically-loaded plugins, ML model code from the network), the *interpreter is not a sandbox*. Use OS-level isolation.

### `resource.setrlimit` (POSIX)

```python
# >>> stdlib (POSIX only)
import resource, signal

# CPU time (seconds)
resource.setrlimit(resource.RLIMIT_CPU, (5, 5))

# Address space (bytes) — caps memory
resource.setrlimit(resource.RLIMIT_AS, (256 * 1024 * 1024, 256 * 1024 * 1024))

# File descriptors
resource.setrlimit(resource.RLIMIT_NOFILE, (32, 32))

# Wall-clock alarm
signal.alarm(10)        # SIGALRM after 10s
```

These caps apply to the *current process* and its descendants. Set them at the start of a worker that runs untrusted code; do not set them in your main service (the limits will apply globally).

### `pyseccomp` (Linux only)

`pyseccomp` is a Python binding to the Linux seccomp-bpf syscall filter. You whitelist a small set of allowed syscalls; anything else kills the process.

```python
# >>> requires pyseccomp; pip install pyseccomp; Linux only
import seccomp

f = seccomp.SyscallFilter(seccomp.KILL)         # default: kill on any syscall
for s in ["read", "write", "exit", "exit_group", "rt_sigreturn", "fstat", "mmap", "munmap"]:
    f.add_rule(seccomp.ALLOW, s)
f.load()

# After f.load(), any syscall not in the whitelist immediately kills the process.
```

This is *strong* isolation — even a complete RCE in the sandboxed process cannot do much beyond crashing itself, because almost every interesting action requires a syscall that isn't allowed.

### Container isolation

For most "run untrusted code" needs, containers (Docker, podman) are the practical answer:
- Run the worker in a container with no network (`--network=none`).
- Read-only root filesystem (`--read-only`).
- Dropped capabilities (`--cap-drop=ALL`).
- Resource limits (`--cpus`, `--memory`).
- A small, audited base image (distroless or chainguard).

For higher assurance, **gVisor** (Google's userspace kernel) or **Firecracker** (AWS's minimal VMM) sandbox container processes from the host kernel. Use these when running adversarial workloads.

### What *not* to use as a sandbox

- `RestrictedPython` — historically broken; don't trust it.
- "Sandboxed exec" with a custom `__builtins__` dict — multiple bypasses; never sufficient.
- AST-walking validators — incomplete; the Python AST has too many edge cases.

The Python interpreter has never been designed as a security boundary. If you need one, use the OS.

---

## Anti-pattern ↔ Safe-pattern catalog

### Pair 1 — HTTP without timeout (CWE-400)

```python
# Noncompliant
response = requests.get(url)
```

```python
# Compliant
response = requests.get(url, timeout=(5, 10))
```

### Pair 2 — Unbounded retry loop

```python
# Noncompliant
while True:
    try: return call_api()
    except: time.sleep(1)
```

```python
# Compliant — tenacity with bounded attempts and selective retry
@retry(stop=stop_after_attempt(3), wait=wait_exponential(),
       retry=retry_if_exception_type(TransientError), reraise=True)
def call(): return call_api()
```

### Pair 3 — Unbounded queue

```python
# Noncompliant
queue = asyncio.Queue()                 # default maxsize=0 means unbounded!
```

```python
# Compliant
queue = asyncio.Queue(maxsize=1000)
```

### Pair 4 — Unbounded `lru_cache` (CWE-789)

```python
# Noncompliant
@lru_cache                              # default maxsize=128, but easy to forget
```

```python
# Compliant — explicit bound; documented
@lru_cache(maxsize=1024)
```

### Pair 5 — `RestrictedPython` as sandbox (CWE-693)

```python
# Noncompliant
from RestrictedPython import compile_restricted
exec(compile_restricted(user_code, "<x>", "exec"))
```

```python
# Compliant — subprocess + setrlimit + seccomp + container
# Run untrusted code in an isolated worker process; not in your interpreter.
```

### Pair 6 — Authz check without log/span (CWE-778)

```python
# Noncompliant
def can(user, res):
    return policy.check(user, res)
```

```python
# Compliant
def can(user, res):
    with tracer.start_as_current_span("authz.can") as sp:
        sp.set_attribute("user.id", user.id)
        result = policy.check(user, res)
        sp.set_attribute("authz.outcome", "allow" if result else "deny")
        return result
```

### Pair 7 — `requests` without `verify` discipline (CWE-295; from Stage 1f, repeated for runtime)

```python
# Noncompliant
requests.get(url, verify=False)
```

```python
# Compliant
requests.get(url, verify="/etc/ssl/corporate-ca.pem", timeout=(5, 10))
```

### Pair 8 — Silent fallback on policy error (CWE-754)

```python
# Noncompliant
try: result = policy.check(user, res)
except Exception: result = True             # fail OPEN
```

```python
# Compliant
try: result = policy.check(user, res)
except Exception:
    log.exception("policy_error_failing_closed")
    result = False                          # fail CLOSED
```

---

## Try-it-yourself prompts

```python
# 1. Predict which audit events fire on this code
import sys
events = []
sys.addaudithook(lambda e, a: events.append(e))
import json
json.loads('{"x": 1}')
print(set(events))
# Predict: which events fire? (Spoiler: more than you'd think.)
```

```python
# 2. Demonstrate the timeout behavior
import httpx
try:
    httpx.get("http://10.255.255.1", timeout=httpx.Timeout(connect=1.0, read=1.0))
except httpx.ConnectTimeout:
    print("timeout as expected")
# Predict: what happens without timeout=? Don't run that one.
```

```python
# 3. Predict the circuit breaker behavior
import pybreaker
breaker = pybreaker.CircuitBreaker(fail_max=2, reset_timeout=10)
@breaker
def fail(): raise ValueError("boom")

for i in range(5):
    try: fail()
    except ValueError: print(i, "value error")
    except pybreaker.CircuitBreakerError: print(i, "BREAKER OPEN")
# Predict: which iteration first sees BREAKER OPEN?
```

```python
# 4. Predict resource.setrlimit behavior
import resource
soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
print(f"current: soft={soft} hard={hard}")
# resource.setrlimit(resource.RLIMIT_NOFILE, (10, 10))
# Now try: open many files. What error?
```

(Answers: 1 → at minimum `import` fires for the json module; on Python 3.11+, `compile` may also fire if not cached. 2 → without timeout, `httpx.get` blocks for ~minutes (TCP default). 3 → iteration 2 first sees `BREAKER OPEN` (after `fail_max=2` failures). 4 → after `setrlimit`, opening too many files raises `OSError: [Errno 24] Too many open files`.)

---

## Hands-on lab — `runtime_security.py` module

**Goal.** A small library that combines the Stage 3 disciplines:

1. `install_audit_hook(redacted_keys, otel_tracer)` — installs a `sys.addaudithook` that emits structured logs and OTel spans for high-risk events.
2. `bounded_http_client(timeout=5)` — returns an `httpx.Client` with sane timeouts and a transport that raises on response sizes > 10 MB.
3. `with_circuit_breaker(fail_max=5, reset_timeout=30)` — decorator factory.
4. `fail_closed(deny_value)` — decorator that wraps a function, catches any exception, logs it, and returns the configured `deny_value`. Useful for authorization checks.
5. Cross-platform: works on linux-64, osx-arm64, win-64. (sandboxing helpers are POSIX-only and behind a feature flag.)

**Time:** ~75 minutes.

### Starter code

```python
# runtime_security/__init__.py
from .audit import install_audit_hook, HIGH_RISK_DEFAULT
from .http import bounded_http_client, ResponseTooLarge
from .breaker import with_circuit_breaker
from .closed import fail_closed
__all__ = [
    "install_audit_hook", "HIGH_RISK_DEFAULT",
    "bounded_http_client", "ResponseTooLarge",
    "with_circuit_breaker",
    "fail_closed",
]
```

```python
# runtime_security/audit.py
import sys
import structlog

HIGH_RISK_DEFAULT = frozenset({
    "subprocess.Popen", "os.system", "os.exec",
    "compile", "exec",
    "import",
    "pickle.find_class",
    "urllib.Request",
    "socket.connect",
})

_log = structlog.get_logger("audit")

def install_audit_hook(*, high_risk: frozenset[str] = HIGH_RISK_DEFAULT,
                       tracer=None) -> None:
    """Install a sys audit hook that logs high-risk events.
    Optionally emits an OTel span per event when `tracer` is provided."""
    def hook(event: str, args):
        if event in high_risk:
            _log.info("audit_event", event=event, args=str(args)[:200])
            if tracer is not None:
                with tracer.start_as_current_span("audit.event") as sp:
                    sp.set_attribute("audit.event", event)
                    sp.set_attribute("audit.args_preview", str(args)[:200])
    sys.addaudithook(hook)
```

```python
# runtime_security/http.py
import httpx

class ResponseTooLarge(Exception): ...

def bounded_http_client(*,
                        timeout: float = 5.0,
                        max_response_bytes: int = 10 * 1024 * 1024,
                        verify: str | bool = True,
                        headers: dict[str, str] | None = None) -> httpx.Client:
    """Return an httpx.Client with timeouts, body-size cap, and explicit verify."""
    base_headers = {"User-Agent": "secure-runtime/1"}
    base_headers.update(headers or {})

    def event_hook(response: httpx.Response):
        cl = response.headers.get("content-length")
        if cl is not None and int(cl) > max_response_bytes:
            raise ResponseTooLarge(f"content-length {cl} > {max_response_bytes}")

    return httpx.Client(
        timeout=httpx.Timeout(connect=timeout, read=timeout, write=timeout, pool=timeout),
        verify=verify,
        headers=base_headers,
        event_hooks={"response": [event_hook]},
    )
```

```python
# runtime_security/breaker.py
from typing import Callable, TypeVar, Any
import pybreaker
from functools import wraps

T = TypeVar("T")

def with_circuit_breaker(*,
                          fail_max: int = 5,
                          reset_timeout: int = 30,
                          name: str = "default") -> Callable[[Callable[..., T]], Callable[..., T]]:
    breaker = pybreaker.CircuitBreaker(fail_max=fail_max, reset_timeout=reset_timeout, name=name)
    def decorator(fn: Callable[..., T]) -> Callable[..., T]:
        @wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> T:
            return breaker.call(fn, *args, **kwargs)
        return wrapper
    return decorator
```

```python
# runtime_security/closed.py
from typing import Callable, TypeVar, Any
import structlog
from functools import wraps

T = TypeVar("T")
_log = structlog.get_logger("authz")

def fail_closed(deny_value: T) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """Decorator: any exception → log + return deny_value (fail closed)."""
    def decorator(fn: Callable[..., T]) -> Callable[..., T]:
        @wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> T:
            try:
                return fn(*args, **kwargs)
            except Exception:
                _log.exception("fail_closed", function=fn.__name__)
                return deny_value
        return wrapper
    return decorator
```

### Tests

```python
# tests/test_runtime_security.py
import pytest, structlog
from runtime_security import install_audit_hook, fail_closed, with_circuit_breaker

def test_audit_hook_logs_event(capsys):
    structlog.configure(processors=[structlog.processors.JSONRenderer()])
    install_audit_hook()
    import subprocess
    subprocess.run(["echo", "hi"], capture_output=True)
    out = capsys.readouterr().out
    assert "subprocess.Popen" in out

def test_fail_closed_returns_deny_value():
    @fail_closed(deny_value=False)
    def boom(): raise RuntimeError("boom")
    assert boom() is False

def test_circuit_breaker_opens_after_fail_max():
    import pybreaker
    @with_circuit_breaker(fail_max=2, reset_timeout=10, name="t")
    def fail(): raise ValueError("boom")
    for _ in range(2):
        with pytest.raises(ValueError): fail()
    with pytest.raises(pybreaker.CircuitBreakerError): fail()
```

### Verification

```bash
$ pytest -q tests/test_runtime_security.py
# >>> ...                                             [100%]

$ ruff check --select S,B runtime_security
# >>> All checks passed!

$ bandit -r runtime_security
# >>> No issues identified.
```

The artifact: drop into `conda-helpers/security/runtime_security/`. Cross-platform pure Python; sandboxing helpers (`setrlimit_caps`, `seccomp_minimal`) live in optional submodules behind feature flags so the package imports cleanly on Windows.

---

## Tools used in this stage

| Tool                      | Purpose                        | Install                                             | Catches                                   | Misses                                              | Docs                                        |
| ------------------------- | ------------------------------ | --------------------------------------------------- | ----------------------------------------- | --------------------------------------------------- | ------------------------------------------- |
| stdlib `sys.addaudithook` | PEP 578 audit events           | included                                            | a wide class of security-sensitive events | the developer who installs no hook                  | docs.python.org/3/library/audit_events.html |
| `structlog`               | Structured logs with redaction | `conda install structlog`                           | unredacted secrets                        | the line you didn't log                             | structlog.org                               |
| `opentelemetry-sdk`       | Traces, metrics, logs          | `conda install opentelemetry-sdk opentelemetry-api` | unattributed activity                     | spans without security attributes                   | opentelemetry.io                            |
| `httpx`                   | HTTP client with timeouts      | `conda install httpx`                               | hung connections                          | servers ignoring timeouts (use circuit breaker too) | python-httpx.org                            |
| `tenacity`                | Retry decorators               | `conda install tenacity`                            | transient failures                        | structural failures (bug, not transient)            | tenacity.readthedocs.io                     |
| `pybreaker`               | Circuit breakers               | `pip install pybreaker`                             | cascading failures                        | wrong threshold tuning                              | github.com/danielfm/pybreaker               |
| `slowapi`                 | Per-user/IP rate limiting      | `conda install slowapi`                             | brute force, scraping                     | distributed attackers (use IP intelligence)         | github.com/laurentS/slowapi                 |
| stdlib `resource`         | POSIX rlimits                  | included                                            | resource exhaustion in workers            | requires POSIX; doesn't isolate syscalls            | docs.python.org/3/library/resource.html     |
| `pyseccomp`               | Linux syscall filtering        | `pip install pyseccomp`                             | broad syscall surface                     | non-Linux                                           | github.com/seccomp/libseccomp               |
| Bandit B113               | Missing `requests` timeout     | `conda install bandit`                              | static cases                              | dynamic timeouts                                    | bandit.readthedocs.io                       |
| Ruff `S113`               | Same; lint-speed               | `conda install ruff`                                | static cases                              | dynamic                                             | docs.astral.sh/ruff                         |

---

## References

- PEP 578 — Python Runtime Audit Hooks: `peps.python.org/pep-0578/`
- Python audit events table: `docs.python.org/3/library/audit_events.html`
- Python `resource` module: `docs.python.org/3/library/resource.html`
- Python `signal` module: `docs.python.org/3/library/signal.html`
- `asyncio.timeout` docs (3.11+): `docs.python.org/3/library/asyncio-task.html#asyncio.timeout`
- OpenTelemetry Python: `opentelemetry.io/docs/languages/python/`
- OpenTelemetry semantic conventions: `opentelemetry.io/docs/specs/semconv/`
- httpx timeouts: `python-httpx.org/advanced/#timeout-configuration`
- requests timeouts: `docs.python-requests.org/en/latest/user/advanced/#timeouts`
- tenacity: `tenacity.readthedocs.io`
- pybreaker: `github.com/danielfm/pybreaker`
- slowapi: `github.com/laurentS/slowapi`
- gVisor (container sandbox): `gvisor.dev`
- Firecracker (microVM): `firecracker-microvm.github.io`
- pyseccomp: `github.com/seccomp/libseccomp`
- Distroless container images: `github.com/GoogleContainerTools/distroless`
- Chainguard images: `images.chainguard.dev`
- OWASP Top 10:2025 A09 Security Logging and Alerting Failures: `owasp.org/Top10/2025/`
- OWASP Top 10:2025 A04 Insecure Design (resource limits): `owasp.org/Top10/2025/`
- OWASP API4:2023 Unrestricted Resource Consumption: `owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/`
- CWE-400 Uncontrolled Resource Consumption: `cwe.mitre.org/data/definitions/400.html`
- CWE-693 Protection Mechanism Failure: `cwe.mitre.org/data/definitions/693.html`
- CWE-778 Insufficient Logging: `cwe.mitre.org/data/definitions/778.html`
- CWE-789 Memory Allocation with Excessive Size Value: `cwe.mitre.org/data/definitions/789.html`
- Real Python — *Python Logging*: `realpython.com/python-logging/`

---

## Connections

- **Back to Stage 1c** — fail-closed is a runtime concern but its rules were established in error handling.
- **Back to Stage 1g** — secrets-redacting log filter from 02g feeds into structlog here in runtime context.
- **Back to Stage 2** — every assertion property has a runtime cost; bounded-everything is the property-test for production.
- **Forward to Stage 4** — OWASP API4:2023 (Unrestricted Resource Consumption) is largely solved by this stage; OWASP API8:2023 (Security Misconfiguration) requires the full bundle.
- **Forward to Stage 7** — audit hooks plus structured logs are the *forensic primitive* for incident response.
- **Forward to Stage 8** — agent tool calls become audit events; capability narrowing becomes resource-limited subprocess workers.

---

## Self-check

1. Why are PEP 578 audit hooks irremovable once installed?
2. What does `httpx.Timeout(connect=2, read=5, write=5, pool=5)` express that a single `timeout=5` does not?
3. When is a circuit breaker the right choice over `tenacity` retries?
4. Why is `RestrictedPython` not a security boundary?
5. What attribute should every authorization span carry?
6. What's the difference between `RLIMIT_AS` and `RLIMIT_DATA`?
7. Why is sampling a problem for security spans, and how do you fix it?
8. When the policy service is down, why is "fail open for read, fail closed for write" a defensible design?

<details>
<summary>Answers</summary>

1. To prevent malicious code from disabling auditing once it has run. Hooks added before the bug-bearing code runs cannot be unwired by it. The trade-off: hooks must be lightweight and correct; you don't get a do-over.
2. Different timeouts for distinct phases — connect (TCP/TLS handshake), read (server responds), write (client uploads), pool (acquiring a connection from a pool). Single `timeout=` applies the same value to all phases; the named form lets you tune them independently (e.g., short connect, long read for slow downstreams).
3. Use a circuit breaker when failures are *systemic* — a downstream is fully or mostly degraded — and continued retries would amplify load on the failing service. Use `tenacity` retries when failures are *transient* — packet drops, brief overloads — and a few retries with backoff usually succeed.
4. The Python interpreter has hundreds of edge cases that allow escape from any in-interpreter restriction. RestrictedPython has been bypassed multiple times historically. The structural answer is OS-level isolation (subprocess + setrlimit + seccomp + container).
5. `authz.outcome` (allow/deny/error) — at minimum. Plus `user.id`, `resource.type`, `resource.id` (not contents). With these four attributes, the trace store becomes a queryable security audit log.
6. `RLIMIT_AS` caps total *address space* (virtual memory) — what `mmap`, allocator, and stack can use combined. `RLIMIT_DATA` caps the data segment (heap) on systems that distinguish. `RLIMIT_AS` is the practical "memory cap" for Python workers.
7. Default sampling drops most spans to control volume; security spans you'd want all of them. Use `ParentBased(ALWAYS_ON)` for security tracers, or carve out a separate tracer with always-on sampling.
8. Read paths can use cached authorization decisions (the "what alice can see" doesn't change minute-to-minute), so a short outage is recoverable. Write paths cause durable state changes — losing a `deny` decision means an unauthorized write becomes permanent. Different blast radii justify different policies.

</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** the running process is hostile territory. Every I/O has a timeout; every privileged decision is a span; every untrusted code path is OS-isolated. The hostile environment is the design environment.
- **For future →** every new service adopts `runtime_security.install_audit_hook()` at the top of `main()`, uses `bounded_http_client()` everywhere, wraps authorization checks in `fail_closed`, and instruments authz decisions as OTel spans.
- **Automate it →** Bandit B113 (missing `requests` timeout); Ruff `S113`; Semgrep custom rule for `httpx.Client(...)` without `timeout=`; pre-commit refuses any new code that calls `requests.get(url)` without a timeout argument.
- **Utility improvement →** `conda-helpers/security/runtime_security/` (this lab) is the most leveraged artifact in this stage. Reused on every service. Cross-platform; sandboxing helpers behind feature flags.
- **Watch out for →** "tests pass with `time.sleep`" — production timing is not test timing. Inject a clock; don't trust wall time.
- **Post-mortem →** for every incident, ask three questions: (a) which audit event would have caught this? (b) which OTel attribute would have anomaly-flagged it? (c) which timeout / circuit breaker / queue cap would have contained the blast radius? File the answers in your CVE corpus.

---

**Docs →** Store this stage at `docs/learning/security/04-stage3-runtime-security.md`. Cross-link from `00-master-index.md`.

---

**Next:** [`05-stage4-api-and-application-security.md`](./05-stage4-api-and-application-security.md) — API & Application Security.
