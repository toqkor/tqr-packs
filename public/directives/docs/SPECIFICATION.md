# Normative Specification

This specification defines the `control-directives-v1` typed wire grammar, the `240`-entry uppercase directive lexicon, the `80`-entry bidirectional phrasebook, and all `harness-pack/v1.1` hooks for `tqr-domain-directives`.

## 1. Lexical Invariants

Every canonical token in `DIRECTIVE_LEXICON` obeys three rules:

1. **Uppercase ASCII Grammar:** `^[A-Z][A-Z0-9]*(?:_[A-Z0-9]+){0,2}$`.
2. **Single-Word Dominance:** At least `85%` of entries are single words (`218 / 240 = 90.83%`). Multi-word compounds appear only where atomic disambiguation requires them (`DRY_RUN`, `WAIT_HUMAN`, `ONE_WAY_DOOR`, `TWO_WAY_DOOR`, `CACHE_HIT`, `SYNTAX_ERR`).
3. **Closed FSM Reply Graph:** Every reply token referenced in `DirectiveSpec.replies` must exist in `DIRECTIVE_REGISTRY`.

## 2. Twelve Orthogonal Categories (`240` Directives)

| Category | Count | Representative Tokens |
| :--- | :-: | :--- |
| `execution` | 14 | `EXEC`, `RUN`, `BUILD`, `COMPILE`, `TEST`, `LINT`, `TYPECHECK`, `FUZZ` |
| `filesystem` | 16 | `READ`, `WRITE`, `EDIT`, `PATCH`, `DELETE`, `LINK`, `CHMOD`, `TRUNCATE` |
| `search_data` | 21 | `FIND`, `GREP`, `SCAN`, `QUERY`, `SEARCH`, `LOOKUP`, `SPILL`, `SLICE` |
| `verification` | 21 | `VERIFY`, `VALIDATE`, `AUDIT`, `CHECK`, `SCREEN`, `DOCTOR`, `SEAL`, `ADJUDICATE` |
| `codec_transform` | 15 | `ENCODE`, `DECODE`, `TRANSDUCE`, `NORMALIZE`, `CONVERGE`, `REDACT`, `ROUTE` |
| `lifecycle_ops` | 24 | `INIT`, `PLAN`, `STAGE`, `APPLY`, `COMMIT`, `SYNC`, `ADAPT`, `HEAL`, `ROLLBACK` |
| `orchestration` | 28 | `SPAWN`, `FORK`, `DISPATCH`, `AWAIT`, `KILL`, `RETRY`, `HANDOFF`, `ESCALATE` |
| `verdicts` | 19 | `OK`, `ACK`, `NACK`, `PASS`, `FAIL`, `ALLOW`, `DENY`, `BLOCK`, `VETO`, `RECEIPT` |
| `states` | 36 | `DONE`, `READY`, `RUNNING`, `WAITING`, `VERIFIED`, `CLEAN`, `DRIFT`, `HEALED` |
| `gates_safety` | 12 | `QUARANTINE`, `ANDON`, `HALT`, `ABORT`, `WAIT_HUMAN`, `ONE_WAY_DOOR`, `BUDGET_CAP` |
| `faults` | 16 | `ERR`, `FATAL`, `TIMEOUT`, `CONFLICT`, `COLLISION`, `MISSING`, `SYNTAX_ERR`, `LEAK_ERR` |
| `wire_modifiers` | 18 | `PING`, `PONG`, `NOOP`, `BEGIN`, `END`, `EOF`, `DRY_RUN`, `STRICT`, `ATOMIC` |

## 3. Collision-Proof Wire Grammar (`@@TOKEN`)

- Optional document header: `@codec id=control-directives-v1 version=1.0`
- Frame line grammar (anchored at column zero): `@@<TOKEN>(?: <key>=<value>)*`
- Ordinary log lines lacking a leading `@@` are skipped cleanly by `extract_stream_frames()`, eliminating in-band collisions in mixed `stdout`/`stderr`.
- Values containing spaces use JSON double-quoted ASCII strings (`query="two words"`). Control bytes (`\x00-\x1f`) and parent path traversals (`..`) fail closed.

## 4. Eleven Strict Scalar Types

`STR`, `INT`, `FLOAT`, `BOOL`, `PATH`, `HEX_HASH` (8..64 lowercase hex), `EXIT_CODE` (`-128..255`), `DURATION_MS` (`>= 0`), `RATIO` (`[0.0, 1.0]`), `DIRECTIVE_REF` (known token in `DIRECTIVE_REGISTRY`), and `ENUM`.

## 5. Content-Addressed Spill and Slice Pattern

`spill_output_to_frame()` replaces multi-hundred-line terminal logs with a 1-line typed verdict plus `@@SPILL target=<t> sha256=<12hex> lines=<n> chars=<m>`. Callers inspect exact failure windows on demand via `@@SLICE sha256=<12hex> start=<a> end=<b>` (`slice_spilled_output()`).

## 6. Normalization Idempotence and Verification

`normalize_directive_text(text)` enforces fixed-point convergence `P(P(x)) == P(x)`. `verify_dialogue()` validates syntax, typed slots, and FSM reply edges, returning a deterministic SHA-256 `receipt_sha256`.

## 7. `HarnessPackSpec` Hook Contracts

- `register_cli_commands`: `["directives"]`
- `register_mcp_tools`: `directives_lookup`, `directives_transduce`, `directives_phrasebook`
- `register_context_codecs`: `control-directives-v1` (`.dirc`)
- `register_fastapi_routers`: `/api/v1/packs/directives/{status,lexicon,phrasebook,transduce,verify}`
- `register_workbench_views`: `pack-directives` (`#view=pack-directives`)
- `register_palace_wings`: wing `directives` with 6 `palace.tunnels/2.0` tunnels
- `register_command_advisor`, `register_host_assets`, `register_factory_lines`, `register_workflows`
