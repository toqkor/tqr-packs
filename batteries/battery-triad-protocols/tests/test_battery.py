"""Automated test suite for battery-triad-protocols (QUIPU 2.1 + QLOOM 2.0 + ContextCodec)."""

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

from tqr_battery_triad_protocols.plugin import (  # noqa: E402
    BatteryTriadProtocolsPlugin,
    create_quipu_receipt,
    validate_context_codec_envelope,
    verify_qloom_weave,
    verify_quipu_chain,
    verify_quipu_schema_laws,
)


def test_pack_manifest_and_schema() -> None:
    manifest_path = REPO_ROOT / "pack.toml"
    info = load_pack_manifest(manifest_path)
    assert info.name == "battery-triad-protocols"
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
        enabled_batteries=["battery-triad-protocols"],
    )
    registry = PackRegistry.discover(cfg)
    assert registry.load_errors == []

    hub = PackBridgeHub(registry)
    assert any(tool["name"] == "battery_triad_check" for tool in hub.mcp_tools())

    rec = create_quipu_receipt("pack-test", {"ok": True})
    mcp = create_mcp_server(config=cfg, registry=registry)
    response: Any = asyncio.run(
        mcp.handle_jsonrpc(
            {
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {
                    "name": "battery_triad_check",
                    "arguments": {
                        "quipu_records": [rec],
                        "codec_envelope": "@codec id=generic-cnl version=1.0\ncheck:pack:B(core,ok)->seal\n",
                        "qloom_tasks": [
                            {"task_id": "a", "write_set": ["src/a.py"]},
                            {"task_id": "b", "write_set": ["src/b.py"]},
                        ],
                    },
                },
            }
        )
    )
    assert isinstance(response, dict)
    assert response["result"]["isError"] is False
    assert response["result"]["structuredContent"]["valid"] is True


def test_quipu_tamper_detection_and_schema_laws() -> None:
    r1 = create_quipu_receipt("step-1", {"v": 1})
    r2 = create_quipu_receipt("step-2", {"v": 2}, prev_hash=r1["record_hash"])
    assert verify_quipu_chain([r1, r2])["valid"] is True

    tampered = dict(r2)
    tampered["columns"] = {"subject": "step-2", "payload_sha256": "0" * 64}
    res = verify_quipu_chain([r1, tampered])
    assert res["valid"] is False
    assert any("mismatch" in err for err in res["errors"])

    schema_ok = verify_quipu_schema_laws(
        {
            "schema_version": "2.1",
            "tables": {
                "packs": {"primary_key": "id", "rows": [{"id": "p1"}]},
                "tasks": {
                    "primary_key": "id",
                    "foreign_keys": {"pack_id": "packs"},
                    "rows": [{"id": "t1", "pack_id": "p1"}],
                },
            },
        }
    )
    assert schema_ok["valid"] is True

    schema_bad = verify_quipu_schema_laws(
        {
            "schema_version": "2.1",
            "tables": {
                "packs": {"primary_key": "id", "rows": [{"id": "p1"}]},
                "tasks": {
                    "primary_key": "id",
                    "foreign_keys": {"pack_id": "packs"},
                    "rows": [{"id": "t1", "pack_id": "missing"}],
                },
            },
        }
    )
    assert schema_bad["valid"] is False
    assert any("QLAW_12_REF_INTEGRITY" in err for err in schema_bad["errors"])


def test_context_codec_and_qloom_rejections() -> None:
    bad_codec = validate_context_codec_envelope("missing header\ninvalid atom line")
    assert bad_codec["valid"] is False
    assert "missing_or_invalid_codec_header" in bad_codec["errors"]

    cycle = verify_qloom_weave(
        [
            {"task_id": "a", "depends_on": ["b"], "write_set": ["a.py"]},
            {"task_id": "b", "depends_on": ["a"], "write_set": ["b.py"]},
        ]
    )
    assert cycle["valid"] is False
    assert cycle["dag_valid"] is False

    conflict = verify_qloom_weave(
        [
            {"task_id": "a", "write_set": ["src/"]},
            {"task_id": "b", "write_set": ["src/mod.py"]},
        ]
    )
    assert conflict["valid"] is False
    assert conflict["bernstein_disjoint"] is False
    assert conflict["conflicts"][0]["conflict_type"] == "write_write"


def test_host_assets_budget_and_okf_frontmatter() -> None:
    plugin = BatteryTriadProtocolsPlugin()
    assets = plugin.register_host_assets()
    assert assets["pack"] == "battery-triad-protocols"
    assert "battery" not in assets
    for key in ("skills", "rules", "agents", "workflows", "hooks"):
        assert isinstance(assets[key], list)
    for rel in [*assets["skills"], *assets["rules"]]:
        asset_path = REPO_ROOT / rel
        assert asset_path.is_file()
        assert len(asset_path.read_text(encoding="utf-8")) <= 8000

    lines = plugin.register_factory_lines()
    assert lines[0]["line_id"] == "battery-triad-protocols-line"
    assert lines[0]["pack"] == "battery-triad-protocols"
    assert lines[0]["factory_spec"] == "factory.yaml"

    for doc_rel in (
        "SKILL.md",
        "skills/battery-triad-protocols/SKILL.md",
        "rules/battery-triad-protocols.md",
        "ccm/README.md",
    ):
        parsed = validate_okf_document((REPO_ROOT / doc_rel).read_text(encoding="utf-8"))
        assert parsed.valid is True, f"{doc_rel}: {parsed.errors}"
        assert parsed.frontmatter.get("verified") == []
        assert parsed.frontmatter.get("status") != "stable"

    rule_fm = validate_okf_document(
        (REPO_ROOT / "rules/battery-triad-protocols.md").read_text(encoding="utf-8")
    ).frontmatter
    assert rule_fm.get("trigger") == "model_decision"
    assert isinstance(rule_fm.get("globs"), str) and len(rule_fm["globs"].strip()) >= 1
    assert bool(rule_fm.get("description"))
