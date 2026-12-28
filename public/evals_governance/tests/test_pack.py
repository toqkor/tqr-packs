"""Comprehensive unit and integration tests for evals_governance pack."""

from __future__ import annotations

import asyncio
import json
import sys
import tempfile
import tomllib
from pathlib import Path
from typing import Any

import pytest

PACK_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PACK_ROOT / "src"
CORE_SRC = PACK_ROOT.parents[2] / "tqr-core" / "src"

for candidate in (SRC_DIR, CORE_SRC):
    if candidate.is_dir() and str(candidate) not in sys.path:
        sys.path.insert(0, str(candidate))

from tqr_domain_evals_governance.plugin import (  # noqa: E402
    EVALS_GOVERNANCE_PALACE_TUNNELS,
    MAX_HOOK_CHARS,
    PACK_NAME,
    PACK_PROTOCOL,
    PACK_VERSION,
    EvalsGovernancePackPlugin,
    check_canary_drift,
    compute_merkle_root,
    evaluate_goodhart_and_risk_tier,
    search_evals_vault,
    verify_sealed_holdout,
)


def test_pack_manifest_and_assets_within_ceiling() -> None:
    manifest = tomllib.loads((PACK_ROOT / "pack.toml").read_text(encoding="utf-8"))
    assert manifest["pack_protocol"] == PACK_PROTOCOL
    assert manifest["name"] == PACK_NAME
    assert manifest["version"] == PACK_VERSION
    assert manifest["tier"] == "public"
    assert manifest["private_quarantined"] is False
    assert manifest["allow_public_release"] is True
    assert manifest["max_hook_chars"] <= MAX_HOOK_CHARS

    plugin = EvalsGovernancePackPlugin()
    assets = plugin.register_host_assets()
    assert {"pack", "skills", "rules", "agents", "workflows", "hooks"}.issubset(assets.keys())
    for rel_path in assets["skills"] + assets["rules"]:
        full = PACK_ROOT / rel_path
        assert full.is_file(), f"Missing host asset: {rel_path}"
        assert len(full.read_text(encoding="utf-8")) <= MAX_HOOK_CHARS

    ccm_text = (PACK_ROOT / "ccm" / "README.md").read_text(encoding="utf-8")
    assert len(ccm_text) <= 2500


def test_sealed_holdout_canary_and_goodhart_rules() -> None:
    from tqr.kernel import get_kernel

    kernel = get_kernel(prefer_rust=False)
    for sample in ([], ["leaf-a"], ["leaf-a", "leaf-b"], ["leaf-a", "leaf-b", "leaf-c"]):
        assert compute_merkle_root(sample) == kernel.merkle_root(sample)

    cases = [{"id": "c1", "prompt": "verify", "answer": "ok"}]
    initial = verify_sealed_holdout("suite-alpha", cases)
    assert initial["integrity_verified"] is True
    assert len(initial["computed_sha256"]) == 64
    assert len(initial["merkle_root"]) == 64

    tampered = verify_sealed_holdout(
        "suite-alpha",
        [{"id": "c1", "prompt": "verify", "answer": "modified"}],
        expected_sha256=initial["computed_sha256"],
    )
    assert tampered["integrity_verified"] is False
    assert tampered["tampered"] is True

    drift = check_canary_drift(
        "accuracy",
        baseline_mean=0.95,
        baseline_std=0.01,
        observed=0.90,
        z_threshold=2.5,
    )
    assert drift["drift_detected"] is True
    assert drift["severity"] == "critical"
    assert drift["passed"] is False

    self_verify = evaluate_goodhart_and_risk_tier(
        author_id="agent-a",
        verifier_id="agent-a",
        proxy_score=0.95,
        holdout_score=0.94,
    )
    assert self_verify["author_verifier_separated"] is False
    assert self_verify["passed"] is False

    goodhart = evaluate_goodhart_and_risk_tier(
        author_id="agent-a",
        verifier_id="agent-b",
        proxy_score=0.98,
        holdout_score=0.65,
        autonomy_level="autonomous",
        irreversible_action=True,
    )
    assert goodhart["goodhart_gaming_detected"] is True
    assert goodhart["risk_tier"] == "high"
    assert goodhart["requires_human_oversight"] is True
    assert goodhart["passed"] is False


def test_registry_mcp_and_fastapi_routes(capsys: pytest.CaptureFixture[str]) -> None:
    from fastapi.testclient import TestClient
    from tqr.cli.main import main as cli_main
    from tqr.config import load_config
    from tqr.mcp.server import create_mcp_server
    from tqr.sdk.bridges import PackBridgeHub
    from tqr.sdk.registry import PackRegistry
    from tqr.server.app import create_app

    with tempfile.TemporaryDirectory(prefix="tqr_evals_test_") as tmp:
        tmp_path = Path(tmp)
        cfg = load_config(config_dir=tmp_path / "cfg")
        cfg.data_dir = tmp_path / "absent_data"
        cfg.packs_search_paths = [PACK_ROOT]
        registry = PackRegistry.discover(cfg)
        assert registry.load_errors == []

        hub = PackBridgeHub(registry)
        vaults = hub.data_vaults()
        ev_vault = next(v for v in vaults if v["vault_id"] == "evals-governance-vault")
        assert ev_vault["source_index"] == "experiences"
        assert ev_vault["read_only"] is True
        assert ev_vault["relative_path"] == "vaults/evals_governance"

        fallback = search_evals_vault("canary drift", legacy_root=tmp_path, config=cfg, registry=registry)
        assert fallback["mounted"] is False
        assert fallback["hits"] == []

        assert cli_main(["eval", "status", "--json"], config=cfg, registry=registry) == 0
        assert json.loads(capsys.readouterr().out)["pack"] == PACK_NAME
        assert (
            cli_main(
                [
                    "eval",
                    "canary",
                    "--metric",
                    "acc",
                    "--mean",
                    "0.95",
                    "--std",
                    "0.01",
                    "--observed",
                    "0.95",
                    "--json",
                ],
                config=cfg,
                registry=registry,
            )
            == 0
        )
        assert json.loads(capsys.readouterr().out)["passed"] is True
        assert (
            cli_main(
                [
                    "eval",
                    "rubric",
                    "--author",
                    "a1",
                    "--verifier",
                    "v2",
                    "--proxy",
                    "0.91",
                    "--holdout",
                    "0.89",
                    "--json",
                ],
                config=cfg,
                registry=registry,
            )
            == 0
        )
        assert json.loads(capsys.readouterr().out)["passed"] is True

        mcp = create_mcp_server(config=cfg, registry=registry)
        assert "evals_audit" in mcp.tool_names()
        assert "evals_canary_check" in mcp.tool_names()

        mcp_resp = asyncio.run(
            mcp.handle_jsonrpc(
                {
                    "jsonrpc": "2.0",
                    "id": 3,
                    "method": "tools/call",
                    "params": {
                        "name": "evals_canary_check",
                        "arguments": {
                            "metric_name": "latency_p95",
                            "baseline_mean": 100.0,
                            "baseline_std": 5.0,
                            "observed": 104.0,
                        },
                    },
                }
            )
        )
        assert isinstance(mcp_resp, dict)
        assert mcp_resp["result"]["isError"] is False
        structured: dict[str, Any] = mcp_resp["result"]["structuredContent"]
        assert structured["passed"] is True

        app = create_app(config=cfg, registry=registry)
        client = TestClient(app)

        assert client.get("/api/v1/packs/evals-governance/status").status_code == 200

        ver_http = client.post(
            "/api/v1/packs/evals-governance/verify",
            json={
                "suite_id": "s1",
                "cases": [{"id": "1", "expected": "pass"}],
                "author_id": "builder-1",
                "verifier_id": "verifier-2",
                "proxy_score": 0.90,
                "holdout_score": 0.88,
            },
        )
        assert ver_http.status_code == 200
        assert ver_http.json()["passed"] is True

        can_http = client.post(
            "/api/v1/packs/evals-governance/canary",
            json={
                "metric_name": "error_rate",
                "baseline_mean": 0.01,
                "baseline_std": 0.002,
                "observed": 0.025,
                "z_threshold": 2.5,
            },
        )
        assert can_http.status_code == 200
        assert can_http.json()["canary"]["drift_detected"] is True

        wings = client.get("/api/v1/palace/wings").json()["wings"]
        assert any(w["id"] == PACK_NAME for w in wings)

        tunnels = client.get("/api/v1/palace/tunnels").json()["tunnels"]
        tunnel_ids = {t["id"] for t in tunnels}
        assert {t["id"] for t in EVALS_GOVERNANCE_PALACE_TUNNELS}.issubset(tunnel_ids)


def test_manual_and_evals_anchors_exist() -> None:
    manual = PACK_ROOT / "methodologies" / "agent_instructions_evals_governance.md"
    assert manual.is_file()
    text = manual.read_text(encoding="utf-8")
    assert "status: draft" in text and "verified: []" in text
    for section in range(1, 9):
        assert f"## {section}." in text
    for tunnel in EVALS_GOVERNANCE_PALACE_TUNNELS:
        for node_key in ("node_a", "node_b"):
            node = str(tunnel[node_key])
            if node.startswith("domains/evals_governance/"):
                rel = node[len("domains/evals_governance/") :]
                assert (PACK_ROOT / rel).is_file(), f"Missing evals anchor: {rel}"


def test_v250_eval_pipeline_pass_k_kappa_and_trace_to_eval() -> None:
    from tqr_domain_evals_governance import (
        RUBRIC_JUDGE_TEMPLATES,
        EvalSampleResult,
        compare_case_level_regressions,
        compute_cohens_kappa,
        compute_pass_at_k,
        compute_pass_power_k,
        convert_failed_trace_to_eval_case,
        evaluate_rolling_trace_alert,
        run_eval_suite,
    )

    assert set(RUBRIC_JUDGE_TEMPLATES) == {"closed_qa", "factual_grounding", "criteria_rubric"}
    assert compute_pass_at_k(4, 2, 2) == round(1.0 - (1 / 6), 6)
    pw = compute_pass_power_k(4, 2, 3)
    assert pw["pass_power_k"] == 0.125
    assert pw["consistent_wrong_detected"] is True

    suite = run_eval_suite(
        [{"id": "c1", "expected": "42"}, {"id": "c2", "expected": "ok"}],
        lambda case: EvalSampleResult(output=str(case["expected"]), passed=True, score=1.0),
        k_trials=2,
    )
    assert suite["overall_pass_rate"] == 1.0
    assert suite["consistent_wrong_cases"] == []

    reg = compare_case_level_regressions(
        [{"id": "a", "passed": True}, {"id": "b", "passed": False}],
        [{"id": "a", "passed": False}, {"id": "b", "passed": True}],
    )
    assert reg["passed"] is False
    assert reg["masked_by_aggregate_average"] is True
    assert reg["regressions"] == ["a"]

    kap = compute_cohens_kappa(["PASS", "FAIL", "PASS", "PASS", "FAIL"], ["PASS", "FAIL", "PASS", "PASS", "FAIL"])
    assert kap["kappa"] == 1.0
    assert kap["calibrated"] is True

    alert = evaluate_rolling_trace_alert([0.70, 0.72, 0.74], floor=0.80, baseline_mean=0.90, max_drop=0.10)
    assert alert["passed"] is False
    assert len(alert["alerts"]) == 2

    reg_case = convert_failed_trace_to_eval_case(
        {
            "trace_id": "tr-7",
            "input": "Contact user@example.com with sk-secret1234567890",
            "failure_reason": "timeout",
        }
    )
    assert reg_case["id"] == "reg-tr-7"
    assert "[REDACTED]" in reg_case["input"]
    assert "sk-secret" not in reg_case["input"]

