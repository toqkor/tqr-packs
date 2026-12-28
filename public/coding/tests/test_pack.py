"""Tests for the coding public harness-pack/v1 domain pack."""

from __future__ import annotations

import asyncio
import json
import sys
import tomllib
from pathlib import Path
from typing import Any

import pytest

PACK_ROOT = Path(__file__).resolve().parents[1]
PACK_SRC = PACK_ROOT / "src"
CORE_SRC = PACK_ROOT.parents[2] / "tqr-core" / "src"
SCHEMA_PATH = PACK_ROOT.parents[2] / "tqr-genesis" / "schemas" / "pack_manifest.schema.json"

for candidate in (PACK_SRC, CORE_SRC):
    if candidate.is_dir() and str(candidate) not in sys.path:
        sys.path.insert(0, str(candidate))

from tqr_domain_coding.plugin import (  # noqa: E402
    CODING_PALACE_TUNNELS,
    MAX_HOOK_CHARS,
    CodingPackPlugin,
    analyze_python_source,
    analyze_rust_source,
    check_refactoring_safety,
    compute_crap_score,
    list_lexicon_terms,
    lookup_lexicon_term,
    search_codegraph_vault,
)


def test_pack_manifest_and_schema() -> None:
    from tqr.sdk.pack_manifest import load_pack_manifest

    manifest_path = PACK_ROOT / "pack.toml"
    info = load_pack_manifest(manifest_path)
    assert info.name == "coding"
    assert info.version == "2.5.0"
    assert info.protocol == "harness-pack/v1.1"
    assert info.tier == "public"
    assert info.private_quarantined is False
    assert info.allow_public_release is True
    assert info.max_hook_chars == MAX_HOOK_CHARS

    if SCHEMA_PATH.is_file():
        jsonschema = pytest.importorskip("jsonschema")
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        manifest_data = tomllib.loads(manifest_path.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator(schema).validate(manifest_data)


def test_crap_ast_metrics_and_refactoring_safety() -> None:
    assert compute_crap_score(5, 0.0) == 30.0
    assert compute_crap_score(5, 1.0) == 5.0

    py_src = (
        "def risky(items=[]):\n"
        "    try:\n"
        "        return [x for x in items if x > 0]\n"
        "    except:\n"
        "        return []\n"
    )
    py_res = analyze_python_source(py_src)
    assert py_res["valid_syntax"] is True
    assert py_res["function_count"] == 1
    issues = py_res["functions"][0]["issues"]
    assert "MUTABLE_DEFAULT_ARG" in issues
    assert "BARE_EXCEPT" in issues
    assert "MISSING_RETURN_ANNOTATION" in issues

    rust_src = "#![forbid(unsafe_code)]\npub fn ok(x: i32) -> i32 { if x > 0 { x } else { 0 } }\n"
    rust_res = analyze_rust_source(rust_src, coverage_map={"ok": 1.0})
    assert rust_res["forbid_unsafe_code"] is True
    assert rust_res["functions"][0]["complexity"] == 2
    assert rust_res["functions"][0]["risk_band"] == "LOW"

    before = "def calc(a: int, b: int) -> int:\n    if a > 0 and b > 0:\n        return a + b\n    return 0\n"
    after_safe = "def calc(a: int, b: int) -> int:\n    return a + b if (a > 0 and b > 0) else 0\n"
    after_broken = "def calc(a: int) -> int:\n    return a\n"
    assert check_refactoring_safety(before, after_safe)["safe"] is True
    assert check_refactoring_safety(before, after_broken)["safe"] is False


def test_lexicon_lookup_and_list() -> None:
    entry = lookup_lexicon_term("sans-io")
    assert entry is not None
    assert entry["category"] == "architecture"
    assert lookup_lexicon_term("mccabe") is not None
    assert len(list_lexicon_terms()) >= 12
    assert all(e["category"] == "defensive-python" for e in list_lexicon_terms("defensive-python"))


def test_registry_cli_mcp_palace_and_fastapi(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    from fastapi.testclient import TestClient
    from tqr.cli.main import build_parser
    from tqr.cli.main import main as cli_main
    from tqr.config import load_config
    from tqr.mcp.server import create_mcp_server
    from tqr.sdk.bridges import PackBridgeHub
    from tqr.sdk.registry import PackRegistry
    from tqr.server.app import create_app

    cfg = load_config(config_dir=tmp_path / "cfg")
    cfg.data_dir = tmp_path / "absent_data"
    cfg.packs_search_paths = [PACK_ROOT]
    registry = PackRegistry.discover(cfg)
    assert registry.load_errors == []
    assert registry.get_pack("coding") is not None

    parser, _cfg, _reg = build_parser(config=cfg, registry=registry)
    assert parser is not None

    rc_lookup = cli_main(["cs-lexicon", "lookup", "crap", "--json"], config=cfg, registry=registry)
    assert rc_lookup == 0
    lookup_out = json.loads(capsys.readouterr().out)
    assert lookup_out["found"] is True
    assert lookup_out["term"] == "crap"

    rc_list = cli_main(["cs-lexicon", "list", "--json"], config=cfg, registry=registry)
    assert rc_list == 0
    list_out = json.loads(capsys.readouterr().out)
    assert list_out["count"] >= 12

    rc_cod = cli_main(["coding", "status", "--json"], config=cfg, registry=registry)
    assert rc_cod == 0
    assert json.loads(capsys.readouterr().out)["pack"] == "coding"

    sample_py = tmp_path / "sample.py"
    sample_py.write_text("def add(a: int, b: int) -> int:\n    return a + b\n", encoding="utf-8")
    rc_an = cli_main(["coding", "analyze", str(sample_py), "--json"], config=cfg, registry=registry)
    assert rc_an == 0
    assert json.loads(capsys.readouterr().out)["function_count"] == 1

    hub = PackBridgeHub(registry)
    wings = hub.palace_wings()
    cod_wing = next(w for w in wings if w["id"] == "coding")
    assert len(cod_wing["tunnels"]) == len(CODING_PALACE_TUNNELS) == 9
    vaults = hub.data_vaults()
    cod_vault = next(v for v in vaults if v["vault_id"] == "coding-codegraph-vault")
    assert cod_vault["source_index"] == "codegraph"
    assert cod_vault["read_only"] is True
    assert cod_vault["relative_path"] == "vaults/coding"

    fallback = search_codegraph_vault("analyze_python", legacy_root=tmp_path, config=cfg, registry=registry)
    assert fallback["mounted"] is False
    assert fallback["hits"] == []

    mcp = create_mcp_server(config=cfg, registry=registry)
    assert "coding_cs_lexicon" in mcp.tool_names()
    assert "coding_ast_metrics" in mcp.tool_names()
    resp: Any = asyncio.run(
        mcp.handle_jsonrpc(
            {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {
                    "name": "coding_ast_metrics",
                    "arguments": {"source": "def f(x: int) -> int:\n    return x + 1\n"},
                },
            }
        )
    )
    assert resp["result"]["isError"] is False
    assert resp["result"]["structuredContent"]["function_count"] == 1

    app = create_app(config=cfg, registry=registry)
    client = TestClient(app)

    status_res = client.get("/api/v1/packs/coding/status")
    assert status_res.status_code == 200
    assert status_res.json()["cli_subcommands"] == ["cs-lexicon", "coding"]

    diag_res = client.post(
        "/api/v1/packs/coding/diagnostics",
        json={"source": "def add(a: int, b: int) -> int:\n    return a + b\n"},
    )
    assert diag_res.status_code == 200
    assert diag_res.json()["valid_syntax"] is True

    lex_res = client.get("/api/v1/packs/coding/lexicon", params={"term": "crap"})
    assert lex_res.status_code == 200
    assert lex_res.json()["found"] is True


def test_host_assets_stay_under_hook_budget() -> None:
    plugin = CodingPackPlugin()
    assets = plugin.register_host_assets()
    assert assets["pack"] == "coding"
    assert assets["max_hook_chars"] == MAX_HOOK_CHARS
    assert {"pack", "skills", "rules", "agents", "workflows", "hooks"}.issubset(assets.keys())
    for group in ("skills", "rules", "workflows"):
        assert len(assets[group]) >= 1
        for rel_path in assets[group]:
            assert isinstance(rel_path, str)
            full = PACK_ROOT / rel_path
            assert full.is_file(), f"Missing host asset: {rel_path}"
            assert len(full.read_text(encoding="utf-8")) <= MAX_HOOK_CHARS


def test_manual_and_coding_anchors_exist() -> None:
    manual = PACK_ROOT / "methodologies" / "agent_instructions_coding.md"
    assert manual.is_file()
    text = manual.read_text(encoding="utf-8")
    assert "status: draft" in text and "verified: []" in text
    for section in range(1, 9):
        assert f"## {section}." in text
    for tunnel in CODING_PALACE_TUNNELS:
        for node_key in ("node_a", "node_b"):
            node = str(tunnel[node_key])
            if node.startswith("domains/coding/"):
                rel = node[len("domains/coding/") :]
                assert (PACK_ROOT / rel).is_file(), f"Missing coding anchor: {rel}"


def test_v250_code_context_graph_compiler_index_census_and_mcp(tmp_path: Path) -> None:
    from tqr_domain_coding import (
        ACCURACY_TIERS,
        CODE_GRAPH_EDGE_KINDS,
        CodeContextGraph,
        validate_codegraph_census,
    )

    assert len(CODE_GRAPH_EDGE_KINDS) == 7
    assert ACCURACY_TIERS == ("ast_best_effort", "compiler_index_verified")

    bad_census = validate_codegraph_census(
        {
            "repo_name": "demo",
            "languages": ["python"],
            "file_count": 3,
            "symbol_count": 10,
            "db_password": "leaked",
            "dsn": "postgres://u:p@host/db",
        }
    )
    assert bad_census["valid"] is False
    assert any("CENSUS_FORBIDDEN_SECRET_KEY" in v for v in bad_census["violations"])

    good_census = validate_codegraph_census(
        {
            "repo_name": "demo",
            "languages": ["python"],
            "file_count": 3,
            "symbol_count": 10,
            "accuracy_tier": "compiler_index_verified",
        }
    )
    assert good_census["valid"] is True

    sources = {
        "src/core.py": "def compute(x: int) -> int:\n    return x * 2\n",
        "src/service.py": "from core import compute\n\ndef run(x: int) -> int:\n    return compute(x)\n",
        "tests/test_service.py": "from service import run\n\ndef test_run() -> None:\n    assert run(2) == 4\n",
    }
    db_file = tmp_path / "ccg.sqlite"
    graph = CodeContextGraph(db_file)
    idx = graph.index_sources(sources)
    assert idx["files_indexed"] == 3
    assert db_file.is_file()

    comp_idx = graph.ingest_compiler_index_occurrences(
        [
            {
                "src_id": "src/service.py::run",
                "dst_id": "src/core.py::compute",
                "kind": "calls",
            }
        ]
    )
    assert comp_idx["upgraded_edges"] == 1

    radius = graph.query_blast_radius("compute", max_hops=3)
    assert "src/service.py" in radius["impacted_files"]
    selected = graph.select_affected_tests(["src/core.py::compute"], max_hops=3)
    assert "tests/test_service.py" in selected["selected_test_files"]
    assert "tests/test_service.py::test_run" in selected["selected_test_symbols"]
    assert selected["compiler_verified_ratio"] > 0.0

    diff = graph.sync_diff(sources, {"src/core.py": sources["src/core.py"]})
    assert "src/service.py" in diff["deleted"]
    assert "tests/test_service.py" in diff["deleted"]

    plugin = CodingPackPlugin()
    tools = {t["name"]: t for t in plugin.register_mcp_tools()}
    assert "coding_code_graph" in tools
    mcp_res = tools["coding_code_graph"]["handler"](
        {"action": "select_tests", "sources": sources, "target": "compute"}
    )
    assert "tests/test_service.py" in mcp_res["affected_tests"]["selected_test_files"]


def test_symlease_ast_signatures_cahill_ssi_and_mcp(tmp_path: Path) -> None:
    """Verify AST signature invariance on body-only edits, Cahill SSI cycle blocking, and MCP."""
    from tqr_domain_coding import (
        SymLeaseCoordinator,
        classify_source_delta,
        extract_symbol_signatures,
    )

    before = "def compute(x: int) -> int:\n    return x * 2\n"
    after_body = "def compute(x: int) -> int:\n    total = x + x\n    return total\n"
    after_sig = "def compute(x: int, scale: int = 2) -> int:\n    return x * scale\n"

    sigs_before = extract_symbol_signatures(before, module_name="math_mod")
    sigs_body = extract_symbol_signatures(after_body, module_name="math_mod")
    sigs_broken = extract_symbol_signatures(after_sig, module_name="math_mod")
    assert sigs_before["math_mod:compute"].sig_sha256 == sigs_body["math_mod:compute"].sig_sha256
    assert sigs_before["math_mod:compute"].body_sha256 != sigs_body["math_mod:compute"].body_sha256
    assert sigs_before["math_mod:compute"].sig_sha256 != sigs_broken["math_mod:compute"].sig_sha256

    delta_body = classify_source_delta(before, after_body, module_name="math_mod")
    assert delta_body["signature_safe"] is True
    assert delta_body["body_only_modified"] == ["math_mod:compute"]

    coord = SymLeaseCoordinator(tmp_path / "symlease.sqlite")
    g_a = coord.acquire("agent-a", write_body_symbols=["math_mod:compute"])
    assert g_a["granted"] is True
    # Concurrent reader + body-only writer is allowed without blocking.
    g_b = coord.acquire("agent-b", read_symbols=["math_mod:compute"])
    assert g_b["granted"] is True
    assert g_b["concurrency_mode"] == "BODY_ONLY_PARALLEL"

    # WAW collision on same symbol is rejected.
    g_waw = coord.acquire("agent-c", write_body_symbols=["math_mod:compute"])
    assert g_waw["granted"] is False
    assert g_waw["conflict_kind"] == "WAW_SYMBOL_COLLISION"
    assert "@@CONFLICT" in g_waw["directive_frame"]

    # Body-only edit passes verification; signature break requires escalation.
    v_ok = coord.verify_edit("agent-a", before, after_body, module_name="math_mod")
    assert v_ok["valid"] is True
    v_bad = coord.verify_edit("agent-a", before, after_sig, module_name="math_mod")
    assert v_bad["valid"] is False
    assert v_bad["violations"][0]["reason"] == "LEASE_ESCALATION_REQUIRED"

    # Cahill SSI dangerous rw-antidependency cycle (t1 --rw--> t2 --rw--> t1).
    coord.release("agent-a")
    coord.release("agent-b")
    assert coord.acquire("t1", read_symbols=["m:alpha"])["granted"] is True
    assert coord.acquire("t2", read_symbols=["m:beta"])["granted"] is True
    # Single rw edge t1 --rw--> t2 is serializable under deferred SSI.
    edge1 = coord.acquire("t2", write_sig_symbols=["m:alpha"], allow_deferred_ssi=True)
    assert edge1["granted"] is True
    # Closing cycle t2 --rw--> t1 fails closed with SSI_DANGEROUS_CYCLE.
    edge2 = coord.acquire("t1", write_sig_symbols=["m:beta"], allow_deferred_ssi=True)
    assert edge2["granted"] is False
    assert edge2["conflict_kind"] == "SSI_DANGEROUS_CYCLE"

    plugin = CodingPackPlugin()
    tools = {t["name"]: t for t in plugin.register_mcp_tools()}
    assert "coding_symlease" in tools
    mcp_res = tools["coding_symlease"]["handler"](
        {
            "action": "delta",
            "before_source": before,
            "after_source": after_sig,
            "module_name": "math_mod",
        }
    )
    assert mcp_res["signature_safe"] is False
    assert mcp_res["signature_modified"] == ["math_mod:compute"]

