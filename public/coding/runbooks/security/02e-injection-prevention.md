---
type: Runbook
title: "Runbook: Injection Prevention (CWE-78/89/94)"
description: "Safe subprocess argv, parameterized SQL, template escaping, and safe regex."
tags: [coding, python, injection, cwe-78, cwe-89]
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

# Stage 1e — Injection Prevention

> **Time:** ~5 hours · **Prerequisites:** Stage 0 + Stage 1 parent + 02a–02d · **Iceberg quadrant:** AI-augmentable
> **Learning objective:** Recognize every place your Python code crosses *into another language* — shell, SQL, paths, templates, regex, LDAP — and use the language-appropriate safe pattern at each crossing.
> **Environment:** stdlib + `sqlalchemy` (SQL examples) + `jinja2` (template examples).

---

## Why this sub-file matters

Injection attacks remain in the OWASP Top 10 because they keep showing up in new forms. The mechanism is always the same: code constructs a string in language X (shell, SQL, path, template, regex, LDAP) by concatenating attacker-controlled data, then passes that string to an interpreter for X. The interpreter does what the string says — including the parts the developer did not intend.

The fix is also always the same: **don't construct strings in language X by concatenation; use the language's parameterized API.** Parameterization separates *code* from *data* at the interpreter boundary, so attacker-supplied data cannot become code.

This sub-file walks the six injection surfaces a Python codebase typically touches:

1. **Shell** — `subprocess` with `shell=True` and string interpolation (CWE-78).
2. **SQL** — string-built queries (CWE-89).
3. **Path** — concatenating user input onto a base path (CWE-22).
4. **Template** — rendering user input as a Jinja2 template (CWE-94).
5. **Regex** — user-supplied patterns and catastrophic backtracking (CWE-1333).
6. **LDAP and other DSLs** — same pattern, different interpreter (CWE-90).

Each gets a concrete vulnerable example, a concrete safe example, and the rule that makes the safe pattern automatic.

---

## Concept 1 — What injection is, structurally

The mental model: every time your code calls `interpreter(string_built_from_user_input)`, you are giving the user a programming language. If the call is `subprocess.run("ls " + filename, shell=True)`, the user has shell scripting. If it's `cur.execute("SELECT * WHERE id=" + uid)`, the user has SQL. If it's `Template(user_string).render()`, the user has Python (via Jinja2 attribute traversal).

The fix is to call the API that *separates code from data*:

```
"ls " + filename                  →  subprocess.run(["ls", filename])
"SELECT … WHERE id=" + uid        →  cur.execute("SELECT … WHERE id=?", (uid,))
base_path + user_input            →  (base / user_input).resolve(); is_relative_to(base)
Template(user_string).render()    →  Environment(autoescape=True).get_template(...).render(name=user_string)
```

In every safe form, the *language structure* is fixed at compile time and the *data* is passed separately. The interpreter cannot be tricked into reinterpreting data as code.

**Connection to Stage 0.** This is *fail-safe defaults* (Saltzer 2): the safe APIs are the unsurprising ones; the unsafe APIs (`shell=True`, raw SQL strings, `Template(...)`) require explicit opt-in. The discipline is to never opt in.

---

## Concept 2 — Shell injection (CWE-78)

The single most dangerous Python pattern is `subprocess.run(some_string, shell=True)` where `some_string` is built from user input.

### The vulnerability

```python
# Noncompliant — shell=True with f-string interpolation
import subprocess
filename = input("filename: ")
subprocess.run(f"convert {filename}", shell=True)
```

If `filename` is `"image.png; rm -rf $HOME"`, the shell sees:
```
convert image.png; rm -rf $HOME
```
and runs both commands. Special characters that subvert the shell include `;`, `&&`, `|`, backticks, `$()`, `<`, `>`, and newlines.

### The fix — `shell=False` with argv list

```python
# Compliant — argv list; the OS sees one program with one argument
import subprocess
filename = input("filename: ")
subprocess.run(["convert", filename], shell=False, check=True, timeout=30)
```

`shell=False` is the default. The arguments go to the OS `exec` call as separate strings; the kernel does not interpret them as shell. `convert` receives `image.png; rm -rf $HOME` as a single filename argument and fails with "file not found" — which is the correct behavior.

### Safe-by-default options

```python
# Use these explicit options every time:
subprocess.run(
    ["convert", input_path, output_path],
    shell=False,        # explicit (it's the default; still write it for clarity)
    check=True,         # raise on non-zero exit; never silently ignore failure
    timeout=30,         # bound the call (Stage 3 — DoS defense)
    capture_output=True,
    text=True,
)
```

### When you genuinely need shell features

If you actually need pipes, redirects, or globbing, use Python rather than `shell=True`:

```python
# Noncompliant
subprocess.run(f"grep error {logfile} | head -100", shell=True)
```

```python
# Compliant — Python composes the pipeline; subprocesses see only argv
import subprocess
p1 = subprocess.Popen(["grep", "error", logfile], stdout=subprocess.PIPE)
p2 = subprocess.Popen(["head", "-100"], stdin=p1.stdout, stdout=subprocess.PIPE, text=True)
p1.stdout.close()
out, _ = p2.communicate(timeout=30)
```

Or, for shell-glob-like things, use `pathlib` and `glob`:

```python
import pathlib
matches = list(pathlib.Path("/var/log").glob("*.log"))
subprocess.run(["tar", "czf", "/tmp/logs.tgz", *map(str, matches)], check=True)
```

### `shlex.quote` is not a primary defense

```python
# DOES work, but is fragile and platform-dependent
import shlex
subprocess.run(f"convert {shlex.quote(filename)}", shell=True)
```

`shlex.quote` produces shell-safe quoting on POSIX but is documented to *not* be safe for Windows `cmd.exe`. Use it only when you genuinely cannot use `shell=False` (rare). The first-line fix is always argv list + `shell=False`.

### CVE pattern

CWE-78 (OS Command Injection) is a perennial Top 25 weakness. Real CVEs in Python projects often arise from "string built from filename" or "string built from URL fragment" passed to `subprocess(..., shell=True)`.

---

## Concept 3 — SQL injection (CWE-89)

### The vulnerability

```python
# Noncompliant — f-string SQL
cur.execute(f"SELECT * FROM users WHERE name='{name}'")
```

If `name` is `' OR '1'='1`, the query becomes:
```sql
SELECT * FROM users WHERE name='' OR '1'='1'
```
returning every row. If `name` is `'; DROP TABLE users;--`, you have a destructive injection.

### The fix — DB-API parameterization

Every Python DB driver supports a parameterized form. The placeholder differs (`?` for sqlite3, `%s` for psycopg / mysql-connector). The principle is identical: the SQL structure is fixed; the parameter binds *as a value*, not as part of the query.

```python
# Compliant — sqlite3 ? placeholders
import sqlite3
con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE users (id INTEGER, name TEXT)")
con.execute("INSERT INTO users VALUES (?, ?)", (1, "alice"))

# Look up safely
name = "' OR '1'='1"   # malicious input
rows = con.execute("SELECT * FROM users WHERE name = ?", (name,)).fetchall()
print(rows)
# >>> []   ← the literal string was used as a value; no rows match
```

```python
# Compliant — psycopg %s placeholders
cur.execute("SELECT * FROM users WHERE name = %s AND active = %s", (name, True))
```

### SQLAlchemy

For raw SQL via SQLAlchemy use `text()` with `bindparams`:

```python
from sqlalchemy import text
result = conn.execute(
    text("SELECT * FROM users WHERE name = :name AND active = :active"),
    {"name": name, "active": True},
)
```

For ORM-level queries, parameterization is automatic:

```python
session.query(User).filter(User.name == name).all()   # parameterized for you
```

### What `executescript` and `executemany` do not protect against

`executescript` runs multiple statements; it does **not** parameterize. Treat it like `eval` of SQL: only ever feed it constant strings.

`executemany(sql, seq_of_params)` *does* parameterize each row but the SQL structure must still be fixed.

### Identifier injection

Parameterization protects values, not identifiers (table or column names). If you must accept a column name from user input, **whitelist** it:

```python
# Noncompliant — column name from user, no whitelist
column = request.args["sort"]
cur.execute(f"SELECT * FROM users ORDER BY {column}")
```

```python
# Compliant — whitelist of allowed column names
ALLOWED_COLUMNS = frozenset({"id", "name", "created_at"})
column = request.args["sort"]
if column not in ALLOWED_COLUMNS:
    raise ValueError("invalid sort column")
cur.execute(f"SELECT * FROM users ORDER BY {column}")
```

The whitelist is the type system you'd want — closed set of legal values, like `Literal[...]` from Stage 1a.

---

## Concept 4 — Path traversal (CWE-22)

### The vulnerability

```python
# Noncompliant — concatenating user input into a path
import pathlib
base = pathlib.Path("/srv/uploads")
target = base / user_input            # if user_input is "../../etc/passwd", target escapes base
data = target.read_bytes()
```

`pathlib`'s `/` operator does not check containment. A user input of `../../etc/passwd` produces `/srv/uploads/../../etc/passwd` which resolves to `/etc/passwd`.

### The fix — resolve and check containment

```python
# Compliant — resolve to absolute, check is_relative_to
import pathlib
base = pathlib.Path("/srv/uploads").resolve()
target = (base / user_input).resolve()
if not target.is_relative_to(base):
    raise PermissionError(f"path escapes {base}: {target}")
data = target.read_bytes()
```

Two steps:
1. **`.resolve()`** — converts to absolute path and follows `..` and symlinks.
2. **`.is_relative_to(base)`** (Python 3.9+) — verifies the resolved target lies within `base`.

### `os.path.realpath` for older Python or POSIX-style code

```python
# Equivalent, stdlib pre-3.9
import os, os.path
base = os.path.realpath("/srv/uploads")
target = os.path.realpath(os.path.join(base, user_input))
if not target.startswith(base + os.sep) and target != base:
    raise PermissionError("path escapes base")
```

### Symlink races (TOCTOU)

`resolve()` follows symlinks at the time of call. A determined attacker who can create symlinks in your upload directory between your check and your read can still escape. Defense:

```python
# Defense in depth: open with O_NOFOLLOW where supported
import os
fd = os.open(target, os.O_RDONLY | os.O_NOFOLLOW)
try:
    data = os.read(fd, 10 * 1024 * 1024)
finally:
    os.close(fd)
```

`O_NOFOLLOW` makes the open fail if the final component is a symlink. POSIX-only (Linux, macOS); Windows requires equivalent care via `CreateFileW` flags exposed less directly. For maximum safety, store user uploads in a directory the attacker cannot create symlinks in (your own code's `tempfile`-managed area, not user-writable space).

### Filename sanitization

```python
# When you must derive a filename from user input, hash or whitelist
import hashlib, pathlib
def safe_filename(user_supplied_name: str) -> str:
    # Hash defeats path traversal entirely
    h = hashlib.blake2b(user_supplied_name.encode("utf-8"), digest_size=32).hexdigest()
    return h
```

This is the strategy used by the `SignedJsonCache` in Stage 1d — every cache key becomes a hex hash, so no user input ever reaches the path concatenation as-is.

---

## Concept 5 — Server-side template injection (SSTI, CWE-94)

Jinja2 templates can access Python attributes. If you let a user *write the template*, they can traverse to `os.system` and execute commands.

### The vulnerability

```python
# Noncompliant — user controls the template source
from jinja2 import Template
greeting = Template(user_supplied_template).render()
```

If `user_supplied_template` is:
```
{{ ''.__class__.__mro__[1].__subclasses__() }}
```
the attacker now sees every Python class loaded in the process — including `subprocess.Popen`, which they can then call. SSTI is **functionally equivalent to RCE** in most templating engines.

### The fix — never let users write template source

```python
# Compliant — fixed template; user data passes as variables
from jinja2 import Environment, FileSystemLoader, select_autoescape
env = Environment(
    loader=FileSystemLoader("templates"),
    autoescape=select_autoescape(["html", "xml"]),     # always on for HTML
)
tmpl = env.get_template("greeting.html")
out = tmpl.render(name=user_supplied_name)             # name is a value, not template source
```

The user's input is *data* (a `name`), not *code* (a template). The template structure is fixed in your repo.

### `autoescape` — defense against XSS in HTML templates

`autoescape` HTML-escapes any value rendered into an HTML template (so `&lt;script>` becomes `&lt;script&gt;`). Always on for HTML / XML / SVG. Off for plain text or non-HTML formats. The `select_autoescape` helper picks based on filename extension — safer than a global on/off.

### `SandboxedEnvironment` is not a substitute

Jinja2 ships a `SandboxedEnvironment` that restricts attribute access. It has been bypassed multiple times historically; treat it as defense in depth, never as the primary mechanism. The primary mechanism is *don't render user-supplied template source.*

### Other template engines

- **Mako**, **Chameleon**: same RCE-on-user-template story; same fix.
- **Django templates**: more restricted than Jinja2 by default — attribute access is disallowed in the template language. Still: never `Template(user_string).render()`.
- **Plain `str.format`**: can be exploited (`"{0.__class__.__mro__}".format(x)`) — never call `format` on a user-controlled format string.

---

## Concept 6 — Regex DoS (ReDoS, CWE-1333)

### The vulnerability

Some regex patterns exhibit *catastrophic backtracking*: their match time grows exponentially with input length. An attacker feeds a small, crafted input and the regex engine takes minutes or hours.

```python
# Noncompliant — vulnerable pattern + unbounded input
import re
PAT = re.compile(r"^(a+)+$")              # nested quantifiers — classic ReDoS
PAT.fullmatch("a" * 30 + "b")             # exponential time on the trailing 'b'
```

The pattern `(a+)+` backtracks through every partition of the `a`s when the trailing `b` makes the match fail. With 30 `a`s, the engine can spin for minutes.

### The fix — three rules

1. **Avoid nested quantifiers.** `(a+)+`, `(a*)*`, `(a|a)*` are all suspect.
2. **Anchor patterns.** `^` and `$` (or `\A` and `\Z`) prevent the engine from trying every starting position.
3. **Bound the input.** Cap the input length *before* applying the regex.

```python
# Compliant — non-backtracking pattern; bounded input
import re
PAT = re.compile(r"^[a-z]{1,64}$")        # closed character class, bounded length
def is_username(s: str) -> bool:
    if len(s) > 64:                       # explicit length cap
        return False
    return PAT.fullmatch(s) is not None
```

### Test your regex on adversarial inputs

For any non-trivial regex, test with strings of length 10, 100, 1,000, 10,000 and a "nearly matches but fails at the end" suffix. Time each. Linear growth → safe. Anything else → rewrite.

```python
import re, time
PAT_BAD = re.compile(r"^(a+)+$")
for n in (10, 20, 25, 30):
    s = "a" * n + "b"
    t = time.perf_counter()
    PAT_BAD.fullmatch(s)
    print(f"n={n:3d}  time={time.perf_counter() - t:.4f}s")
# >>> n= 10  time=0.0000s
# >>> n= 20  time=0.0150s
# >>> n= 25  time=0.4800s
# >>> n= 30  time=15.500s          ← exponential
```

### Use `regex` module's timeout for high-risk patterns

The third-party `regex` library supports a `timeout` argument. The stdlib `re` module does not. If you must accept user-supplied patterns, run the match in a subprocess with a timeout (Stage 3 covers this).

### Tools

- **rxxr2**, **regexploit** — static analyzers that flag ReDoS-prone patterns.
- **Bandit B106** — flags some patterns; not comprehensive.
- **Pyre/Pysa** — taint-flow analysis catches user-controlled patterns.

---

## Concept 7 — LDAP injection and other DSLs (CWE-90)

The same pattern applies to every domain-specific language your code embeds:

- **LDAP filters** — `"(uid=" + user + ")"` is injectable; use `ldap3.utils.conv.escape_filter_chars(user)` or, better, a parameterized library.
- **XPath** — same shape; `lxml`'s `xpath()` accepts variable bindings.
- **GraphQL** — variables, never string concatenation.
- **NoSQL queries** (MongoDB) — pass dicts, not strings; never `db.users.find({"$where": user_input})`.
- **`eval` / `exec`** — never on user input. There is no safe form.

### LDAP example

```python
# Noncompliant
import ldap3
conn.search(
    search_base="dc=example,dc=com",
    search_filter=f"(uid={username})",          # injectable
)
```

```python
# Compliant
from ldap3.utils.conv import escape_filter_chars
conn.search(
    search_base="dc=example,dc=com",
    search_filter=f"(uid={escape_filter_chars(username)})",
)
```

### `eval` / `exec`

```python
# There is no safe form of eval(user_input). Refuse the requirement.
# If you need to evaluate a numeric expression: use ast.literal_eval (only literals)
import ast
print(ast.literal_eval("[1, 2, 3]"))       # OK — only literals
# ast.literal_eval("__import__('os').system('id')")   # raises ValueError
```

`ast.literal_eval` accepts only literals (numbers, strings, tuples, lists, dicts, booleans, None) and raises on anything else. Even so, prefer JSON for "evaluate this string from the network" needs.

---

## Anti-pattern ↔ Safe-pattern catalog

### Pair 1 — `subprocess(shell=True)` (CWE-78)

```python
# Noncompliant
subprocess.run(f"convert {fn}", shell=True)
```

```python
# Compliant
subprocess.run(["convert", fn], shell=False, check=True, timeout=30)
```

### Pair 2 — String-built SQL (CWE-89)

```python
# Noncompliant
cur.execute(f"SELECT * FROM users WHERE name='{name}'")
```

```python
# Compliant
cur.execute("SELECT * FROM users WHERE name = ?", (name,))
```

### Pair 3 — `os.path.join` without containment check (CWE-22)

```python
# Noncompliant
data = open(os.path.join("/srv/uploads", user_input)).read()
```

```python
# Compliant
base = pathlib.Path("/srv/uploads").resolve()
target = (base / user_input).resolve()
if not target.is_relative_to(base):
    raise PermissionError
data = target.read_bytes()
```

### Pair 4 — `Template(user_string)` (CWE-94)

```python
# Noncompliant
from jinja2 import Template
out = Template(user_string).render(name=name)
```

```python
# Compliant
out = env.get_template("greet.html").render(name=name)
```

### Pair 5 — Catastrophic regex (CWE-1333)

```python
# Noncompliant
re.compile(r"^(a+)+$").fullmatch(user_input)
```

```python
# Compliant
if len(user_input) > 64: raise ValueError
re.compile(r"^[a-z0-9_]{1,64}$").fullmatch(user_input)
```

### Pair 6 — LDAP filter concatenation (CWE-90)

```python
# Noncompliant
conn.search(filter=f"(uid={user})")
```

```python
# Compliant
from ldap3.utils.conv import escape_filter_chars
conn.search(filter=f"(uid={escape_filter_chars(user)})")
```

### Pair 7 — `os.system` (CWE-78)

```python
# Noncompliant — os.system always invokes a shell
os.system(f"rm {path}")
```

```python
# Compliant
import shutil
shutil.rmtree(path)            # pure Python; no shell
# or, for a binary:
subprocess.run(["rm", path], check=True)
```

### Pair 8 — `eval` / `exec` on user input

```python
# Noncompliant
result = eval(user_expression)
```

```python
# Compliant — refuse the requirement, or use ast.literal_eval for literals only
import ast
result = ast.literal_eval(user_expression)
```

---

## Try-it-yourself prompts

```python
# 1. Predict whether shell=False protects against `;` in a filename.
import subprocess
subprocess.run(["echo", "harmless; rm -rf /"], check=True)
# Predict the output. Then run.
```

```python
# 2. Predict the result of parameterized SQL with malicious input.
import sqlite3
con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE u (n TEXT)")
con.execute("INSERT INTO u VALUES (?)", ("alice",))
# Inject attempt:
rows = con.execute("SELECT * FROM u WHERE n = ?", ("' OR '1'='1",)).fetchall()
print(rows)  # predict
```

```python
# 3. Predict whether is_relative_to catches a `..` traversal after resolve.
import pathlib
base = pathlib.Path("/tmp/uploads").resolve()
attempt = (base / "../../etc/passwd").resolve()
print(attempt)
print(attempt.is_relative_to(base))
```

```python
# 4. Time a vulnerable regex on increasing input.
import re, time
PAT = re.compile(r"^(a+)+b$")          # vulnerable; the trailing b never matches
for n in (10, 15, 20, 22):
    s = "a" * n + "X"                  # X causes the match to fail
    t = time.perf_counter()
    PAT.fullmatch(s)
    print(f"n={n:3d}  time={time.perf_counter() - t:.4f}s")
```

(Answers: 1 → output is the literal string `harmless; rm -rf /` — `echo` printed it; no shell interpreted it. 2 → empty list (no row matches the literal). 3 → the resolved path is `/etc/passwd`; `is_relative_to(base)` is `False`. 4 → exponential growth in time.)

---

## Hands-on lab — `safe_shell_run` wrapper

**Goal.** Build a small wrapper around `subprocess.run` that:

1. Refuses `shell=True` (raises `ValueError`).
2. Requires the first argument to be a list of strings.
3. Sets `check=True` and a default `timeout=30` if the caller didn't.
4. Validates each argument against a whitelist of "safe characters" if a `strict_argv=True` flag is passed (alphanumerics, `-`, `_`, `.`, `/`, `=`, `:` only).
5. Logs the full argv (redacting any token that contains `password=` or `token=`).
6. Returns the same `CompletedProcess` shape `subprocess.run` returns.

**Time:** ~45 minutes.

### Starter code

```python
# safe_shell.py
from __future__ import annotations
import re, subprocess, structlog
from typing import Sequence

log = structlog.get_logger("safe_shell")

class UnsafeShellError(ValueError): ...

_SAFE_ARG = re.compile(r"^[A-Za-z0-9_\-./=:]+$")

def _redact(arg: str) -> str:
    # Redact common secret patterns
    if re.match(r"(password|token|api[_-]?key|secret)=", arg, flags=re.IGNORECASE):
        key, _, _ = arg.partition("=")
        return f"{key}=***"
    return arg

def safe_run(
    argv: Sequence[str],
    *,
    strict_argv: bool = False,
    timeout: float = 30.0,
    cwd: str | None = None,
    env: dict | None = None,
    capture_output: bool = True,
    text: bool = True,
) -> subprocess.CompletedProcess:
    if not isinstance(argv, (list, tuple)) or not argv:
        raise UnsafeShellError("argv must be a non-empty list of strings")
    if not all(isinstance(a, str) for a in argv):
        raise UnsafeShellError("all argv entries must be strings")
    if strict_argv:
        for a in argv:
            if not _SAFE_ARG.fullmatch(a):
                raise UnsafeShellError(f"argv entry violates strict whitelist: {a!r}")

    log.info("subprocess", argv=[_redact(a) for a in argv], cwd=cwd)
    return subprocess.run(
        list(argv),
        shell=False,                 # explicit; never shell
        check=True,
        timeout=timeout,
        cwd=cwd,
        env=env,
        capture_output=capture_output,
        text=text,
    )
```

### Tests

```python
# tests/test_safe_shell.py
import subprocess, pytest
from safe_shell import safe_run, UnsafeShellError

def test_basic_argv():
    r = safe_run(["echo", "hello"])
    assert r.stdout.strip() == "hello"

def test_string_argv_rejected():
    with pytest.raises(UnsafeShellError):
        safe_run("echo hello")        # not a list

def test_strict_argv_rejects_special():
    with pytest.raises(UnsafeShellError):
        safe_run(["echo", "a;b"], strict_argv=True)

def test_strict_argv_accepts_normal():
    r = safe_run(["echo", "a-b_c.1"], strict_argv=True)
    assert r.returncode == 0

def test_failure_raises():
    with pytest.raises(subprocess.CalledProcessError):
        safe_run(["false"])           # non-zero exit; check=True raises

def test_timeout(tmp_path):
    with pytest.raises(subprocess.TimeoutExpired):
        safe_run(["sleep", "5"], timeout=0.1)
```

### Verification

```bash
$ pytest -q tests/test_safe_shell.py
# >>> ......                                          [100%]

$ ruff check --select S safe_shell.py
# >>> All checks passed!

$ bandit safe_shell.py
# >>> No issues identified.
```

The artifact: drop `safe_shell.py` into `conda-helpers/security/safe_shell.py`. Cross-platform-aware (note: `strict_argv` whitelist is intentionally restrictive and may need extension on Windows for paths with `\`).

---

## Tools used in this sub-file

| Tool | Purpose | Install | Catches | Misses | Docs |
|---|---|---|---|---|---|
| stdlib `subprocess` | Process execution | included | nothing automatically — discipline-based | shell injection if `shell=True` | docs.python.org/3/library/subprocess.html |
| stdlib `pathlib` | Path manipulation | included | nothing automatically | path traversal — needs explicit `is_relative_to` | docs.python.org/3/library/pathlib.html |
| Bandit (B602/B603/B604/B605) | Static check for `shell=True` and `os.system` | `conda install bandit` | direct usage | aliased | bandit.readthedocs.io |
| Ruff `S602/S603/S604/S605` | Lint-speed equivalents | `conda install ruff` | direct usage | aliased | docs.astral.sh/ruff |
| Semgrep `p/python` | Multi-pattern injection rules | `conda install -c conda-forge semgrep` | a wider class of injections including SQL | semantic | semgrep.dev |
| `ldap3` `escape_filter_chars` | LDAP filter escaping | `conda install ldap3` | LDAP injection in filter strings | DN injection (separate function) | ldap3.readthedocs.io |
| Jinja2 `select_autoescape` | HTML auto-escaping | `conda install jinja2` | XSS in HTML templates | SSTI (don't render user template source) | jinja.palletsprojects.com |

---

## References

- Python `subprocess` security considerations: `docs.python.org/3/library/subprocess.html#security-considerations`
- PEP 519 — Adding a file system path protocol: `peps.python.org/pep-0519/`
- Python `pathlib` docs: `docs.python.org/3/library/pathlib.html`
- Python `re` HOWTO: `docs.python.org/3/howto/regex.html`
- CWE-78 OS Command Injection: `cwe.mitre.org/data/definitions/78.html`
- CWE-89 SQL Injection: `cwe.mitre.org/data/definitions/89.html`
- CWE-22 Path Traversal: `cwe.mitre.org/data/definitions/22.html`
- CWE-94 Code Injection (SSTI): `cwe.mitre.org/data/definitions/94.html`
- CWE-90 LDAP Injection: `cwe.mitre.org/data/definitions/90.html`
- CWE-1333 Inefficient Regular Expression Complexity (ReDoS): `cwe.mitre.org/data/definitions/1333.html`
- OWASP Cheat Sheet — Command Injection Defense: `cheatsheetseries.owasp.org/cheatsheets/OS_Command_Injection_Defense_Cheat_Sheet.html`
- OWASP Cheat Sheet — SQL Injection Prevention: `cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html`
- OWASP Cheat Sheet — File Upload: `cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html`
- OWASP Cheat Sheet — Server-Side Template Injection: `cheatsheetseries.owasp.org/cheatsheets/Server_Side_Template_Injection_Cheat_Sheet.html`
- Trail of Bits, *Bug-finding with semgrep* (Python injection patterns): `blog.trailofbits.com`
- Real Python — *Working with subprocess*: `realpython.com/python-subprocess/`
- PortSwigger Web Security Academy — SSTI: `portswigger.net/web-security/server-side-template-injection`

---

## Connections

- **Back to Stage 0** — *Fail-safe defaults* (Saltzer 2): `shell=False` is the default, parameterized SQL is the default, `autoescape=True` is the default; the unsafe forms require explicit opt-in.
- **Back to 02b** — boundary parsing produces a typed value; injection prevention encodes that value safely when it leaves your code.
- **Forward to 02f** — `secrets.compare_digest` is constant-time; `==` on a token is a timing-side-channel injection in spirit.
- **Forward to 02h** — Bandit B602/B603/B604, Ruff S602/S603/S604, Semgrep `p/python` are the static guards for everything in this sub-file.
- **Forward to Stage 4** — OWASP API1:2023, A05:2025 (Injection), and OWASP API7:2023 (SSRF) all reuse this pattern.

---

## Self-check

1. Why does `shell=True` matter for security, even with sanitization?
2. What is the difference between value parameterization and identifier parameterization in SQL?
3. After `Path(...).resolve()`, why does `is_relative_to` still matter?
4. Why is `Template(user_string).render()` equivalent to RCE?
5. What three rules avoid catastrophic backtracking in a regex?
6. Why is `ast.literal_eval` safer than `eval`, and what are its limits?
7. Name two non-shell domains where the same injection pattern shows up.
8. Why is `shlex.quote` not the primary defense against shell injection?

<details>
<summary>Answers</summary>

1. With `shell=True`, the kernel-side argv split is replaced with a shell parse — the shell interprets metacharacters (`;`, `|`, `&&`, `$()`, backticks, redirects, glob expansion). Sanitization that misses one metacharacter on one shell variant is a CVE. `shell=False` removes the shell entirely.
2. Value parameterization (`?`, `%s`) protects values; identifier parameterization is generally not supported by DB drivers because table/column names are part of the SQL grammar. Identifiers must be whitelisted in code.
3. `resolve()` produces an absolute path but does not check containment. A user input of `../../etc/passwd` *does* resolve cleanly to `/etc/passwd`; `is_relative_to(base)` is what fails the check.
4. Jinja2's expression language can traverse Python attributes (`__class__`, `__mro__`, `__subclasses__`) to reach arbitrary classes including `subprocess.Popen`. A user who controls the template can call any function loaded in the process.
5. (a) Avoid nested quantifiers (`(a+)+`, `(a*)*`). (b) Anchor patterns with `^`/`$` or `\A`/`\Z`. (c) Bound the input length explicitly *before* matching.
6. `ast.literal_eval` parses with the AST and accepts only literal nodes (numbers, strings, tuples, lists, dicts, sets, booleans, None). It raises `ValueError` on any expression containing a call, attribute access, name, etc. Limitation: no expressions, no operators on names — purely data literals. Prefer JSON when you can.
7. LDAP filters; XPath; GraphQL; NoSQL queries (MongoDB `$where`); template engines; format strings; regex (when user-supplied); `eval`/`exec`. Pick any two.
8. `shlex.quote` is documented to not protect against `cmd.exe` on Windows, and quoting on POSIX shells has historical edge cases. Argv list with `shell=False` is structurally safe across platforms; `shlex.quote` is a fallback for the rare cases where you cannot use argv form.

</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** every interpreter your code talks to is a potential injection surface. The fix is always the same: the interpreter's parameterized API, with code structure fixed and data passed separately.
- **For future →** every project has its own `safe_shell`, and uses parameterized SQL exclusively, and has a `paths.safe_join(base, *parts)` helper. Once the helpers exist, the unsafe forms feel awkward.
- **Automate it →** Bandit (B602/B603/B604/B605/B608), Ruff `--select S`, and Semgrep `p/python` in pre-commit and CI. Pre-commit blocks any new `shell=True`. CI fails on any new `f"…WHERE {x}"`-style SQL string.
- **Utility improvement →** `conda-helpers/security/safe_shell.py` (this lab), `conda-helpers/security/safe_paths.py` (`safe_join` + `is_within`), and `conda-helpers/security/sql_helpers.py` (parameter-binding helpers + identifier whitelist) are the three durable artifacts. Cross-platform pure Python.
- **Watch out for →** "this command is short, I'll just use a string" — that's how every shell-injection CVE starts. Argv list, every time, no exceptions.
- **Post-mortem →** for every injection CVE you read this month, name the interpreter (shell, SQL, path, template, regex, LDAP) and the parameterized API that should have been used. The pattern is always the same; recognizing it builds reflex.

---

**Docs →** Store this sub-file at `docs/learning/security/02e-injection-prevention.md`. Cross-link from `02-stage1-defensive-python.md`.

---

**Next:** [`02f-cryptography.md`](./02f-cryptography.md) — Cryptography.
