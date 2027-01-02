"""Pytest suite for battery-mcp-server."""

from __future__ import annotations

import asyncio
import dataclasses
import importlib.util
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))
if importlib.util.find_spec("tqr") is None:
    CORE_SRC = REPO_ROOT.parents[2] / "tqr-core" / "src"
    if CORE_SRC.is_dir() and str(CORE_SRC) not in sys.path:
        sys.path.insert(0, str(CORE_SRC))

from tqr.config import load_config  # noqa: E402
from tqr.mcp.server import create_mcp_server  # noqa: E402
from tqr.protocols.okf import validate_okf_document  # noqa: E402
from tqr.sdk.pack_manifest import load_pack_manifest  # noqa: E402
from tqr.sdk.registry import PackRegistry  # noqa: E402

from tqr_battery_mcp_server import (  # noqa: E402
    McpServerBatteryPlugin,
    check_namespace_collisions,
    diagnose_jsonrpc_envelope,
    diagnose_mcp_toolpack,
    validate_tool_schema,
)


def test_manifest_and_okf_skill() -> None:
    info = load_pack_manifest(REPO_ROOT / "pack.toml")
    assert info.name == "battery-mcp-server"
    assert info.tier == "battery"
    assert info.protocol == "harness-pack/v1.1"
    assert info.allow_public_release is True
    assert info.private_quarantined is False
    assert info.max_hook_chars <= 8000

    for doc_rel in (
        "SKILL.md",
        "skills/battery-mcp-server/SKILL.md",
        "rules/battery-mcp-server.md",
        "ccm/README.md",
    ):
        okf = validate_okf_document((REPO_ROOT / doc_rel).read_text(encoding="utf-8"))
        assert okf.valid is True, f"{doc_rel}: {okf.errors}"
        assert okf.frontmatter.get("status") != "stable"

    rule_fm = validate_okf_document(
        (REPO_ROOT / "rules/battery-mcp-server.md").read_text(encoding="utf-8")
    ).frontmatter
    assert rule_fm.get("trigger") == "model_decision"
    assert isinstance(rule_fm.get("globs"), str) and len(rule_fm["globs"].strip()) >= 1
    assert bool(rule_fm.get("description"))


def test_pack_registry_mount_and_mcp_call() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        cfg_dir = Path(tmp) / "config"
        cfg = load_config(config_dir=cfg_dir)
        cfg_with_pack = dataclasses.replace(
            cfg,
            packs_search_paths=[REPO_ROOT],
            enabled_batteries=["battery-mcp-server"],
        )
        registry = PackRegistry.discover(cfg_with_pack)
        assert registry.load_errors == []
        assert registry.get_pack("battery-mcp-server") is not None

        server = create_mcp_server(config=cfg_with_pack, registry=registry)
        assert "battery_mcp_diagnose" in server.tool_names()

        response = asyncio.run(
            server.handle_jsonrpc(
                {
                    "jsonrpc": "2.0",
                    "id": 11,
                    "method": "tools/call",
                    "params": {"name": "battery_mcp_diagnose", "arguments": {}},
                }
            )
        )
        assert isinstance(response, dict)
        assert response["result"]["isError"] is False
        assert response["result"]["structuredContent"]["passed"] is True


def test_schema_collision_and_envelope_diagnostics() -> None:
    bad_schema_errors = validate_tool_schema(
        {
            "name": "BadName",
            "description": "",
            "inputSchema": {"type": "array", "properties": {}, "required": ["missing"]},
        }
    )
    assert len(bad_schema_errors) >= 3

    collisions = check_namespace_collisions(
        [
            {"name": "harness_status", "source": "ext-pack"},
            {"name": "custom_ping", "source": "pack-a"},
            {"name": "custom_ping", "source": "pack-b"},
        ]
    )
    kinds = {item["kind"] for item in collisions}
    assert kinds == {"core_reserved_shadow", "duplicate_tool_name"}

    env_errors = diagnose_jsonrpc_envelope(
        {"jsonrpc": "1.0", "method": "unknown/op", "params": "invalid"}
    )
    assert len(env_errors) == 3

    plugin = McpServerBatteryPlugin()
    clean = diagnose_mcp_toolpack(plugin.register_mcp_tools())
    assert clean["passed"] is True


def test_host_assets_respect_8000_char_ceiling() -> None:
    plugin = McpServerBatteryPlugin()
    assets = plugin.register_host_assets()
    assert assets["pack"] == "battery-mcp-server"
    assert "battery" not in assets
    for key in ("skills", "rules", "agents", "workflows", "hooks"):
        assert isinstance(assets[key], list)

    lines = plugin.register_factory_lines()
    assert lines[0]["line_id"] == "battery-mcp-server-line"
    assert lines[0]["pack"] == "battery-mcp-server"
    assert lines[0]["factory_spec"] == "factory.yaml"
    assert len(lines[0]["stages"]) == 7
    assert lines[0]["archetype"] == "harness-battery-public"

    for rel in ("skills/battery-mcp-server/SKILL.md", "rules/battery-mcp-server.md"):
        content = (REPO_ROOT / rel).read_text(encoding="utf-8")
        assert 0 < len(content) <= 8000


def test_array_schema_requires_non_empty_items() -> None:
    missing_items_errors = validate_tool_schema(
        {
            "name": "bad_array_tool",
            "description": "Missing items on array schema.",
            "inputSchema": {
                "type": "object",
                "properties": {"args": {"type": "array"}},
            },
        }
    )
    assert len(missing_items_errors) == 1
    assert "items" in missing_items_errors[0]

    plugin = McpServerBatteryPlugin()
    for tool in plugin.register_mcp_tools():
        assert validate_tool_schema(tool) == []


def test_v250_mcp_filesystem_projection_and_extensions() -> None:
    import hashlib

    from tqr_battery_mcp_server import (
        BATTERY_VERSION,
        CORE_RESERVED_TOOLS,
        project_mcp_filesystem,
        validate_mcp_extensions,
    )

    assert BATTERY_VERSION == "2.6.0"
    assert len(CORE_RESERVED_TOOLS) == 20
    assert "rg_search" in CORE_RESERVED_TOOLS

    skill_body = "---\nname: demo\ndescription: Demo skill\n---\n# Demo\n"
    skill_sha = hashlib.sha256(skill_body.encode("utf-8")).hexdigest()
    fs_ok = project_mcp_filesystem(
        "tqr-mcp",
        tools=[
            {
                "name": "search_docs",
                "description": "Search docs.",
                "annotations": {"readOnlyHint": True},
                "inputSchema": {
                    "type": "object",
                    "properties": {"query": {"type": "string"}},
                    "required": ["query"],
                },
            },
            {
                "name": "mutate_record",
                "description": "Write record.",
                "inputSchema": {
                    "type": "object",
                    "oneOf": [{"properties": {"a": {"type": "string"}}}],
                },
            },
        ],
        resources=[{"uri": "tqr://status", "mimeType": "application/json"}],
        skills=[{"name": "demo", "content": skill_body, "sha256": skill_sha, "byte_size": len(skill_body.encode())}],
        call_timeout_s=5.0,
    )
    assert fs_ok["passed"] is True
    assert fs_ok["readonly_mount"] is True
    assert any("WRITE_TIMEOUT_IDEMPOTENCY_RISK" in w for w in fs_ok["warnings"])

    fs_tampered = project_mcp_filesystem(
        "tqr-mcp",
        skills=[{"name": "demo", "content": skill_body, "sha256": "0" * 64}],
    )
    assert fs_tampered["passed"] is False

    ext_ok = validate_mcp_extensions(
        capabilities={"extensions": {"resources.write": {"version": "1.0"}}},
        resource_writes=[{"uri": "tqr://doc/1", "ifMatchEtag": "\"etag-1\""}],
        ui_meta=[{"ui": {"resourceUri": "ui://panel/status"}}],
    )
    assert ext_ok["passed"] is True

    ext_bad = validate_mcp_extensions(
        capabilities={"extensions": {}},
        resource_writes=[{"uri": "tqr://doc/1"}],
        ui_meta=[{"ui": {"resourceUri": "javascript:alert(1)"}}],
    )
    assert ext_bad["passed"] is False
    assert len(ext_bad["errors"]) == 2
