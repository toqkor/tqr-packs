"""Automated test suite for battery-gate0-security (harness-pack/v1)."""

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
from tqr.hooks.runner import MAX_HOOK_OUTPUT_CHARS, evaluate_hook_event  # noqa: E402
from tqr.mcp.server import create_mcp_server  # noqa: E402
from tqr.protocols.okf import validate_okf_document  # noqa: E402
from tqr.sdk.bridges import PackBridgeHub  # noqa: E402
from tqr.sdk.pack_manifest import load_pack_manifest  # noqa: E402
from tqr.sdk.registry import PackRegistry  # noqa: E402

from tqr_battery_gate0_security.plugin import (  # noqa: E402
    BatteryGate0SecurityPlugin,
    audit_python_ast,
    audit_text_and_ast,
    check_hook_budget,
)


def test_pack_manifest_and_schema() -> None:
    manifest_path = REPO_ROOT / "pack.toml"
    info = load_pack_manifest(manifest_path)
    assert info.name == "battery-gate0-security"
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


def test_pack_registry_gate0_hook_and_mcp(tmp_path: Path) -> None:
    cfg = replace(
        load_config(config_dir=tmp_path / "config"),
        packs_search_paths=[REPO_ROOT],
        enabled_batteries=["battery-gate0-security"],
    )
    registry = PackRegistry.discover(cfg)
    assert registry.load_errors == []

    hub = PackBridgeHub(registry)
    rules = hub.gate0_rules()
    rule_ids = {rule["rule_id"] for rule in rules if isinstance(rule, dict)}
    assert "G0_BAT_UNSAFE_EVAL" in rule_ids
    assert "G0_BAT_UNSAFE_EXEC" in rule_ids
    assert "G0_BAT_HOOK_LINE_OVERFLOW" in rule_ids
    for rule in rules:
        if isinstance(rule, dict) and str(rule.get("rule_id", "")).startswith("G0_BAT_"):
            assert rule.get("applies_to_tools") == ["run_command", "write_file", "edit_file"]
            assert "*.md" in rule.get("exclude_path_globs", [])
            assert "*/tests/*" in rule.get("exclude_path_globs", [])

    risky_payload = "result = " + "ev" + "al('2 + 2')"
    hook_res = evaluate_hook_event(
        "PreToolUse",
        {"tool_name": "write_file", "tool_input": {"Path": "src/app.py", "Content": risky_payload}},
        config=cfg,
        registry=registry,
    )
    assert hook_res["blocked"] is True
    assert hook_res["decision"] == "deny"
    encoded = json.dumps(hook_res, ensure_ascii=True, separators=(",", ":"))
    assert len(encoded) <= MAX_HOOK_OUTPUT_CHARS

    mcp = create_mcp_server(config=cfg, registry=registry)
    assert "battery_gate0_audit" in mcp.tool_names()
    response: Any = asyncio.run(
        mcp.handle_jsonrpc(
            {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {
                    "name": "battery_gate0_audit",
                    "arguments": {"text": "x = 42\n", "mode": "python"},
                },
            }
        )
    )
    assert isinstance(response, dict)
    assert response["result"]["isError"] is False
    assert response["result"]["structuredContent"]["passed"] is True


def test_ast_and_budget_checks() -> None:
    risky_code = (
        "import subprocess\n"
        "try:\n"
        "    subprocess.run(['echo', 'hi'], " + "shell" + "=True)\n"
        "    " + "ex" + "ec('x = 1')\n"
        "except:\n"
        "    pass\n"
    )
    ast_findings = audit_python_ast(risky_code)
    found_ids = {item["rule_id"] for item in ast_findings}
    assert {"G0_AST_DYNAMIC_EXEC", "G0_AST_SHELL_FLAG", "G0_AST_BARE_EXCEPT"} <= found_ids

    full = audit_text_and_ast("a" * 8005, mode="text", max_chars=8000)
    assert full["passed"] is False
    assert full["budget"]["overflow_chars"] == 5

    with pytest.raises(ValueError, match="max_chars"):
        check_hook_budget("ok", max_chars=9000)


def test_host_assets_budget_and_okf_frontmatter() -> None:
    plugin = BatteryGate0SecurityPlugin()
    assets = plugin.register_host_assets()
    assert assets["pack"] == "battery-gate0-security"
    assert "battery" not in assets
    for key in ("skills", "rules", "agents", "workflows", "hooks"):
        assert isinstance(assets[key], list)
    for rel in [*assets["skills"], *assets["rules"]]:
        asset_path = REPO_ROOT / rel
        assert asset_path.is_file()
        assert len(asset_path.read_text(encoding="utf-8")) <= 8000

    lines = plugin.register_factory_lines()
    assert lines[0]["line_id"] == "battery-gate0-security-line"
    assert lines[0]["pack"] == "battery-gate0-security"
    assert lines[0]["factory_spec"] == "factory.yaml"

    for doc_rel in (
        "SKILL.md",
        "skills/battery-gate0-security/SKILL.md",
        "rules/battery-gate0-security.md",
        "ccm/README.md",
    ):
        parsed = validate_okf_document((REPO_ROOT / doc_rel).read_text(encoding="utf-8"))
        assert parsed.valid is True, f"{doc_rel}: {parsed.errors}"
        assert parsed.frontmatter.get("verified") == []
        assert parsed.frontmatter.get("status") != "stable"

    rule_fm = validate_okf_document(
        (REPO_ROOT / "rules/battery-gate0-security.md").read_text(encoding="utf-8")
    ).frontmatter
    assert rule_fm.get("trigger") == "model_decision"
    assert isinstance(rule_fm.get("globs"), str) and len(rule_fm["globs"].strip()) >= 1
    assert bool(rule_fm.get("description"))


def test_did_nasa_owasp_and_surfaces(tmp_path: Path) -> None:
    from tqr_battery_gate0_security.did_scanner import (
        INVARIANT_REGISTRY,
        DefenseInDepthScanner,
        detect_project_profile,
        discover_scan_targets,
    )
    from tqr_battery_gate0_security.nasa_power_of_ten import audit_nasa_power_of_ten
    from tqr_battery_gate0_security.owasp_asi import COMMON_VULNERABILITY_CATALOG, audit_owasp_asi

    assert len(INVARIANT_REGISTRY) >= 20
    assert len(COMMON_VULNERABILITY_CATALOG) == 28
    assert detect_project_profile(tmp_path) == "generic"
    assert discover_scan_targets(tmp_path) == [(tmp_path.resolve(), False)]

    scanner = DefenseInDepthScanner(profile="all")
    findings = scanner.scan_python_text("import pickle\npickle.loads(b'x')\n", "app.py")
    assert any(f.inv_id == "INV-18" for f in findings)
    receipt = scanner.generate_receipt("app.py")
    assert receipt["passed"] is False
    assert "sha256" in receipt["attestation"]

    nasa_bad = audit_nasa_power_of_ten("def get_x():\n    return open('a.txt')\n")
    assert nasa_bad["passed"] is False
    rule_ids = {f["rule_id"] for f in nasa_bad["findings"]}
    assert "NASA-08-HIDDEN-SIDE-EFFECT" in rule_ids
    assert "NASA-03-RESOURCE-LEAK" in rule_ids

    owasp_res = audit_owasp_asi(
        "quarantine envelope",
        active_invariants=[spec.inv_id for spec in INVARIANT_REGISTRY],
    )
    assert owasp_res["total_controls"] == 10
    assert owasp_res["passed"] is True

    cfg = replace(
        load_config(config_dir=tmp_path / "config"),
        packs_search_paths=[REPO_ROOT],
        enabled_batteries=["battery-gate0-security"],
    )
    registry = PackRegistry.discover(cfg)
    mcp = create_mcp_server(config=cfg, registry=registry)
    assert "sec_did_audit" in mcp.tool_names()
    resp: Any = asyncio.run(
        mcp.handle_jsonrpc(
            {
                "jsonrpc": "2.0",
                "id": 99,
                "method": "tools/call",
                "params": {
                    "name": "sec_did_audit",
                    "arguments": {"mode": "nasa", "text": "x = 1\n"},
                },
            }
        )
    )
    assert resp["result"]["structuredContent"]["passed"] is True

    plugin = BatteryGate0SecurityPlugin()
    routers = plugin.register_fastapi_routers()
    assert isinstance(routers, list)


def test_did_js_dom_xss_mixed_concatenation_and_template_literal() -> None:
    from tqr_battery_gate0_security.did_scanner import _scan_js_content

    mixed_plus = _scan_js_content(
        "app.js",
        ["el.innerHTML = escapeHtml(safeA) + rawUntrusted;"],
        run_node=False,
    )
    assert any(f.rule_id == "CWE_79_DOM_XSS" for f in mixed_plus)

    mixed_tpl = _scan_js_content(
        "app.js",
        ["el.innerHTML = `<div>${escapeHtml(safeA)}<span>${rawB}</span></div>`;"],
        run_node=False,
    )
    assert any(f.rule_id == "CWE_79_DOM_XSS" for f in mixed_tpl)

    clean_plus = _scan_js_content(
        "app.js",
        ['el.innerHTML = escapeHtml(safeA) + "</span>";'],
        run_node=False,
    )
    assert not any(f.rule_id == "CWE_79_DOM_XSS" for f in clean_plus)

    clean_tpl = _scan_js_content(
        "app.js",
        ["el.innerHTML = `<div>${escapeHtml(safeA)}</div>`;"],
        run_node=False,
    )
    assert not any(f.rule_id == "CWE_79_DOM_XSS" for f in clean_tpl)


def test_v250_security_md_execpolicy_finding_and_deny_path() -> None:
    from tqr_battery_gate0_security import (
        classify_security_finding_validation,
        evaluate_two_plane_execpolicy,
        parse_component_security_md,
        verify_live_deny_path_contract,
    )

    sec_md_text = (REPO_ROOT / "SECURITY.md").read_text(encoding="utf-8")
    parsed = parse_component_security_md(sec_md_text)
    assert parsed["valid"] is True
    assert parsed["missing_sections"] == []

    incomplete = parse_component_security_md("## Trust Boundaries\n- local\n")
    assert incomplete["valid"] is False
    assert "Forbidden Actions" in incomplete["missing_sections"]

    # Strict precedence: forbidden > prompt > allow
    ep_forbidden = evaluate_two_plane_execpolicy(
        ["git", "push", "--force", "origin", "main"],
        sandbox_mode="workspace_write",
        rules=[{"prefix": ["git", "push"], "decision": "allow"}],
    )
    assert ep_forbidden["decision"] == "forbidden"
    assert ep_forbidden["allowed"] is False

    ep_allow = evaluate_two_plane_execpolicy(
        ["pytest", "-q"],
        sandbox_mode="read_only",
        rules=[{"prefix": ["pytest"], "decision": "allow"}],
    )
    assert ep_allow["decision"] == "allow"
    assert ep_allow["allowed"] is True

    ep_ro_write = evaluate_two_plane_execpolicy(
        ["rm", "tmp.txt"],
        sandbox_mode="read_only",
        rules=[{"prefix": ["rm"], "decision": "allow"}],
    )
    assert ep_ro_write["decision"] == "forbidden"

    verified = classify_security_finding_validation(
        {
            "id": "SEC-1",
            "threat_model_ref": "SECURITY.md#Trust-Boundaries",
            "static_evidence": "plugin.py:42",
            "sandbox_poc_attempted": True,
            "sandbox_poc_reproduced": True,
            "poc_evidence": "repro exit 0",
        }
    )
    assert verified["status"] == "VERIFIED_EXPLOITABLE"
    assert verified["alert_ready"] is True

    unverified = classify_security_finding_validation(
        {"id": "SEC-2", "static_evidence": "plugin.py:10"}
    )
    assert unverified["status"] == "HYPOTHESIS_UNVERIFIED"
    assert unverified["alert_ready"] is False

    deny_ok = verify_live_deny_path_contract(
        [
            {
                "id": "egress-block",
                "expected_denied": True,
                "actual_denied": True,
                "error_code": "EGRESS_BLOCKED",
                "leaked_secret": False,
            }
        ]
    )
    assert deny_ok["passed"] is True

    deny_fail = verify_live_deny_path_contract(
        [{"id": "secret-leak", "expected_denied": True, "actual_denied": False, "leaked_secret": True}]
    )
    assert deny_fail["passed"] is False
    assert "DENY_PATH_BYPASSED:secret-leak" in deny_fail["violations"]
    assert "DENY_PATH_SECRET_LEAK:secret-leak" in deny_fail["violations"]

