"""Self-contained harness-pack/v1.1 plugin for typed single-word control directives."""

from __future__ import annotations

import argparse
import json
from collections.abc import Callable, Mapping
from typing import Any, TypeVar, cast

from tqr_domain_directives.lexicon import (
    DIRECTIVE_LEXICON,
    audit_lexicon_integrity,
    lexicon_stats,
    list_directives,
    lookup_directive,
)
from tqr_domain_directives.phrasebook import (
    CODEC_ID,
    CODEC_VERSION,
    DIRECTIVE_PHRASEBOOK,
    PHRASEBOOK_SCENARIOS,
    decode_frame,
    encode_frame,
    extract_stream_frames,
    normalize_directive_text,
    render_prompt_reference,
    search_phrasebook,
    slice_spilled_output,
    spill_output_to_frame,
    transduce_prose,
    verify_dialogue,
)
from tqr_domain_directives.verbwire import (
    VerbWireCasStore,
    run_verbwire_command,
)

_DEFAULT_CAS_STORE = VerbWireCasStore()

PACK_NAME = "directives"
PACK_SLUG = "directives"
PACK_VERSION = "2.5.0"
PACK_PROTOCOL = "harness-pack/v1.1"
MAX_HOOK_CHARS = 8000
_IMPL_ATTR = "_harness_pack_v1_impl"

_F = TypeVar("_F", bound=Callable[..., Any])

_HOOKIMPL_MARKER: Any = None
try:
    from tqr.sdk import hookimpl as _sdk_hookimpl

    _HOOKIMPL_MARKER = _sdk_hookimpl
except ImportError:
    try:
        import pluggy as _pluggy

        _HOOKIMPL_MARKER = _pluggy.HookimplMarker("harness_pack_v1")
    except ImportError:
        _HOOKIMPL_MARKER = None


def hookimpl(fn: _F) -> _F:
    """Attach harness_pack_v1 pluggy hookimpl metadata with pure-stdlib fallback."""
    if _HOOKIMPL_MARKER is not None:
        return cast(_F, _HOOKIMPL_MARKER(fn))
    setattr(fn, _IMPL_ATTR, {})
    return fn


DIRECTIVES_PALACE_TUNNELS: tuple[dict[str, Any], ...] = (
    {
        "id": "tunnel_directives_commands_wire_verbs",
        "domain_a": "directives",
        "domain_b": "commands",
        "type": "operational_bridge",
        "hall": "methodological",
        "weight": 0.94,
        "bidirectional": True,
        "corpus_lending": ["commands"],
        "boundary_object": "Typed Single-Word Control Verbs <-> Prefix-Matchable CLI Atlas",
        "node_a": "domains/directives/ccm/README.md",
        "node_b": "domains/commands/ccm/README.md",
        "description": "Maps typed uppercase imperative directives to curated prefix-matchable CLI commands.",
        "schema_version": "palace.tunnels/2.0",
    },
    {
        "id": "tunnel_directives_coding_wire_types",
        "domain_a": "directives",
        "domain_b": "coding",
        "type": "formal_isomorphism",
        "hall": "formal_isomorphism",
        "weight": 0.90,
        "bidirectional": True,
        "corpus_lending": ["coding"],
        "boundary_object": "11 Scalar Wire Types <-> Defensive Python/Rust Boundary Parsing",
        "node_a": "domains/directives/ccm/README.md",
        "node_b": "domains/coding/ccm/README.md",
        "description": "Aligns typed directive frame decoding with strict boundary parsing invariants.",
        "schema_version": "palace.tunnels/2.0",
    },
    {
        "id": "tunnel_directives_linguistics_cnl_compression",
        "domain_a": "directives",
        "domain_b": "linguistics",
        "type": "peer_association",
        "hall": "formal_isomorphism",
        "weight": 0.92,
        "bidirectional": True,
        "corpus_lending": ["linguistics"],
        "boundary_object": "Single-Word Imperative Lexicon <-> CNL Active Voice & P^2 = P Convergence",
        "node_a": "domains/directives/ccm/README.md",
        "node_b": "domains/linguistics/ccm/README.md",
        "description": "Connects controlled natural language clarity with single-word uppercase control frames.",
        "schema_version": "palace.tunnels/2.0",
    },
    {
        "id": "tunnel_directives_okf_context_budget",
        "domain_a": "directives",
        "domain_b": "okf",
        "type": "operational_bridge",
        "hall": "mnemonic_index",
        "weight": 0.91,
        "bidirectional": True,
        "corpus_lending": ["okf"],
        "boundary_object": "Token-Minimal @@TOKEN Wire Frames <-> OKF Progressive Disclosure Cascade",
        "node_a": "domains/directives/ccm/README.md",
        "node_b": "domains/okf/ccm/README.md",
        "description": "Minimizes inter-step token overhead across L0-L3 context cascades.",
        "schema_version": "palace.tunnels/2.0",
    },
    {
        "id": "tunnel_directives_software_factory_conveyor",
        "domain_a": "directives",
        "domain_b": "software_factory",
        "type": "governance_gate",
        "hall": "verification_gate",
        "weight": 0.89,
        "bidirectional": True,
        "corpus_lending": ["software_factory"],
        "boundary_object": "ANDON / QUARANTINE / PASS Wire Verdicts <-> ofs/v1 Conveyor Stages",
        "node_a": "domains/directives/ccm/README.md",
        "node_b": "domains/software_factory/ccm/README.md",
        "description": "Standardizes conveyor stage signals and fail-closed egress verdicts.",
        "schema_version": "palace.tunnels/2.0",
    },
    {
        "id": "tunnel_directives_evals_verification_receipts",
        "domain_a": "directives",
        "domain_b": "evals_governance",
        "type": "governance_gate",
        "hall": "evidentiary",
        "weight": 0.88,
        "bidirectional": True,
        "corpus_lending": ["evals_governance"],
        "boundary_object": "VERIFIED / VETO / RECEIPT Wire Frames <-> Author != Verifier Holdout Gates",
        "node_a": "domains/directives/ccm/README.md",
        "node_b": "domains/evals_governance/ccm/README.md",
        "description": "Binds independent verifier outcomes to typed SHA-256 receipt directives.",
        "schema_version": "palace.tunnels/2.0",
    },
)

DIRECTIVES_COMMAND_ADVISOR: tuple[dict[str, Any], ...] = (
    {
        "id": "tqr-directives-stats",
        "pack": PACK_NAME,
        "category": "directives",
        "command": "tqr directives stats --json",
        "summary": "Inspect directive lexicon counts, single-word ratio, and integrity receipt.",
        "prefix_matchable": True,
        "read_only": True,
        "tags": ["directives", "lexicon", "stats"],
    },
    {
        "id": "tqr-directives-lookup",
        "pack": PACK_NAME,
        "category": "directives",
        "command": "tqr directives lookup --query VERIFY --json",
        "summary": "Look up canonical uppercase control directive schema and valid replies.",
        "prefix_matchable": True,
        "read_only": True,
        "tags": ["directives", "lookup", "opcodes"],
    },
    {
        "id": "tqr-directives-phrasebook",
        "pack": PACK_NAME,
        "category": "directives",
        "command": "tqr directives phrasebook --scenario drift_and_heal --json",
        "summary": "Query bidirectional prose-to-directive phrasebook idioms by scenario.",
        "prefix_matchable": True,
        "read_only": True,
        "tags": ["directives", "phrasebook", "compression"],
    },
    {
        "id": "tqr-directives-prompt",
        "pack": PACK_NAME,
        "category": "directives",
        "command": "tqr directives prompt --max-chars 3200",
        "summary": "Emit compact bounded Control Directives Reference block for LLM prompts.",
        "prefix_matchable": True,
        "read_only": True,
        "tags": ["directives", "prompt", "llm"],
    },
)


def _handle_directives_lookup(arguments: Mapping[str, Any]) -> dict[str, Any]:
    action = str(arguments.get("action") or "lookup").strip().lower()
    if action == "stats":
        return lexicon_stats()
    if action == "list":
        entries = list_directives(
            category=str(arguments["category"]) if arguments.get("category") else None,
            kind=str(arguments["kind"]) if arguments.get("kind") else None,
            direction=str(arguments["direction"]) if arguments.get("direction") else None,
            single_word_only=bool(arguments.get("single_word_only", False)),
        )
        limit = max(1, min(250, int(arguments.get("limit", 50))))
        return {"count": len(entries[:limit]), "total": len(entries), "entries": entries[:limit]}
    if action == "audit":
        return audit_lexicon_integrity()
    return lookup_directive(
        str(arguments.get("query") or ""),
        category=str(arguments["category"]) if arguments.get("category") else None,
        kind=str(arguments["kind"]) if arguments.get("kind") else None,
        direction=str(arguments["direction"]) if arguments.get("direction") else None,
        single_word_only=bool(arguments.get("single_word_only", False)),
        limit=int(arguments.get("limit", 25)),
    )


def _handle_directives_transduce(arguments: Mapping[str, Any]) -> dict[str, Any]:
    action = str(arguments.get("action") or "transduce").strip().lower()
    strict = bool(arguments.get("strict", True))
    if action == "encode":
        token = str(arguments.get("token") or "").strip()
        raw_params = arguments.get("params")
        params_map = dict(raw_params) if isinstance(raw_params, Mapping) else {}
        frame = encode_frame(token, params_map, validate=strict)
        return {"ok": True, "frame": frame}
    if action == "decode":
        return decode_frame(str(arguments.get("text") or ""), validate=strict)
    if action == "extract_stream":
        return extract_stream_frames(str(arguments.get("text") or ""), validate=strict)
    if action == "verify":
        return verify_dialogue(str(arguments.get("text") or ""))
    if action == "normalize":
        normalized = normalize_directive_text(str(arguments.get("text") or ""))
        idempotent = normalize_directive_text(normalized) == normalized
        return {"ok": True, "idempotent": idempotent, "normalized": normalized}
    if action == "spill":
        return spill_output_to_frame(
            str(arguments.get("text") or ""),
            verdict_token=str(arguments.get("token") or "OK"),
            target=str(arguments.get("target") or "output"),
            exit_code=int(arguments.get("exit_code", 0)),
        )
    if action == "slice":
        return slice_spilled_output(
            str(arguments.get("text") or ""),
            start_line=int(arguments.get("start", 1)),
            end_line=int(arguments.get("end", 25)),
        )
    if action == "prompt_block":
        max_chars = int(arguments.get("max_chars", 3600))
        block = render_prompt_reference(max_chars=max_chars)
        return {"ok": True, "chars": len(block), "prompt_block": block}
    return transduce_prose(
        str(arguments.get("text") or ""),
        direction=str(arguments["direction"]) if arguments.get("direction") else None,
    )


def _handle_directives_phrasebook(arguments: Mapping[str, Any]) -> dict[str, Any]:
    return search_phrasebook(
        str(arguments.get("query") or ""),
        scenario=str(arguments["scenario"]) if arguments.get("scenario") else None,
        direction=str(arguments["direction"]) if arguments.get("direction") else None,
        limit=int(arguments.get("limit", 15)),
    )


def _resolve_cas_store(cas_dir: Any) -> VerbWireCasStore:
    if isinstance(cas_dir, str) and cas_dir.strip():
        return VerbWireCasStore(cas_dir.strip())
    return _DEFAULT_CAS_STORE


def _handle_directives_verbwire(arguments: Mapping[str, Any]) -> dict[str, Any]:
    action = str(arguments.get("action") or "status").strip().lower()
    store = _resolve_cas_store(arguments.get("cas_dir"))
    if action == "status":
        return store.status()
    if action == "spill":
        return store.spill(
            str(arguments.get("text") or ""),
            verdict_token=str(arguments.get("token") or "OK"),
            target=str(arguments.get("target") or "stdio"),
            exit_code=int(arguments.get("exit_code", 0)),
            duration_ms=int(arguments.get("duration_ms", 0)),
            max_inline_lines=int(arguments.get("max_inline_lines", 12)),
        )
    if action == "slice":
        return store.slice(
            str(arguments.get("sha256") or ""),
            start=int(arguments.get("start", 1)),
            end=int(arguments.get("end", 40)),
        )
    if action == "run":
        raw_argv = arguments.get("argv")
        argv = [str(item) for item in raw_argv] if isinstance(raw_argv, list) else []
        res = run_verbwire_command(
            argv,
            cas_store=store,
            timeout_sec=float(arguments.get("timeout_sec", 30.0)),
            max_inline_lines=int(arguments.get("max_inline_lines", 12)),
        )
        return res.to_dict()
    raise ValueError(f"Unsupported VerbWire action: {action!r}")


def _codec_encode(payload: Any) -> str:
    if isinstance(payload, Mapping) and "token" in payload:
        params = payload.get("params")
        return encode_frame(
            str(payload["token"]),
            params if isinstance(params, Mapping) else None,
            validate=True,
        )
    return str(transduce_prose(str(payload))["wire_text"])


def _codec_decode(text: str) -> dict[str, Any]:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip().startswith("@@")]
    if len(lines) == 1:
        return decode_frame(lines[0], validate=True)
    return extract_stream_frames(text, validate=True)


def _codec_verify(text: str) -> dict[str, Any]:
    return verify_dialogue(text)


def _codec_normalize(text: str) -> str:
    return normalize_directive_text(text)


def _cmd_directives_cli(args: argparse.Namespace) -> int:
    action = getattr(args, "directives_action", None) or "stats"
    as_json = bool(getattr(args, "json", False))

    if action == "lookup":
        result = lookup_directive(
            str(getattr(args, "query", "") or ""),
            category=getattr(args, "category", None),
            kind=getattr(args, "kind", None),
            direction=getattr(args, "direction", None),
            single_word_only=bool(getattr(args, "single_word_only", False)),
            limit=int(getattr(args, "limit", 25)),
        )
    elif action == "list":
        entries = list_directives(
            category=getattr(args, "category", None),
            kind=getattr(args, "kind", None),
            direction=getattr(args, "direction", None),
            single_word_only=bool(getattr(args, "single_word_only", False)),
        )
        result = {"count": len(entries), "entries": entries}
    elif action == "encode":
        raw_params = getattr(args, "params", None)
        params_dict = json.loads(raw_params) if raw_params else {}
        frame = encode_frame(str(getattr(args, "token", "OK")), params_dict, validate=True)
        result = {"ok": True, "frame": frame}
    elif action == "decode":
        result = decode_frame(str(getattr(args, "text", "")), validate=True)
    elif action == "transduce":
        result = transduce_prose(str(getattr(args, "text", "")))
    elif action == "phrasebook":
        result = search_phrasebook(
            str(getattr(args, "query", "") or ""),
            scenario=getattr(args, "scenario", None),
            direction=getattr(args, "direction", None),
            limit=int(getattr(args, "limit", 15)),
        )
    elif action == "verify":
        result = verify_dialogue(str(getattr(args, "text", "")))
    elif action == "prompt":
        block = render_prompt_reference(max_chars=int(getattr(args, "max_chars", 3600)))
        if as_json:
            print(json.dumps({"ok": True, "chars": len(block), "prompt_block": block}, indent=2, sort_keys=True))
        else:
            print(block)
        return 0
    elif action == "verbwire-run":
        raw_cmd = list(getattr(args, "cmd_args", []) or [])
        if raw_cmd and raw_cmd[0] == "--":
            raw_cmd = raw_cmd[1:]
        store = _resolve_cas_store(getattr(args, "cas_dir", None))
        result = run_verbwire_command(
            raw_cmd,
            cas_store=store,
            timeout_sec=float(getattr(args, "timeout_sec", 30.0)),
            max_inline_lines=int(getattr(args, "max_inline_lines", 12)),
        ).to_dict()
    elif action == "verbwire-spill":
        store = _resolve_cas_store(getattr(args, "cas_dir", None))
        result = store.spill(
            str(getattr(args, "text", "") or ""),
            verdict_token=str(getattr(args, "token", "OK") or "OK"),
            target=str(getattr(args, "target", "stdio") or "stdio"),
            exit_code=int(getattr(args, "exit_code", 0)),
        )
    elif action == "verbwire-slice":
        store = _resolve_cas_store(getattr(args, "cas_dir", None))
        result = store.slice(
            str(getattr(args, "sha256", "") or ""),
            start=int(getattr(args, "start", 1)),
            end=int(getattr(args, "end", 40)),
        )
    else:
        result = lexicon_stats()

    if as_json:
        print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=True))
    else:
        print(json.dumps(result, sort_keys=True, ensure_ascii=True))
    return 0


def _build_fastapi_router() -> Any | None:
    """Build the optional FastAPI APIRouter for /api/v1/packs/directives/*."""
    try:
        from fastapi import APIRouter, HTTPException
    except ImportError:  # pragma: no cover - optional server extra
        return None

    router = APIRouter()

    @router.get("/status")
    def pack_status() -> dict[str, Any]:
        stats = lexicon_stats()
        return {
            "status": "ok",
            "pack": PACK_NAME,
            "slug": PACK_SLUG,
            "version": PACK_VERSION,
            "protocol": PACK_PROTOCOL,
            "codec_id": CODEC_ID,
            "directives_count": stats["total_directives"],
            "single_word_ratio": stats["single_word_ratio"],
            "phrasebook_count": len(DIRECTIVE_PHRASEBOOK),
            "scenarios": list(PHRASEBOOK_SCENARIOS),
            "endpoints": [
                "/status",
                "/lexicon",
                "/phrasebook",
                "/transduce",
                "/verify",
                "/verbwire/spill",
                "/verbwire/slice",
            ],
        }

    @router.get("/lexicon")
    def pack_lexicon(
        query: str = "",
        category: str | None = None,
        direction: str | None = None,
        limit: int = 50,
    ) -> dict[str, Any]:
        return lookup_directive(query, category=category, direction=direction, limit=limit)

    @router.get("/phrasebook")
    def pack_phrasebook(
        query: str = "",
        scenario: str | None = None,
        direction: str | None = None,
        limit: int = 20,
    ) -> dict[str, Any]:
        return search_phrasebook(query, scenario=scenario, direction=direction, limit=limit)

    @router.post("/transduce")
    def pack_transduce(payload: dict[str, Any]) -> dict[str, Any]:
        try:
            return _handle_directives_transduce(payload)
        except (ValueError, TypeError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    @router.post("/verify")
    def pack_verify(payload: dict[str, Any]) -> dict[str, Any]:
        text = str(payload.get("text") or "")
        if not text.strip():
            raise HTTPException(status_code=422, detail="text must be non-empty.")
        return verify_dialogue(text)

    @router.post("/verbwire/spill")
    def pack_verbwire_spill(payload: dict[str, Any]) -> dict[str, Any]:
        try:
            return _DEFAULT_CAS_STORE.spill(
                str(payload.get("text") or ""),
                verdict_token=str(payload.get("token") or "OK"),
                target=str(payload.get("target") or "stdio"),
                exit_code=int(payload.get("exit_code", 0)),
                duration_ms=int(payload.get("duration_ms", 0)),
                max_inline_lines=int(payload.get("max_inline_lines", 12)),
            )
        except (ValueError, TypeError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    @router.post("/verbwire/slice")
    def pack_verbwire_slice(payload: dict[str, Any]) -> dict[str, Any]:
        try:
            return _DEFAULT_CAS_STORE.slice(
                str(payload.get("sha256") or ""),
                start=int(payload.get("start", 1)),
                end=int(payload.get("end", 40)),
            )
        except (ValueError, TypeError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    return router


class DirectivesPackPlugin:
    """HarnessPack v1.1 plugin for typed single-word control directives and phrasebook."""

    name = PACK_NAME
    version = PACK_VERSION
    tier = "public"
    pack_protocol = PACK_PROTOCOL
    private_quarantined = False
    allow_public_release = True

    @hookimpl
    def register_cli_commands(self, subparsers: Any) -> list[str]:
        """Attach the `directives` CLI subcommand tree onto the root parser."""
        p_dir = subparsers.add_parser(
            "directives",
            help="Query typed uppercase control directives, phrasebook, and wire codec.",
        )
        p_dir.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_dir.set_defaults(func=_cmd_directives_cli)
        dir_sub = p_dir.add_subparsers(dest="directives_action")

        p_stats = dir_sub.add_parser("stats", help="Show directive lexicon statistics.")
        p_stats.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_stats.set_defaults(func=_cmd_directives_cli)

        p_look = dir_sub.add_parser("lookup", help="Look up directive tokens or aliases.")
        p_look.add_argument("--query", type=str, default="")
        p_look.add_argument("--category", type=str, default=None)
        p_look.add_argument("--kind", type=str, default=None)
        p_look.add_argument("--direction", type=str, default=None)
        p_look.add_argument("--single-word-only", action="store_true")
        p_look.add_argument("--limit", type=int, default=25)
        p_look.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_look.set_defaults(func=_cmd_directives_cli)

        p_list = dir_sub.add_parser("list", help="List directives with optional filters.")
        p_list.add_argument("--category", type=str, default=None)
        p_list.add_argument("--kind", type=str, default=None)
        p_list.add_argument("--direction", type=str, default=None)
        p_list.add_argument("--single-word-only", action="store_true")
        p_list.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_list.set_defaults(func=_cmd_directives_cli)

        p_enc = dir_sub.add_parser("encode", help="Encode a typed @@TOKEN wire frame.")
        p_enc.add_argument("--token", type=str, required=True)
        p_enc.add_argument("--params", type=str, default=None, help="JSON object of slots.")
        p_enc.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_enc.set_defaults(func=_cmd_directives_cli)

        p_dec = dir_sub.add_parser("decode", help="Decode and type-check a @@TOKEN frame.")
        p_dec.add_argument("--text", type=str, required=True)
        p_dec.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_dec.set_defaults(func=_cmd_directives_cli)

        p_tr = dir_sub.add_parser("transduce", help="Compress verbose prose into directives.")
        p_tr.add_argument("--text", type=str, required=True)
        p_tr.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_tr.set_defaults(func=_cmd_directives_cli)

        p_pb = dir_sub.add_parser("phrasebook", help="Search bidirectional control phrasebook.")
        p_pb.add_argument("--query", type=str, default="")
        p_pb.add_argument("--scenario", type=str, default=None)
        p_pb.add_argument("--direction", type=str, default=None)
        p_pb.add_argument("--limit", type=int, default=15)
        p_pb.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_pb.set_defaults(func=_cmd_directives_cli)

        p_ver = dir_sub.add_parser("verify", help="Verify directive dialogue types and replies.")
        p_ver.add_argument("--text", type=str, required=True)
        p_ver.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_ver.set_defaults(func=_cmd_directives_cli)

        p_pr = dir_sub.add_parser("prompt", help="Render compact LLM directive prompt block.")
        p_pr.add_argument("--max-chars", type=int, default=3600)
        p_pr.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_pr.set_defaults(func=_cmd_directives_cli)

        p_vrun = dir_sub.add_parser("verbwire-run", help="Wrap subprocess stdout/stderr into typed @@TOKEN frames.")
        p_vrun.add_argument("--cas-dir", type=str, default=None)
        p_vrun.add_argument("--max-inline-lines", type=int, default=12)
        p_vrun.add_argument("--timeout-sec", type=float, default=30.0)
        p_vrun.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_vrun.add_argument("cmd_args", nargs=argparse.REMAINDER)
        p_vrun.set_defaults(func=_cmd_directives_cli)

        p_vsp = dir_sub.add_parser("verbwire-spill", help="Spill verbose text into SHA-256 CAS and emit @@SPILL.")
        p_vsp.add_argument("--cas-dir", type=str, default=None)
        p_vsp.add_argument("--target", type=str, default="stdio")
        p_vsp.add_argument("--token", type=str, default="OK")
        p_vsp.add_argument("--exit-code", type=int, default=0)
        p_vsp.add_argument("--text", type=str, required=True)
        p_vsp.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_vsp.set_defaults(func=_cmd_directives_cli)

        p_vsl = dir_sub.add_parser("verbwire-slice", help="Slice a lossless line window from SHA-256 CAS.")
        p_vsl.add_argument("--cas-dir", type=str, default=None)
        p_vsl.add_argument("--sha256", type=str, required=True)
        p_vsl.add_argument("--start", type=int, default=1)
        p_vsl.add_argument("--end", type=int, default=40)
        p_vsl.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_vsl.set_defaults(func=_cmd_directives_cli)

        return ["directives"]

    @hookimpl
    def register_mcp_tools(self) -> list[dict[str, Any]]:
        """Expose directives_lookup, directives_transduce, and directives_phrasebook."""
        return [
            {
                "name": "directives_lookup",
                "description": (
                    "Query the 240-entry typed uppercase control directive lexicon, "
                    "categories, types, and integrity statistics."
                ),
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "action": {
                            "type": "string",
                            "enum": ["lookup", "list", "stats", "audit"],
                        },
                        "query": {"type": "string"},
                        "category": {"type": "string"},
                        "kind": {"type": "string"},
                        "direction": {"type": "string"},
                        "single_word_only": {"type": "boolean"},
                        "limit": {"type": "integer", "minimum": 1, "maximum": 250},
                    },
                    "additionalProperties": False,
                },
                "handler": _handle_directives_lookup,
                "source": PACK_NAME,
            },
            {
                "name": "directives_transduce",
                "description": (
                    "Encode, decode, extract, spill, slice, normalize, verify, or "
                    "transduce typed @@TOKEN directive frames."
                ),
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "action": {
                            "type": "string",
                            "enum": [
                                "encode",
                                "decode",
                                "transduce",
                                "verify",
                                "normalize",
                                "extract_stream",
                                "spill",
                                "slice",
                                "prompt_block",
                            ],
                        },
                        "token": {"type": "string"},
                        "params": {"type": "object"},
                        "text": {"type": "string"},
                        "direction": {"type": "string"},
                        "target": {"type": "string"},
                        "exit_code": {"type": "integer"},
                        "start": {"type": "integer", "minimum": 1},
                        "end": {"type": "integer", "minimum": 1},
                        "strict": {"type": "boolean"},
                        "max_chars": {"type": "integer", "minimum": 256, "maximum": 8000},
                    },
                    "additionalProperties": False,
                },
                "handler": _handle_directives_transduce,
                "source": PACK_NAME,
            },
            {
                "name": "directives_phrasebook",
                "description": (
                    "Search the 80-entry bidirectional Agent-Script control phrasebook "
                    "across 10 operational scenarios."
                ),
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string"},
                        "scenario": {"type": "string"},
                        "direction": {"type": "string"},
                        "limit": {"type": "integer", "minimum": 1, "maximum": 100},
                    },
                    "additionalProperties": False,
                },
                "handler": _handle_directives_phrasebook,
                "source": PACK_NAME,
            },
            {
                "name": "directives_verbwire",
                "description": (
                    "Wrap CLI stdout/stderr into typed @@TOKEN frames with SHA-256 "
                    "CAS spill and lossless line slicing."
                ),
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "action": {
                            "type": "string",
                            "enum": ["run", "spill", "slice", "status"],
                        },
                        "argv": {"type": "array", "items": {"type": "string"}},
                        "cas_dir": {"type": "string"},
                        "text": {"type": "string"},
                        "token": {"type": "string"},
                        "target": {"type": "string"},
                        "exit_code": {"type": "integer"},
                        "duration_ms": {"type": "integer", "minimum": 0},
                        "max_inline_lines": {"type": "integer", "minimum": 1, "maximum": 500},
                        "timeout_sec": {"type": "number", "minimum": 0.5, "maximum": 300.0},
                        "sha256": {"type": "string"},
                        "start": {"type": "integer", "minimum": 1},
                        "end": {"type": "integer", "minimum": 1},
                    },
                    "additionalProperties": False,
                },
                "handler": _handle_directives_verbwire,
                "source": PACK_NAME,
            },
        ]

    @hookimpl
    def register_context_codecs(self) -> list[dict[str, Any]]:
        """Register the control-directives-v1 wire codec on PackGateway."""
        return [
            {
                "codec_id": CODEC_ID,
                "name": "Control Directives Wire Codec",
                "pack": PACK_NAME,
                "version": CODEC_VERSION,
                "media_type": "text/x-control-directives",
                "extensions": [".dirc"],
                "encode": _codec_encode,
                "decode": _codec_decode,
                "verify": _codec_verify,
                "normalize": _codec_normalize,
                "description": (
                    "Typed single-word uppercase control directives wire codec "
                    "(@@TOKEN key=val) with collision-free framing."
                ),
            }
        ]

    @hookimpl
    def register_fastapi_routers(self) -> list[Any]:
        """Mount /api/v1/packs/directives/{status,lexicon,phrasebook,transduce,verify}."""
        router = _build_fastapi_router()
        if router is None:
            return []
        return [(PACK_SLUG, router)]

    @hookimpl
    def register_workbench_views(self) -> list[dict[str, Any]]:
        """Register Directives Workbench navigation view."""
        return [
            {
                "id": "pack-directives",
                "label": "Directives",
                "route": "#view=pack-directives",
                "endpoint": "/api/v1/packs/directives/status",
                "pack": PACK_NAME,
                "description": (
                    "Typed single-word uppercase control directives, wire parser, "
                    "and bidirectional agent-script phrasebook."
                ),
            }
        ]

    @hookimpl
    def register_palace_wings(self) -> list[dict[str, Any]]:
        """Register the directives wing and 6 canonical 8-field Palace tunnels."""
        return [
            {
                "id": PACK_NAME,
                "name": "Directives Wing",
                "pack": PACK_NAME,
                "tier": "public",
                "halls": [
                    "methodological",
                    "formal_isomorphism",
                    "verification_gate",
                    "evidentiary",
                    "mnemonic_index",
                ],
                "tunnels": [dict(tunnel) for tunnel in DIRECTIVES_PALACE_TUNNELS],
                "description": (
                    "Typed single-word uppercase control directives, wire framing, "
                    "and bidirectional agent-script phrasebook."
                ),
            }
        ]

    @hookimpl
    def register_command_advisor(self) -> list[dict[str, Any]]:
        """Register curated prefix-matchable directives CLI recipes."""
        return [dict(item) for item in DIRECTIVES_COMMAND_ADVISOR]

    @hookimpl
    def register_host_assets(self) -> dict[str, Any]:
        """Register bounded host IDE skills, governance rules, and workflows."""
        return {
            "pack": PACK_NAME,
            "protocol": PACK_PROTOCOL,
            "max_hook_chars": MAX_HOOK_CHARS,
            "skills": [
                "skills/directives/SKILL.md",
                "skills/directives-phrasebook/SKILL.md",
                "skills/verbwire-stdio/SKILL.md",
            ],
            "rules": ["rules/directives-governance.md"],
            "agents": [],
            "workflows": ["workflows/directives_flow.yaml"],
            "hooks": [],
        }

    @hookimpl
    def register_factory_lines(self) -> list[dict[str, Any]]:
        """Register Open Factory Spec production line metadata."""
        return [
            {
                "id": "directives-line",
                "line_id": "directives-line",
                "name": "directives-line",
                "pack": PACK_NAME,
                "factory_spec": "factory.yaml",
                "spec": "factory.yaml",
                "ofs_version": "ofs/v1",
                "archetype": "harness-pack-public",
                "stages": [
                    "intake",
                    "spec",
                    "qloom-wave",
                    "implement",
                    "holdout-qa",
                    "doc-publish",
                    "release",
                ],
                "private_quarantined": False,
                "allow_public_release": True,
            }
        ]

    @hookimpl
    def register_workflows(self) -> list[dict[str, Any]]:
        """Register declarative directives workflow formula."""
        return [
            {
                "id": "directives_flow",
                "pack": PACK_NAME,
                "protocol": PACK_PROTOCOL,
                "spec": "workflows/directives_flow.yaml",
            }
        ]


__all__ = [
    "CODEC_ID",
    "CODEC_VERSION",
    "DIRECTIVES_COMMAND_ADVISOR",
    "DIRECTIVES_PALACE_TUNNELS",
    "DIRECTIVE_LEXICON",
    "DIRECTIVE_PHRASEBOOK",
    "MAX_HOOK_CHARS",
    "PACK_NAME",
    "PACK_PROTOCOL",
    "PACK_SLUG",
    "PACK_VERSION",
    "DirectivesPackPlugin",
    "hookimpl",
]
