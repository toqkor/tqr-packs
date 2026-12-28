# Usage and Examples

This guide provides concrete CLI, Python, MCP, and FastAPI recipes for auditing prose with `tqr-domain-eloquence`.

Running focused checks on each documentation section catches style drift early before final release gates execute.

## Recipe 1: Audit a Markdown File via CLI

Run the dynamically mounted `tqr eloquence` command with JSON output and strict exit behavior:

```bash
tqr eloquence audit --file README.md --json --strict
tqr eloquence ste100 --file docs/ONBOARDING_AND_QUICKSTART.md --mode procedural --json
```

When `--strict` activates, any failing file returns exit code `1` so CI scripts halt automatically.

## Recipe 2: Run Full Audit and QUIPU Sealing in Python

```python
from tqr_domain_eloquence.plugin import audit_eloquence, score_ste100_clarity

draft = (
    "Review every configuration key before deploying changes. "
    "Configuration checks reject invalid types immediately because strict schemas block drift."
)
audit = audit_eloquence(draft, mode="descriptive")
ste = score_ste100_clarity(draft, mode="procedural")
print(audit["score"], audit["quipu_receipt"]["knot_id"], ste["passed"])
```

If `audit["passed"]` returns `false`, inspect `audit["williams"]["passive_findings"]` and `audit["anti_slop"]["findings"]` for exact line numbers.

## Recipe 3: Invoke HTTP Audit Endpoints

Post JSON payloads to `<bind_host>:8010/api/v1/packs/eloquence/audit` or `/ste100`:

```json
{
  "text": "Validate all pack manifests before shipping public releases.",
  "mode": "procedural"
}
```

Inspect [examples/01_quickstart_demo.py](../examples/01_quickstart_demo.py) for a complete standalone script that performs zero host writes.
