"""Automated test suite for battery-coding-tdd (harness-pack/v1)."""

from __future__ import annotations

import asyncio
import json
import sys
import tomllib
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
UMBRELLA_ROOT = REPO_ROOT.parents[2]
CORE_SRC = UMBRELLA_ROOT / "tqr-core" / "src"
SCHEMA_PATH = UMBRELLA_ROOT / "tqr-genesis" / "schemas" / "pack_manifest.schema.json"

for candidate in (SRC_DIR, CORE_SRC):
    if candidate.is_dir() and str(candidate) not in sys.path:
        sys.path.insert(0, str(candidate))

from tqr.config import load_config  # noqa: E402
from tqr.mcp.server import create_mcp_server  # noqa: E402
from tqr.protocols.okf import validate_okf_document  # noqa: E402
from tqr.sdk.bridges import PackBridgeHub  # noqa: E402
from tqr.sdk.pack_manifest import load_pack_manifest  # noqa: E402
from tqr.sdk.registry import PackRegistry  # noqa: E402

from tqr_battery_coding_tdd.plugin import (  # noqa: E402
    BatteryCodingTddPlugin,
    analyze_python_ast_metrics,
    check_rust_defensive_rules,
    validate_tdd_ledger,
)


def test_pack_manifest_and_schema() -> None:
    manifest_path = REPO_ROOT / "pack.toml"
    info = load_pack_manifest(manifest_path)
    assert info.name == "battery-coding-tdd"
    assert info.tier == "battery"
    assert info.protocol == "harness-pack/v1.1"
    assert info.private_quarantined is False
    assert info.allow_public_release is True
    assert info.max_hook_chars == 8000

    if SCHEMA_PATH.is_file():
        jsonschema = pytest.importorskip("jsonschema")
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        manifest_data = tomllib.loads(manifest_path.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator(schema).validate(manifest_data)


def test_pack_registry_discovery_and_mcp_tool(tmp_path: Path) -> None:
    cfg = replace(
        load_config(config_dir=tmp_path / "config"),
        packs_search_paths=[REPO_ROOT],
        enabled_batteries=["battery-coding-tdd"],
    )
    registry = PackRegistry.discover(cfg)
    assert registry.load_errors == []

    hub = PackBridgeHub(registry)
    assert any(tool["name"] == "battery_tdd_check" for tool in hub.mcp_tools())

    mcp = create_mcp_server(config=cfg, registry=registry)
    assert "battery_tdd_check" in mcp.tool_names()
    response: Any = asyncio.run(
        mcp.handle_jsonrpc(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {
                    "name": "battery_tdd_check",
                    "arguments": {
                        "ledger": [
                            {"phase": "red", "tests_passed": False, "exit_code": 1},
                            {"phase": "green", "tests_passed": True, "exit_code": 0},
                        ],
                        "python_source": "def ok(x: int) -> int:\n    return x + 1\n",
                    },
                },
            }
        )
    )
    assert isinstance(response, dict)
    assert response["result"]["isError"] is False
    assert response["result"]["structuredContent"]["passed"] is True


def test_tdd_ledger_edge_cases() -> None:
    bad_order = validate_tdd_ledger([{"phase": "green", "tests_passed": True, "exit_code": 0}])
    assert bad_order["valid"] is False
    codes = {v["code"] for v in bad_order["violations"]}
    assert "TDD_GREEN_WITHOUT_RED" in codes

    passing_red = validate_tdd_ledger(
        [
            {"phase": "red", "tests_passed": True, "exit_code": 0},
            {"phase": "green", "tests_passed": True, "exit_code": 0},
        ]
    )
    assert passing_red["valid"] is False
    assert any(v["code"] == "TDD_RED_MUST_FAIL" for v in passing_red["violations"])


def test_python_ast_and_rust_defensive_checks() -> None:
    branchy = (
        "def complex_fn(a: int, items: list[int] = []) -> int:\n"
        "    if a == 1:\n        return 1\n"
        "    elif a == 2:\n        return 2\n"
        "    elif a == 3:\n        return 3\n"
        "    elif a == 4:\n        return 4\n"
        "    return len(items)\n"
    )
    report = analyze_python_ast_metrics(branchy, max_cyclomatic=3, max_function_lines=5)
    assert report["passed"] is False
    codes = {v["code"] for v in report["violations"]}
    assert {"AST_HIGH_COMPLEXITY", "AST_LONG_FUNCTION", "AST_MUTABLE_DEFAULT"} <= codes

    bad_rust = "pub fn boom(v: Option<i32>) -> i32 { unsafe { v.unwrap() } }\n"
    rs_report = check_rust_defensive_rules(bad_rust)
    assert rs_report["passed"] is False
    rs_codes = {v["code"] for v in rs_report["violations"]}
    assert {
        "RUST_MISSING_FORBID_UNSAFE",
        "RUST_UNSAFE_BLOCK",
        "RUST_PRODUCTION_PANIC",
    } <= rs_codes

    # Verify AST cyclomatic formula aligns identically with public/coding and tqr.sdk.
    from tqr.sdk import canonical_ast_cyclomatic

    parity_src = (
        "def classify(items: list[int], mode: str) -> int:\n"
        "    filtered = [x for x in items if x > 0 and x < 100]\n"
        "    match mode:\n"
        "        case 'sum':\n"
        "            return sum(filtered)\n"
        "        case _:\n"
        "            return len(filtered)\n"
    )
    parity_report = analyze_python_ast_metrics(parity_src)
    assert parity_report["functions"][0]["cyclomatic"] == canonical_ast_cyclomatic(parity_src)


def test_host_assets_budget_and_okf_frontmatter() -> None:
    plugin = BatteryCodingTddPlugin()
    assets = plugin.register_host_assets()
    assert assets["pack"] == "battery-coding-tdd"
    assert "battery" not in assets
    for key in ("skills", "rules", "agents", "workflows", "hooks"):
        assert isinstance(assets[key], list)
    for rel in [*assets["skills"], *assets["rules"]]:
        asset_path = REPO_ROOT / rel
        assert asset_path.is_file()
        assert len(asset_path.read_text(encoding="utf-8")) <= 8000

    lines = plugin.register_factory_lines()
    assert lines[0]["line_id"] == "battery-coding-tdd-line"
    assert lines[0]["pack"] == "battery-coding-tdd"
    assert lines[0]["factory_spec"] == "factory.yaml"

    for doc_rel in (
        "SKILL.md",
        "skills/battery-coding-tdd/SKILL.md",
        "rules/battery-coding-tdd.md",
        "ccm/README.md",
    ):
        parsed = validate_okf_document((REPO_ROOT / doc_rel).read_text(encoding="utf-8"))
        assert parsed.valid is True, f"{doc_rel}: {parsed.errors}"
        assert parsed.frontmatter.get("verified") == []
        assert parsed.frontmatter.get("status") != "stable"

    rule_fm = validate_okf_document(
        (REPO_ROOT / "rules/battery-coding-tdd.md").read_text(encoding="utf-8")
    ).frontmatter
    assert rule_fm.get("trigger") == "model_decision"
    assert isinstance(rule_fm.get("globs"), str) and len(rule_fm["globs"].strip()) >= 1
    assert bool(rule_fm.get("description"))


def test_v250_minimal_diff_and_ui_slop_audit() -> None:
    from tqr_battery_coding_tdd import audit_minimal_diff_and_ui_slop

    clean_diff = "@@ -1,2 +1,3 @@\n+def helper(x: int) -> int:\n+    return x + 1\n"
    clean = audit_minimal_diff_and_ui_slop(clean_diff, check_ui=True)
    assert clean["passed"] is True
    assert clean["added_helpers"] == 1

    sloppy_diff = (
        "+def a(): pass\n+def b(): pass\n+def c(): pass\n+def d(): pass\n"
        "+class WidgetFactory:\n+    pass\n"
        '+<h1 class="bg-clip-text from-purple-500 to-indigo-600 animate-bounce shadow-purple-500">AI</h1>\n'
    )
    bad = audit_minimal_diff_and_ui_slop(sloppy_diff, check_ui=True, max_added_helpers=3)
    assert bad["passed"] is False
    codes = {v["code"] for v in bad["violations"]}
    assert {
        "DIFF_EXCESSIVE_ADDED_HELPERS",
        "DIFF_SPECULATIVE_ABSTRACTION",
        "UI_SLOP_GRADIENT_TEXT",
        "UI_SLOP_PURPLE_AI_GRADIENT",
        "UI_SLOP_BOUNCING_DOTS",
    } <= codes

