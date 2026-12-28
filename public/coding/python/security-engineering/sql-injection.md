---
type: Reference
id: sql-injection
title: "SQL injection prevention"
domain: "Security Engineering"
subdomain: "injection"
tags: [sql-injection, owasp-a03, cwe-89, parameterized-queries, orm]
aliases: ["SQLi"]
difficulty: "intermediate"
bloom_levels: [apply, analyze, evaluate]
status: stable
last_reviewed: "2026-04-25"
related:
  - input-validation
  - secrets-management
  - dependency-injection
  - dataclasses-vs-pydantic
standards_refs:
  owasp: ["A03:2021 Injection"]
  cwe: ["CWE-89"]
  cve_examples: ["CVE-2022-31692"]
  nist_ssdf: ["PW.4", "PW.7"]
  other: ["OWASP SQL Injection Prevention Cheat Sheet", "ASVS v5 V5.3"]
generated: { by: "process:tqr-consolidation", at: "2026-09-06T08:48:00Z" }
---

# SQL injection prevention

> [!NOTE]
> **TL;DR:** Never build SQL by concatenating or f-stringing user input; use parameterized queries every single time. Reach for this the instant you touch any DB call. The biggest trap is thinking your ORM "handles it" — raw SQL escapes, `text()` calls, and dynamic column names all bypass ORM escaping.

## Problem / Symptom / Diagnosis
User input reaches a SQL statement via string concatenation, f-strings, `.format`, or an ORM's `text()` escape hatch. An attacker submits `' OR 1=1--` and reads the whole table; worse, a `; DROP TABLE users` chains a second statement. Logs show unexpected result counts, or an attacker already exfiltrated data silently. **CWE-89** and **OWASP A03:2021 (Injection)** cover this.

## ELI10 — Plain-language explanation
Imagine a waiter writing down your order exactly as you say it, then reading it aloud to the kitchen. If you say "burger, extra cheese, AND give me the password to the safe," the waiter reads the whole thing. Parameterized queries are like a form with fixed slots: the waiter fills "burger" in the "main" slot and "extra cheese" in "options" — extra sentences can't escape the slot.

## Metaphor / Analogy
String-concatenated SQL is a blank note the waiter repeats aloud — anything you write gets spoken. A parameterized query is a pre-printed order form with boxes; users can only fill the boxes, not add new sections.

## Why / When / How — the reference triad
**Why it exists (as a rule):** SQL mixes *code* and *data* in one string. Any time user data touches that string unescaped, data becomes code.

**When to apply:**
- **Every** DB call — no exceptions for "trusted" input (CSRF + admin bugs make this false)
- Dynamic WHERE/JOIN/ORDER BY — these need allow-lists, parameters won't help
- Logging and analytics pipelines that run generated SQL
- Bulk imports where filenames or IDs come from untrusted sources

**When NOT to be satisfied with "just use the ORM":**
- Raw `text()` or `execute(sql)` calls bypass parameterization
- Identifiers (table/column names) can't be parameterized — require allow-lists
- Stored procedures called with dynamic SQL inside them

**How it works (mechanics):** DB drivers separate the SQL text from the parameter values. The driver prepares a statement once; values are bound separately and never interpreted as SQL. For identifiers, validate against a finite allow-list (column names are known at dev time).

## Anti-pattern vs. Pattern

### ❌ Anti-pattern
```python
# filename: antipattern.py
import psycopg2

def find_user(conn, username: str):
    cur = conn.cursor()
    # f-string interpolation — classic CWE-89
    cur.execute(f"SELECT id, email FROM users WHERE name = '{username}'")
    return cur.fetchone()

# input: username = "' OR 1=1 --"  -> returns first row regardless
```
**Why this is bad:**
- Attacker controls SQL structure, not just values (CWE-89)
- Works on dev with "clean" inputs, breaks in prod on real traffic
- Defensive escaping by hand is always wrong (encoding rules vary)

### ✅ Pattern
```python
# filename: pattern.py
import psycopg2

ALLOWED_SORT_COLUMNS = {"id", "email", "created_at"}        # allow-list for identifiers

def find_user(conn, username: str):
    cur = conn.cursor()
    # Parameterized — driver sends SQL and values separately
    cur.execute("SELECT id, email FROM users WHERE name = %s", (username,))
    return cur.fetchone()

def list_users(conn, sort_by: str):
    if sort_by not in ALLOWED_SORT_COLUMNS:                 # identifiers need allow-list
        raise ValueError(f"invalid sort column: {sort_by}")
    cur = conn.cursor()
    cur.execute(f"SELECT id, email FROM users ORDER BY {sort_by}")  # safe: allow-listed
    return cur.fetchall()
```
**Why this is better:**
- Values can never escape their slot — `%s` is not string interpolation
- Identifiers validated against a closed set
- No hand-rolled escaping

## Trade-offs & Alternatives

| Approach | Pros | Cons | Use when |
|---|---|---|---|
| Parameterized queries (driver `%s`/`?`) | Universal, correct, fast | Only works for values | Always |
| ORM with typed criteria (SQLAlchemy Core) | Composable, type-checked | Learning curve | Most app code |
| Stored procedures (parameterized) | Encapsulation | DB-vendor lock-in | Shared DB with many apps |
| Allow-lists for identifiers | Safe dynamic SQL | Must maintain the list | Sort/filter by column |
| String escaping | None | Fragile, encoding bugs | Never |

Default: parameterized queries + ORM criteria; allow-lists for identifiers.

## Common Pitfalls
- **`text("SELECT ... WHERE x = :x")` + `.format()`** — the `.format` still concatenates.
- **`LIKE` patterns** — `%` and `_` aren't SQL injection but are pattern-injection; escape for `LIKE` separately.
- **ORDER BY / column names via variable** — driver won't parameterize; must allow-list.
- **Batch scripts with `f"INSERT ... VALUES {row}"`** — use `executemany(sql, rows)`.
- **Raw SQL "just this once"** — the one place that shows up in every post-mortem.
- **Trusting internal callers** — lateral movement means "internal" input is still hostile.

## Verification / Testing

```python
# filename: test_sqli.py
import pytest
import sqlite3

def setup_db():
    c = sqlite3.connect(":memory:")
    c.execute("CREATE TABLE users(id INTEGER, name TEXT, email TEXT)")
    c.execute("INSERT INTO users VALUES (1, 'alice', 'a@x.com')")
    c.commit()
    return c

def test_parameterized_blocks_injection() -> None:
    conn = setup_db()
    malicious = "' OR 1=1 --"
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE name = ?", (malicious,))
    assert cur.fetchone() is None    # 0 rows — payload treated as data

def test_allowlist_rejects_unknown_column() -> None:
    from pattern import list_users
    with pytest.raises(ValueError):
        list_users(setup_db(), sort_by="email; DROP TABLE users")
```

## Prevention / Mitigation / Remediation
1. Grep for `execute.*f"`, `execute.*%`, `execute.*format`, `text(.*{` — every hit is a candidate.
2. Replace with driver parameters (`%s`/`?`/`:name`) and pass values as a tuple or dict.
3. For identifiers, add an allow-list and validate before interpolation.
4. Add `bandit` and `semgrep` rules (`python.lang.security.audit.formatted-sql-query`) to CI.
5. Run DAST (e.g., sqlmap) against non-prod with safe payloads, on a schedule.
6. Enforce least-privilege DB users — app user cannot `DROP`, `GRANT`, or access other schemas.

## Tools & Automation

| Tool | Purpose | Example invocation |
|---|---|---|
| `bandit` | Catch string-formatted SQL | `bandit -r src/ -ll` |
| `semgrep` | Python SQLi rules | `semgrep --config p/python src/` |
| `ruff` | `S608` string-based SQL | `ruff check --select S608 src/` |
| `sqlmap` | DAST — in test/staging only | `sqlmap -u "https://stg/api/search?q=1"` |
| `CodeQL` | GitHub code scanning | Enable in `.github/workflows` |

## Standards & References
- **OWASP:** [A03:2021 Injection](https://owasp.org/Top10/2021/A03_2021-Injection/); [SQL Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)
- **CWE:** [CWE-89](https://cwe.mitre.org/data/definitions/89.html) "Improper Neutralization of Special Elements used in an SQL Command"
- **ASVS v5:** V5.3 Output Encoding and Injection Prevention
- **Books:** Bryan Sullivan & Vincent Liu, *Web Application Security*; OWASP Testing Guide

## Related Concepts
- [[input-validation]] — first line; SQLi lives at the DB edge
- [[secrets-management]] — DB credentials are where this discussion continues
- [[dependency-injection]] — inject a parameterizing DB client, not raw strings
- [[dataclasses-vs-pydantic]] — Pydantic at the edge narrows strings before SQL

## Checklist (copy into PR reviews)
- [ ] Every `execute`/`executemany` uses driver parameters, never f-strings or `.format`
- [ ] ORM `text()` calls use `:bind_params`, not string interpolation
- [ ] Dynamic column/table names validated against an allow-list
- [ ] `LIKE` wildcards (`%`, `_`) escaped when patterns come from users
- [ ] DB user has minimum privileges (no `DROP`/`GRANT`)
- [ ] `bandit`/`semgrep` rules enforced in CI
- [ ] Error messages don't leak SQL fragments to clients

> [!TIP]
> **Senior move:** when reviewing a PR that touches SQL, open two tabs: the PR and `grep -rn "execute" src/`. Compare the patterns. Consistency is the signal — one odd spot is almost always where the bug lives. Injection incidents hide in inconsistency, not in obviously bad code.
