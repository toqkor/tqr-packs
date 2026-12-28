# Reference and Troubleshooting (`battery-triad-protocols`)

This document specifies the QUIPU 2.1, QLOOM 2.0, and Pluggable ContextCodec Gateway contracts, MCP input schema, and troubleshooting steps for `battery-triad-protocols` (`v2.0.0`).

## Specification Contracts

### QUIPU Hash-Chain Record Layout

Each QUIPU receipt contains `receipt_id`, `subject`, `payload_sha256`, `prev_hash`, `columns`, and `record_hash`:

- `GENESIS_PREV_HASH` equals `64` lowercase hexadecimal zeros (`"0" * 64`).
- `record_hash` hashes `f"{prev_hash}|{canonical_json(columns)}"` via SHA-256.
- `verify_quipu_chain()` compares digests in constant time via `hmac.compare_digest()`.

### ContextCodec Header Grammar

A valid ContextCodec document starts with a header directive matching `^@ContextCodec\s+version=\d+\.\d+(?:\.\d+)?(?:\s+[A-Za-z0-9_.-]+=[A-Za-z0-9_.-]+)*$`, uses balanced delimiters, contains zero Unicode BiDi control characters, and formats symbolic rules as `P:Q:B(D,M)->E`.

### QLOOM Wave and Bernstein Invariants

For every pair of distinct tasks `(i, j)` scheduled in the same execution wave:

1. `write_set(i) ∩ write_set(j) = ∅` (`write_write` hazard)
2. `write_set(i) ∩ read_set(j) = ∅` (`write_read` hazard)
3. `read_set(i) ∩ write_set(j) = ∅` (`read_write` hazard)

Path normalization converts backslashes to POSIX slashes and treats parent directories (such as `src/`) as overlapping with descendant files (such as `src/app.py`).

## MCP Tool Schema (`battery_triad_check`)

```json
{
  "type": "object",
  "properties": {
    "quipu_records": { "type": "array", "items": { "type": "object" } },
    "codec_envelope": { "type": "string" },
    "qloom_tasks": { "type": "array", "items": { "type": "object" } }
  },
  "additionalProperties": false
}
```

### Configuration Keys

`battery-triad-protocols` requires zero runtime dependencies and zero environment variables. Package metadata lives in [pack.toml](../pack.toml) and [factory.yaml](../factory.yaml).

## Troubleshooting Matrix

| Symptom | Root Cause | Fix |
| :--- | :--- | :--- |
| `verify_quipu_chain` reports `prev_hash mismatch` | Record order changed or a preceding record changed after sealing | Re-seal from the first modified record using the previous `record_hash` |
| `validate_context_codec_envelope` reports `missing_ContextCodec_header` | First non-empty line lacks `@ContextCodec version=<x.y>` | Add `@codec id=generic-cnl version=1.0` on line 1 before symbolic atoms |
| `validate_context_codec_envelope` rejects an atom line | Spaces or missing `:B(D,M)->E` structure broke atom parsing | Write canonical `Predicate:Qualifier:B(Domain,Mode)->Effect` syntax |
| `verify_qloom_weave` reports a cycle error | Two or more tasks form a circular `depends_on` graph | Break the cycle into an explicit DAG or merge tightly coupled nodes |
| `verify_qloom_weave` flags a `write_write` conflict | Concurrent tasks claim overlapping directories or files in one wave | Add a `depends_on` edge between the tasks or split their write sets cleanly |
