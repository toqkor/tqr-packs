# Normative Specification

This specification defines the deterministic stage taxonomy, metadata invariants, SHA-256 Merkle ledger algorithm, and hook contracts for `tqr-domain-artifacts`.

## 1. SDD Lifecycle Stage Taxonomy

`infer_artifact_stage(rel_path)` maps relative file paths deterministically by filename match:

| Stage | Canonical Filename Hints | Required by Default |
| :--- | :--- | :-: |
| `spec` | `spec.md`, `specification.md`, `requirements.md` | Yes |
| `plan` | `plan.md`, `implementation_plan.md`, `design.md` | Yes |
| `tasks` | `tasks.md`, `task.md`, `checklist.md` | Yes |
| `walkthrough` | `walkthrough.md`, `summary.md` | Optional |
| `verification` | `verification.md`, `evidence.md`, `receipt.json` | Optional |
| `adr` | Files containing `adr` or `decision` | Optional |
| `handoff` | `handoff.md`, `context.md` | Optional |
| `other` | Any unclassified UTF-8 file | Optional |

## 2. Frontmatter and Provenance Rules

When an artifact begins with `---` YAML frontmatter, `validate_artifact_bundle()` enforces four normative rules:

1. **Valid Status:** `status` MUST belong to `{"draft", "review", "stable", "deprecated"}`.
2. **ISO Stale Date:** `stale_after`, when present, MUST match `YYYY-MM-DD`.
3. **Named Generator:** `generated.by` MUST hold a non-empty string actor identifier.
4. **Author Separation (`author != verifier`):** No entry inside `verified` may match `generated.by` (case-insensitive comparison). Self-verification causes immediate validation failure (`valid = false`).

## 3. Deterministic SHA-256 Merkle Ledger

`build_artifact_ledger()` sorts every relative POSIX path lexically, hashes each UTF-8 file payload (`sha256`), and builds leaf tokens `"<rel_path>:<sha256>"`. `compute_merkle_root()` matches `tqr-core` bit-for-bit (`tqr.sdk.canonical_merkle_root`): each non-hex leaf is hashed with SHA-256 (64-character lowercase hex digests are preserved directly) and sibling pairs are folded bottom-up via `sha256((left + right).encode("ascii"))`, duplicating the final odd node when a level has odd length. An empty sequence returns `sha256(b"")`.

## 4. `HarnessPackSpec` Hook Contracts

`ArtifactsPackPlugin` implements seven `@hookimpl` contracts:

- `register_mcp_tools()` -> `[artifacts_inspect]`
- `register_fastapi_routers()` -> `[("artifacts", router)]` exposing `GET /status` and `POST /validate`
- `register_workbench_views()` -> `id = "pack-artifacts"`, `route = "#view=pack-artifacts"`, `endpoint = "/api/v1/packs/artifacts/status"`
- `register_palace_wings()` -> `id = "artifacts"`, `tunnels = ["okf", "software_factory"]`
- `register_host_assets()` -> bounded asset inventory (`<= 8000` chars per file)
- `register_factory_lines()` -> `artifacts-line` referencing `factory.yaml`
- `register_workflows()` -> `artifacts_flow` referencing `workflows/artifacts_flow.yaml`
