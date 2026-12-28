---
type: Rule
title: Genesis SDK Clean-Room Scaffolding Rule
description: Enforce CLEAN-002/CLEAN-003 naming boundaries, private quarantine locks, and zero-mutation scaffolding previews for harness-pack/v1.1 manifests.
trigger: model_decision
globs: "**/pack.toml, **/pyproject.toml, **/factory.yaml, **/genesis/**/*"
status: draft
tags: [rule, battery, genesis, sdk, conformance]
generated: { by: "agent:w10-batteries-12-unify", at: "2026-12-25T10:50:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: `battery-genesis-sdk` Clean-Room Scaffolding Invariants

Apply these rules whenever you scaffold or audit a `harness-pack/v1.1` manifest.

1. **Enforce CLEAN-002 and CLEAN-003:** Never name pack Python modules `harness_pack_*` or `tqr_pack_*`, and never declare dependencies starting with `harness-pack-` or `tqr-pack-`.
2. **Lock Private Quarantine:** Force `private_quarantined = true` and `allow_public_release = false` whenever `tier = "private"`.
3. **Preview Before Disk Writes:** Generate in-memory scaffold previews first so operators verify file paths before creating directories.
4. **Validate Hook Ceilings:** Keep `max_hook_chars` between `1` and `8000` in every manifest and host asset.
5. **Isolate Pack Genomes:** Emit federated `genesis/` bundles inside each pack repository so the public core genome stays domain-free.
6. **Reserve Core CLI & MCP Namespaces:** Never register top-level `subparsers.add_parser(name)` colliding with `tqr.cli.main.CORE_COMMANDS` (`76` reserved root commands including `commands`, `fleet`, `enterprise`, `workflow`, `palace`, `vault`, `search`, `skill`); assert `set(registered).isdisjoint(CORE_COMMANDS)` or test against `build_parser()` rather than an empty `ArgumentParser` alone.
7. **Compile Pack Genome Last:** Run `compile_genome.py --compile-pack <pack_dir>` as the final pre-commit step after all `pyproject.toml`, `pack.toml`, `PUBLISH_ALLOWLIST.toml`, and `tests/` edits so `genesis/pack_genome.json` SHA-256 digests never drift.
8. **Keep Core Zero-Plugin-Knowledge & Public Files Clean-Room:** Never hardcode plugin names or plugin-owned binary extensions (such as fonts) in `tqr-core`; register them via `register_audit_extensions()`, `[allowlist.extensions]`, and external `catalog.toml`, keep security scanner character sets in `\uXXXX` ASCII escapes, and avoid private-fleet brand names even in comments or analogies.
9. **Keep FastAPI OAS 3.1 & AST Hooks Safe:** Never pair `from __future__ import annotations` with function-local FastAPI `Request`/`Response` imports (hoist optional imports or annotate `-> Any` with `response_model=None`), and scope AST CLI inspections strictly to root `subparsers` aliases rather than nested subcommand parsers.
