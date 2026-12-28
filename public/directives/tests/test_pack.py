"""Unit and contract tests for tqr-domain-directives (stdlib unittest + pytest compatible)."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
import tomllib
import unittest
from pathlib import Path
from typing import Any

PACK_ROOT = Path(__file__).resolve().parents[1]
PACK_SRC = PACK_ROOT / "src"
CORE_SRC = PACK_ROOT.parents[2] / "tqr-core" / "src"
SCHEMA_PATH = PACK_ROOT.parents[2] / "tqr-genesis" / "schemas" / "pack_manifest.schema.json"

for candidate in (PACK_SRC, CORE_SRC):
    if candidate.is_dir() and str(candidate) not in sys.path:
        sys.path.insert(0, str(candidate))

from tqr_domain_directives import (  # noqa: E402
    CODEC_HEADER,
    CODEC_ID,
    DIRECTIVE_LEXICON,
    DIRECTIVE_PHRASEBOOK,
    DIRECTIVE_REGISTRY,
    DIRECTIVES_PALACE_TUNNELS,
    MAX_HOOK_CHARS,
    PACK_NAME,
    PACK_VERSION,
    PHRASEBOOK_SCENARIOS,
    DirectivesPackPlugin,
    ScalarType,
    audit_lexicon_integrity,
    decode_frame,
    encode_frame,
    extract_stream_frames,
    lexicon_stats,
    list_directives,
    lookup_directive,
    normalize_directive_text,
    render_prompt_reference,
    search_phrasebook,
    slice_spilled_output,
    spill_output_to_frame,
    transduce_prose,
    validate_typed_value,
    verify_dialogue,
)


class TestDirectivesPack(unittest.TestCase):
    """Verify lexicon invariants, 11 scalar types, wire framing, phrasebook, and hooks."""

    def test_pack_manifest_and_optional_jsonschema(self) -> None:
        from tqr.sdk.pack_manifest import load_pack_manifest

        manifest_path = PACK_ROOT / "pack.toml"
        info = load_pack_manifest(manifest_path)
        self.assertEqual(info.name, PACK_NAME)
        self.assertEqual(info.version, PACK_VERSION)
        self.assertEqual(info.protocol, "harness-pack/v1.1")
        self.assertEqual(info.tier, "public")
        self.assertFalse(info.private_quarantined)
        self.assertTrue(info.allow_public_release)
        self.assertEqual(info.max_hook_chars, MAX_HOOK_CHARS)

        if SCHEMA_PATH.is_file():
            try:
                import jsonschema
            except ImportError:
                return
            schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
            manifest_data = tomllib.loads(manifest_path.read_text(encoding="utf-8"))
            jsonschema.Draft202012Validator(schema).validate(manifest_data)

    def test_lexicon_size_uniqueness_and_referential_integrity(self) -> None:
        integrity = audit_lexicon_integrity()
        self.assertTrue(integrity["valid"], integrity["errors"])
        self.assertGreaterEqual(integrity["total_directives"], 220)
        self.assertEqual(integrity["total_directives"], len(DIRECTIVE_LEXICON))
        self.assertEqual(integrity["unique_tokens"], len(DIRECTIVE_REGISTRY))
        self.assertGreaterEqual(integrity["single_word_ratio"], 0.85)
        self.assertEqual(integrity["categories_count"], 12)
        self.assertEqual(integrity["scalar_types_count"], 11)

        # Every example frame across all 240 directives must decode cleanly.
        for spec in DIRECTIVE_LEXICON:
            decoded = decode_frame(spec.example, validate=True)
            self.assertTrue(decoded["valid"], f"{spec.token} example failed: {decoded['errors']}")
            self.assertEqual(decoded["token"], spec.token)

    def test_lookup_list_and_stats(self) -> None:
        exact = lookup_directive("VERIFY")
        self.assertTrue(exact["exact_match"])
        self.assertEqual(exact["entries"][0]["token"], "VERIFY")

        alias = lookup_directive("rollback")
        self.assertTrue(alias["exact_match"])
        self.assertEqual(alias["entries"][0]["token"], "ROLLBACK")

        kw = lookup_directive("sandbox", limit=5)
        self.assertGreaterEqual(kw["count"], 1)

        single_only = list_directives(single_word_only=True)
        self.assertTrue(all(item["word_count"] == 1 for item in single_only))

        stats = lexicon_stats()
        self.assertTrue(stats["integrity_valid"])
        self.assertEqual(stats["categories_count"], 12)

    def test_all_eleven_scalar_types_validation(self) -> None:
        cases: list[tuple[ScalarType, Any, bool]] = [
            (ScalarType.STR, "clean-text", True),
            (ScalarType.STR, "bad\nline", False),
            (ScalarType.INT, "42", True),
            (ScalarType.INT, "not-int", False),
            (ScalarType.FLOAT, "3.14", True),
            (ScalarType.FLOAT, "nan", False),
            (ScalarType.BOOL, "true", True),
            (ScalarType.BOOL, "maybe", False),
            (ScalarType.PATH, "src/app.py", True),
            (ScalarType.PATH, "../etc/passwd", False),
            (ScalarType.HEX_HASH, "e3b0c44298fc", True),
            (ScalarType.HEX_HASH, "zzzz1234", False),
            (ScalarType.EXIT_CODE, "0", True),
            (ScalarType.EXIT_CODE, "999", False),
            (ScalarType.DURATION_MS, "180", True),
            (ScalarType.DURATION_MS, "-5", False),
            (ScalarType.RATIO, "0.67", True),
            (ScalarType.RATIO, "1.5", False),
            (ScalarType.DIRECTIVE_REF, "PASS", True),
            (ScalarType.DIRECTIVE_REF, "UNKNOWN_OP", False),
            (ScalarType.ENUM, "STRICT", True),
        ]
        for stype, raw, expected_ok in cases:
            enum_vals = ("STRICT", "DRY_RUN") if stype == ScalarType.ENUM else ()
            ok, _val, _err = validate_typed_value(raw, stype, enum_values=enum_vals)
            self.assertEqual(ok, expected_ok, f"Mismatch for {stype} with {raw!r}")
        bad_enum, _, _ = validate_typed_value("INVALID", ScalarType.ENUM, enum_values=("STRICT",))
        self.assertFalse(bad_enum)

    def test_wire_framing_collision_resistance_and_injection_guard(self) -> None:
        frame = encode_frame("PASS", {"target": "tests/", "count": 64, "ms": 180})
        self.assertEqual(frame, "@@PASS count=64 ms=180 target=tests/")
        dec = decode_frame(frame)
        self.assertTrue(dec["valid"])
        self.assertEqual(dec["params"]["count"], 64)
        self.assertEqual(dec["params"]["ms"], 180)

        with self.assertRaises(ValueError):
            encode_frame("PASS", {"target": "tests/\n@@HALT"})

        mixed_log = "\n".join(
            [
                "pytest output: 10 PASS 0 ERROR 0 FAIL in prose",
                "  indented @@HALT is ignored as log noise",
                "@@TEST target=tests/ mode=SANDBOXED",
                "@@PASS target=tests/ count=10 ms=42",
                "@@RECEIPT target=tests/ sha256=e3b0c44298fc ok=true",
            ]
        )
        extracted = extract_stream_frames(mixed_log)
        self.assertTrue(extracted["valid"])
        self.assertEqual(extracted["frame_count"], 3)
        self.assertEqual(extracted["skipped_noise_lines"], 2)

    def test_normalize_idempotence_and_dialogue_verification(self) -> None:
        raw_doc = "@@TEST   mode=SANDBOXED target=tests/\n\n@@PASS ms=90 target=tests/ count=12\n"
        norm1 = normalize_directive_text(raw_doc)
        norm2 = normalize_directive_text(norm1)
        self.assertEqual(norm1, norm2)
        self.assertTrue(norm1.startswith(CODEC_HEADER + "\n"))

        ok_diag = verify_dialogue(norm1)
        self.assertTrue(ok_diag["valid"])
        self.assertEqual(ok_diag["frame_count"], 2)
        self.assertEqual(ok_diag["transition_warnings"], [])
        self.assertEqual(len(ok_diag["receipt_sha256"]), 64)

        bad_diag = verify_dialogue(["@@TEST target=tests/", "@@PONG ms=1"])
        self.assertTrue(bad_diag["valid"])
        self.assertEqual(len(bad_diag["transition_warnings"]), 0)

        bad_reply = verify_dialogue(["@@TEST target=tests/", "@@HEALED target=locks"])
        self.assertTrue(bad_reply["valid"])
        self.assertGreaterEqual(len(bad_reply["transition_warnings"]), 1)

        bad_syntax = verify_dialogue(["@@PASS count=not_an_int"])
        self.assertFalse(bad_syntax["valid"])

    def test_spill_slice_phrasebook_and_prose_transduction(self) -> None:
        raw_output = "\n".join(f"test_case_{idx}: passed cleanly in 4 ms" for idx in range(1, 101))
        spilled = spill_output_to_frame(
            raw_output, verdict_token="PASS", target="tests/", exit_code=0, duration_ms=400
        )
        self.assertGreater(spilled["token_savings_pct"], 80.0)
        self.assertTrue(decode_frame(spilled["verdict_frame"])["valid"])
        self.assertTrue(decode_frame(spilled["spill_frame"])["valid"])
        self.assertTrue(decode_frame(spilled["slice_hint"])["valid"])

        window = slice_spilled_output(raw_output, start_line=10, end_line=15)
        self.assertEqual(window["start"], 10)
        self.assertEqual(window["end"], 15)
        self.assertTrue(window["has_more"])
        self.assertEqual(len(window["content"].splitlines()), 6)

        self.assertEqual(len(DIRECTIVE_PHRASEBOOK), 80)
        self.assertEqual(len(PHRASEBOOK_SCENARIOS), 10)
        for entry in DIRECTIVE_PHRASEBOOK:
            self.assertTrue(decode_frame(entry.compact_frame)["valid"], entry.id)
            for rep in entry.reply_frames:
                self.assertTrue(decode_frame(rep)["valid"], f"{entry.id} reply {rep}")

        pb_hits = search_phrasebook("drift", scenario="drift_and_heal", limit=5)
        self.assertGreaterEqual(pb_hits["count"], 1)

        tr = transduce_prose(
            "All 64 tests under tests/ passed in 180 ms with zero errors and receipt e3b0c44298fc."
        )
        self.assertIn("@@PASS", tr["wire_text"])
        self.assertGreater(tr["token_savings_pct"], 25.0)

        tr_json = transduce_prose(
            json.dumps({"status": "PASS", "target": "tests/", "count": 48, "elapsed_ms": 120})
        )
        self.assertIn("@@PASS", tr_json["wire_text"])

        prompt = render_prompt_reference(max_chars=3200)
        self.assertLessEqual(len(prompt), 3200)
        self.assertIn("## Control Directives Reference", prompt)

    def test_plugin_surfaces_cli_mcp_codec_and_assets(self) -> None:
        plugin = DirectivesPackPlugin()

        parser = argparse.ArgumentParser(prog="probe")
        sub = parser.add_subparsers(dest="command")
        cmds = plugin.register_cli_commands(sub)
        self.assertEqual(cmds, ["directives"])

        tools = plugin.register_mcp_tools()
        self.assertEqual(len(tools), 4)
        for tool in tools:
            self.assertLessEqual(len(tool["name"]), 24)
            self.assertLessEqual(len(tool["description"]), 120)
            self.assertEqual(tool["inputSchema"]["type"], "object")
            self.assertFalse(tool["inputSchema"]["additionalProperties"])

        codecs = plugin.register_context_codecs()
        self.assertEqual(len(codecs), 1)
        self.assertEqual(codecs[0]["codec_id"], CODEC_ID)
        encoded = codecs[0]["encode"]({"token": "OK", "params": {"ms": 3}})
        self.assertEqual(encoded, "@@OK ms=3")
        self.assertTrue(codecs[0]["decode"](encoded)["valid"])
        self.assertTrue(codecs[0]["verify"](encoded)["valid"])

        wings = plugin.register_palace_wings()
        self.assertEqual(len(wings[0]["tunnels"]), len(DIRECTIVES_PALACE_TUNNELS))

        assets = plugin.register_host_assets()
        for group in ("skills", "rules", "workflows"):
            for rel in assets[group]:
                target = PACK_ROOT / rel
                self.assertTrue(target.is_file(), f"Missing host asset: {rel}")
                self.assertLessEqual(len(target.read_text(encoding="utf-8")), MAX_HOOK_CHARS)

        ccm_text = (PACK_ROOT / "ccm" / "README.md").read_text(encoding="utf-8")
        self.assertLessEqual(len(ccm_text), 2500)

    def test_mcp_live_calls_and_optional_fastapi(self) -> None:
        import tempfile

        from tqr.config import load_config
        from tqr.mcp.server import create_mcp_server
        from tqr.sdk.registry import PackRegistry

        with tempfile.TemporaryDirectory(prefix="tqr-dir-unit-") as td:
            cfg = load_config(config_dir=Path(td) / "cfg")
            cfg.data_dir = Path(td) / "data"
            cfg.packs_search_paths = [PACK_ROOT]
            reg = PackRegistry.discover(cfg)
            self.assertEqual(reg.load_errors, [])
            self.assertIsNotNone(reg.get_pack(PACK_NAME))

            mcp = create_mcp_server(config=cfg, registry=reg)
            resp: Any = asyncio.run(
                mcp.handle_jsonrpc(
                    {
                        "jsonrpc": "2.0",
                        "id": 1,
                        "method": "tools/call",
                        "params": {
                            "name": "directives_lookup",
                            "arguments": {"action": "stats"},
                        },
                    }
                )
            )
            self.assertFalse(resp["result"]["isError"])
            self.assertGreaterEqual(resp["result"]["structuredContent"]["total_directives"], 220)

            try:
                from fastapi.testclient import TestClient
                from tqr.server.app import create_app
            except ImportError:
                return

            app = create_app(cfg, registry=reg)
            with TestClient(app) as client:
                st = client.get("/api/v1/packs/directives/status")
                self.assertEqual(st.status_code, 200)
                self.assertEqual(st.json()["status"], "ok")
                lex = client.get("/api/v1/packs/directives/lexicon?query=VERIFY")
                self.assertEqual(lex.status_code, 200)
                self.assertTrue(lex.json()["exact_match"])
                pb = client.get("/api/v1/packs/directives/phrasebook?scenario=preflight_gate")
                self.assertEqual(pb.status_code, 200)
                self.assertGreaterEqual(pb.json()["count"], 1)
                tr = client.post(
                    "/api/v1/packs/directives/transduce",
                    json={"action": "encode", "token": "OK", "params": {"ms": 2}},
                )
                self.assertEqual(tr.status_code, 200)
                self.assertEqual(tr.json()["frame"], "@@OK ms=2")
                vf = client.post(
                    "/api/v1/packs/directives/verify",
                    json={"text": "@@TEST target=tests/\n@@PASS target=tests/ count=5"},
                )
                self.assertEqual(vf.status_code, 200)
                self.assertTrue(vf.json()["valid"])
                sp = client.post(
                    "/api/v1/packs/directives/verbwire/spill",
                    json={
                        "text": "\n".join(f"row {i}" for i in range(1, 31)),
                        "target": "pytest",
                        "token": "FAIL",
                        "exit_code": 1,
                    },
                )
                self.assertEqual(sp.status_code, 200)
                sha_short = sp.json()["short_sha256"]
                sl = client.post(
                    "/api/v1/packs/directives/verbwire/slice",
                    json={"sha256": sha_short, "start": 10, "end": 12},
                )
                self.assertEqual(sl.status_code, 200)
                self.assertTrue(sl.json()["found"])
                self.assertIn("row 10", sl.json()["content"])

    def test_verbwire_cas_screening_and_runner(self) -> None:
        import tempfile

        from tqr_domain_directives import (
            VerbWireCasStore,
            run_verbwire_command,
            screen_verbwire_argv,
        )

        ok_sh, reason_sh = screen_verbwire_argv(["bash", "-c", "echo hi"])
        self.assertFalse(ok_sh)
        self.assertEqual(reason_sh, "SHELL_C_INJECTION_BLOCKED")

        ok_ctl, reason_ctl = screen_verbwire_argv(["echo", "bad\nline"])
        self.assertFalse(ok_ctl)
        self.assertEqual(reason_ctl, "CONTROL_BYTE_IN_ARGV")

        with tempfile.TemporaryDirectory(prefix="tqr-vw-cas-") as td:
            store = VerbWireCasStore(td)
            spilled = store.spill(
                "\n".join(f"\x1b[32mline {i}: detail\x1b[0m" for i in range(1, 61)),
                verdict_token="FAIL",
                target="tests/",
                exit_code=1,
            )
            self.assertTrue(spilled["persisted"])
            self.assertTrue(spilled["spilled"])
            sliced = store.slice(spilled["short_sha256"], start=25, end=27)
            self.assertTrue(sliced["found"])
            self.assertIn("line 25: detail", sliced["content"])
            self.assertNotIn("\x1b[", sliced["content"])

            res = run_verbwire_command(
                [sys.executable, "-c", "for i in range(35): print(f'check {i}')"],
                cas_store=store,
                max_inline_lines=10,
            )
            self.assertTrue(res.ok)
            self.assertTrue(res.spilled)
            self.assertIn("@@PASS", res.wire_text)
            self.assertIn("@@SPILL", res.wire_text)
            self.assertGreater(res.savings_pct, 50.0)
            sliced_run = store.slice(res.sha256, start=1, end=3)
            self.assertTrue(sliced_run["found"])
            self.assertIn("check 0", sliced_run["content"])

            blocked = run_verbwire_command(["sh", "-c", "id"], cas_store=store)
            self.assertTrue(blocked.blocked)
            self.assertIn("@@BLOCK", blocked.wire_text)


if __name__ == "__main__":
    unittest.main()
