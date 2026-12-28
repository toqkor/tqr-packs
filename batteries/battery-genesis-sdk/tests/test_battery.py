"""Pytest suite for battery-genesis-sdk."""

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

from tqr_battery_genesis_sdk import (  # noqa: E402
    GenesisSdkBatteryPlugin,
    check_manifest_conformance,
    scaffold_pack_preview,
)


def test_manifest_and_okf_skill() -> None:
    info = load_pack_manifest(REPO_ROOT / "pack.toml")
    assert info.name == "battery-genesis-sdk"
    assert info.tier == "battery"
    assert info.protocol == "harness-pack/v1.1"
    assert info.allow_public_release is True
    assert info.max_hook_chars <= 8000

    for doc_rel in (
        "SKILL.md",
        "skills/battery-genesis-sdk/SKILL.md",
        "rules/battery-genesis-sdk.md",
        "ccm/README.md",
    ):
        okf = validate_okf_document((REPO_ROOT / doc_rel).read_text(encoding="utf-8"))
        assert okf.valid is True, f"{doc_rel}: {okf.errors}"
        assert okf.frontmatter.get("status") != "stable"

    rule_fm = validate_okf_document(
        (REPO_ROOT / "rules/battery-genesis-sdk.md").read_text(encoding="utf-8")
    ).frontmatter
    assert rule_fm.get("trigger") == "model_decision"
    assert isinstance(rule_fm.get("globs"), str) and len(rule_fm["globs"].strip()) >= 1
    assert bool(rule_fm.get("description"))


def test_pack_registry_mount_and_mcp_scaffold_preview() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        cfg_dir = Path(tmp) / "config"
        cfg = dataclasses.replace(
            load_config(config_dir=cfg_dir),
            packs_search_paths=[REPO_ROOT],
            enabled_batteries=["battery-genesis-sdk"],
        )
        registry = PackRegistry.discover(cfg)
        assert registry.load_errors == []
        assert registry.get_pack("battery-genesis-sdk") is not None

        server = create_mcp_server(config=cfg, registry=registry)
        assert "battery_genesis_scaffold_preview" in server.tool_names()

        resp = asyncio.run(
            server.handle_jsonrpc(
                {
                    "jsonrpc": "2.0",
                    "id": 31,
                    "method": "tools/call",
                    "params": {
                        "name": "battery_genesis_scaffold_preview",
                        "arguments": {"name": "battery-metrics", "tier": "battery"},
                    },
                }
            )
        )
        assert isinstance(resp, dict)
        assert resp["result"]["isError"] is False
        content = resp["result"]["structuredContent"]
        assert content["conformance"]["valid"] is True
        assert content["module_package"] == "tqr_battery_metrics"
        assert content["mutated_disk"] is False


def test_conformance_guards_private_quarantine_and_clean_002() -> None:
    private_preview = scaffold_pack_preview("internal-ledger", tier="private")
    assert private_preview["dist_name"] == "tqr-private-internal-ledger"
    assert private_preview["module_package"] == "tqr_private_internal_ledger"
    assert private_preview["entry_module"] == "tqr_private_internal_ledger.plugin:InternalLedgerPrivatePlugin"
    assert private_preview["private_quarantined"] is True
    assert private_preview["allow_public_release"] is False
    assert private_preview["conformance"]["valid"] is True
    assert 'name = "tqr-private-internal-ledger"' in private_preview["files"]["pyproject.toml"]
    assert "Private :: Do Not Upload" in private_preview["files"]["pyproject.toml"]
    assert "private_quarantined = true" in private_preview["files"]["pack.toml"]
    assert "allow_public_release = false" in private_preview["files"]["pack.toml"]

    public_preview = scaffold_pack_preview("analytics", tier="public")
    assert public_preview["dist_name"] == "tqr-domain-analytics"
    assert public_preview["module_package"] == "tqr_domain_analytics"
    assert public_preview["private_quarantined"] is False
    assert public_preview["allow_public_release"] is True
    assert public_preview["conformance"]["valid"] is True

    bad_manifest = {
        "pack_protocol": "harness-pack/v1",
        "name": "bad-pack",
        "version": "1.0.0",
        "tier": "private",
        "allow_public_release": True,
        "max_hook_chars": 9001,
        "entry_module": "tqr_pack_bad.plugin:BadPlugin",
    }
    report = check_manifest_conformance(bad_manifest)
    assert report["valid"] is False
    joined = " ".join(report["errors"])
    assert "allow_public_release = false" in joined
    assert "max_hook_chars" in joined
    assert "CLEAN-002" in joined

    # Tier-boundary CLEAN-002 checks: private pack cannot use tqr_domain_*, public cannot use tqr_private_*.
    private_domain_collision = check_manifest_conformance(
        {
            "pack_protocol": "harness-pack/v1",
            "name": "secret-ops",
            "version": "1.0.0",
            "tier": "private",
            "private_quarantined": True,
            "allow_public_release": False,
            "entry_module": "tqr_domain_secret_ops.plugin:SecretOpsPlugin",
        }
    )
    assert private_domain_collision["valid"] is False
    assert any("CLEAN-002" in err for err in private_domain_collision["errors"])

    public_private_collision = check_manifest_conformance(
        {
            "pack_protocol": "harness-pack/v1",
            "name": "public-tools",
            "version": "1.0.0",
            "tier": "public",
            "private_quarantined": False,
            "allow_public_release": True,
            "entry_module": "tqr_private_public_tools.plugin:ToolsPlugin",
        }
    )
    assert public_private_collision["valid"] is False
    assert any("CLEAN-002" in err for err in public_private_collision["errors"])


def test_host_assets_respect_8000_char_ceiling() -> None:
    plugin = GenesisSdkBatteryPlugin()
    assets = plugin.register_host_assets()
    assert assets["pack"] == "battery-genesis-sdk"
    assert "battery" not in assets
    for key in ("skills", "rules", "agents", "workflows", "hooks"):
        assert isinstance(assets[key], list)

    lines = plugin.register_factory_lines()
    assert lines[0]["line_id"] == "battery-genesis-sdk-line"
    assert lines[0]["pack"] == "battery-genesis-sdk"
    assert lines[0]["factory_spec"] == "factory.yaml"

    v11_check = check_manifest_conformance(
        {
            "pack_protocol": "harness-pack/v1.1",
            "name": "sample-v11",
            "version": "2.0.0",
            "tier": "public",
            "entry_module": "tqr_domain_sample_v11.plugin:SamplePlugin",
        }
    )
    assert v11_check["valid"] is True
    assert v11_check["warnings"] == []

    for rel in ("skills/battery-genesis-sdk/SKILL.md", "rules/battery-genesis-sdk.md"):
        content = (REPO_ROOT / rel).read_text(encoding="utf-8")
        assert 0 < len(content) <= 8000


def test_private_quarantined_battery_scaffolding_and_clean_002() -> None:
    from tqr_battery_genesis_sdk.plugin import _validate_entry_module

    priv_bat = scaffold_pack_preview(
        "battery-internal-ops",
        tier="battery",
        version="2.4.0",
        brand_slug="acme",
        private_quarantined=True,
    )
    assert priv_bat["module_package"] == "acme_private_battery_internal_ops"
    assert priv_bat["entry_module"] == "acme_private_battery_internal_ops.plugin:InternalOpsBatteryPlugin"
    assert priv_bat["archetype"] == "harness-battery-private-quarantined"
    assert priv_bat["private_quarantined"] is True
    assert priv_bat["allow_public_release"] is False
    assert priv_bat["conformance"]["valid"] is True
    assert "archetype: harness-battery-private-quarantined" in priv_bat["files"]["factory.yaml"]
    assert "Private :: Do Not Upload" in priv_bat["files"]["pyproject.toml"]
    assert "private_quarantined = true" in priv_bat["files"]["pack.toml"]
    assert "allow_public_release = false" in priv_bat["files"]["pack.toml"]

    # Direct _validate_entry_module checks: private_quarantined=True permits _private_battery_,
    # while private_quarantined=False rejects _private_ with CLEAN-002.
    errs_ok: list[str] = []
    _validate_entry_module(
        "acme_private_battery_internal_ops.plugin:InternalOpsBatteryPlugin",
        "battery",
        errs_ok,
        private_quarantined=True,
    )
    assert errs_ok == []

    errs_bad: list[str] = []
    _validate_entry_module(
        "acme_private_battery_internal_ops.plugin:InternalOpsBatteryPlugin",
        "battery",
        errs_bad,
        private_quarantined=False,
    )
    assert any("CLEAN-002" in err for err in errs_bad)

    # Check manifest conformance and MCP schema + call with private_quarantined=True.
    bad_public_battery = check_manifest_conformance(
        {
            "pack_protocol": "harness-pack/v1.1",
            "name": "battery-public-tools",
            "version": "1.0.0",
            "tier": "battery",
            "private_quarantined": False,
            "allow_public_release": True,
            "entry_module": "tqr_private_battery_tools.plugin:ToolsPlugin",
        }
    )
    assert bad_public_battery["valid"] is False
    assert any("CLEAN-002" in err for err in bad_public_battery["errors"])

    with tempfile.TemporaryDirectory() as tmp:
        cfg = dataclasses.replace(
            load_config(config_dir=Path(tmp) / "config"),
            packs_search_paths=[REPO_ROOT],
            enabled_batteries=["battery-genesis-sdk"],
        )
        registry = PackRegistry.discover(cfg)
        server = create_mcp_server(config=cfg, registry=registry)
        resp = asyncio.run(
            server.handle_jsonrpc(
                {
                    "jsonrpc": "2.0",
                    "id": 42,
                    "method": "tools/call",
                    "params": {
                        "name": "battery_genesis_scaffold_preview",
                        "arguments": {
                            "name": "battery-internal-ops",
                            "tier": "battery",
                            "private_quarantined": True,
                        },
                    },
                }
            )
        )
        assert isinstance(resp, dict)
        assert resp["result"]["isError"] is False
        sc = resp["result"]["structuredContent"]
        assert sc["module_package"] == "tqr_private_battery_internal_ops"
        assert sc["allow_public_release"] is False
        assert sc["archetype"] == "harness-battery-private-quarantined"
        assert sc["conformance"]["valid"] is True
