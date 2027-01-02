"""Tests for the artifacts public harness-pack/v1 domain pack."""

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

from tqr_domain_artifacts.plugin import (  # noqa: E402
    ARTIFACTS_PALACE_TUNNELS,
    MAX_HOOK_CHARS,
    ArtifactsPackPlugin,
    build_artifact_ledger,
    compute_merkle_root,
    search_artifacts_vault,
    validate_artifact_bundle,
    verify_ledger_integrity,
)


def _sample_docs() -> dict[str, str]:
    return {
        "spec.md": (
            "---\n"
            "type: Specification\n"
            "title: Alpha Spec\n"
            "status: stable\n"
            'generated: { by: "agent:author", at: "2026-12-24T12:00:00Z" }\n'
            'verified: [{ by: "agent:reviewer", at: "2026-12-24T12:05:00Z" }]\n'
            'stale_after: "2027-06-24"\n'
            "---\n\n# Alpha Spec\n\nConcrete requirement body.\n"
        ),
        "plan.md": (
            "---\n"
            "type: Plan\n"
            "title: Alpha Plan\n"
            "status: stable\n"
            'generated: { by: "agent:author", at: "2026-12-24T12:01:00Z" }\n'
            "verified: []\n"
            "---\n\n# Alpha Plan\n\nConcrete plan body.\n"
        ),
        "tasks.md": (
            "---\n"
            "type: Tasks\n"
            "title: Alpha Tasks\n"
            "status: review\n"
            'generated: { by: "agent:author", at: "2026-12-24T12:02:00Z" }\n'
            "verified: []\n"
            "---\n\n# Alpha Tasks\n\n- Complete verification.\n"
        ),
    }


def test_pack_manifest_and_schema() -> None:
    from tqr.sdk.pack_manifest import load_pack_manifest

    manifest_path = PACK_ROOT / "pack.toml"
    info = load_pack_manifest(manifest_path)
    assert info.name == "artifacts"
    assert info.version == "2.6.0"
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


def test_bundle_validation_and_self_verification_guard() -> None:
    valid_report = validate_artifact_bundle(_sample_docs())
    assert valid_report.valid is True
    assert valid_report.artifact_count == 3
    assert set(valid_report.stages_present) == {"spec", "plan", "tasks"}

    bad_docs = _sample_docs()
    bad_docs["spec.md"] = bad_docs["spec.md"].replace("agent:reviewer", "agent:author")
    bad_report = validate_artifact_bundle(bad_docs)
    assert bad_report.valid is False
    assert any("author != verifier" in err for err in bad_report.errors)

    incomplete = {"spec.md": _sample_docs()["spec.md"]}
    inc_report = validate_artifact_bundle(incomplete)
    assert inc_report.valid is False
    assert "plan" in inc_report.missing_stages
    assert "tasks" in inc_report.missing_stages


def test_ledger_merkle_integrity_detects_tampering() -> None:
    from tqr.kernel import get_kernel

    kernel = get_kernel(prefer_rust=False)
    for sample in ([], ["alpha"], ["alpha", "beta"], ["alpha", "beta", "gamma"]):
        assert compute_merkle_root(sample) == kernel.merkle_root(sample)

    docs = _sample_docs()
    ledger = build_artifact_ledger(docs)
    assert verify_ledger_integrity(ledger, docs)["valid"] is True

    tampered = dict(docs)
    tampered["plan.md"] = docs["plan.md"] + "\nUnexpected line.\n"
    diff = verify_ledger_integrity(ledger, tampered)
    assert diff["valid"] is False
    assert diff["modified"] == ["plan.md"]


def test_registry_discovery_mcp_palace_and_fastapi(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    from fastapi.testclient import TestClient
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
    assert registry.get_pack("artifacts") is not None

    hub = PackBridgeHub(registry)
    wings = hub.palace_wings()
    art_wing = next(w for w in wings if w["id"] == "artifacts")
    assert len(art_wing["tunnels"]) == len(ARTIFACTS_PALACE_TUNNELS) == 6
    vaults = hub.data_vaults()
    art_vault = next(v for v in vaults if v["vault_id"] == "artifacts-ledger-vault")
    assert art_vault["source_index"] == "experiences"
    assert art_vault["read_only"] is True
    assert art_vault["relative_path"] == "vaults/artifacts"
    assert len(hub.factory_lines()) >= 1
    assert len(hub.workflows()) >= 1

    fallback = search_artifacts_vault("sdd spec", legacy_root=tmp_path, config=cfg, registry=registry)
    assert fallback["mounted"] is False
    assert fallback["hits"] == []

    epic_dir = tmp_path / "epic"
    epic_dir.mkdir()
    for fname, body in _sample_docs().items():
        (epic_dir / fname).write_text(body, encoding="utf-8")

    assert cli_main(["artifacts", "status", "--json"], config=cfg, registry=registry) == 0
    assert json.loads(capsys.readouterr().out)["pack"] == "artifacts"
    assert cli_main(["artifacts", "ledger", str(epic_dir), "--json"], config=cfg, registry=registry) == 0
    led_out = json.loads(capsys.readouterr().out)
    assert cli_main(
        ["artifacts", "validate", str(epic_dir), "--expected-root", led_out["merkle_root"], "--json"],
        config=cfg,
        registry=registry,
    ) == 0
    assert json.loads(capsys.readouterr().out)["valid"] is True

    mcp = create_mcp_server(config=cfg, registry=registry)
    assert "artifacts_inspect" in mcp.tool_names()
    resp: Any = asyncio.run(
        mcp.handle_jsonrpc(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "artifacts_inspect",
                    "arguments": {"documents": _sample_docs()},
                },
            }
        )
    )
    assert resp["result"]["isError"] is False
    assert resp["result"]["structuredContent"]["valid"] is True

    app = create_app(config=cfg, registry=registry)
    client = TestClient(app)

    status_res = client.get("/api/v1/packs/artifacts/status")
    assert status_res.status_code == 200
    assert status_res.json()["pack"] == "artifacts"

    val_res = client.post(
        "/api/v1/packs/artifacts/validate",
        json={"documents": _sample_docs()},
    )
    assert val_res.status_code == 200
    assert val_res.json()["valid"] is True


def test_host_assets_stay_under_hook_budget() -> None:
    plugin = ArtifactsPackPlugin()
    assets = plugin.register_host_assets()
    assert assets["pack"] == "artifacts"
    assert assets["max_hook_chars"] == MAX_HOOK_CHARS
    assert {"pack", "skills", "rules", "agents", "workflows", "hooks"}.issubset(assets.keys())
    assert len(assets["skills"]) >= 1
    assert len(assets["rules"]) >= 1
    assert len(assets["workflows"]) >= 1
    for group in ("skills", "rules", "workflows"):
        for rel_path in assets[group]:
            assert isinstance(rel_path, str)
            full = PACK_ROOT / rel_path
            assert full.is_file(), f"Missing host asset: {rel_path}"
            assert len(full.read_text(encoding="utf-8")) <= MAX_HOOK_CHARS


def test_manual_and_artifacts_anchors_exist() -> None:
    manual = PACK_ROOT / "methodologies" / "agent_instructions_artifacts.md"
    assert manual.is_file()
    text = manual.read_text(encoding="utf-8")
    assert "status: draft" in text and "verified: []" in text
    for section in range(1, 9):
        assert f"## {section}." in text
    assert (PACK_ROOT / "README.md").is_file()
