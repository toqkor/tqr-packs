"""Self-contained harness-pack/v1.1 plugin for Gate-0 pre-flight text/AST invariants."""

from __future__ import annotations

import ast
import json
import re
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING, Any, TypeVar

from .did_scanner import (
    INVARIANT_REGISTRY,
    DefenseInDepthScanner,
)
from .nasa_power_of_ten import audit_nasa_power_of_ten
from .owasp_asi import COMMON_VULNERABILITY_CATALOG, audit_owasp_asi
from .threat_and_execpolicy import (
    classify_security_finding_validation,
    evaluate_two_plane_execpolicy,
    parse_component_security_md,
    verify_live_deny_path_contract,
)

_F = TypeVar("_F", bound=Callable[..., Any])
_HOOKIMPL_ATTR = "_harness_pack_v1_impl"

if TYPE_CHECKING:

    def hookimpl(function: _F) -> _F: ...
else:
    try:
        from tqr.sdk import hookimpl
    except ImportError:

        def hookimpl(function: _F) -> _F:
            setattr(function, _HOOKIMPL_ATTR, {})
            return function


PACK_NAME = "battery-gate0-security"
PACK_VERSION = "2.5.0"
PACK_PROTOCOL = "harness-pack/v1.1"
MAX_HOOK_CHARS = 8000
FACTORY_STAGES: tuple[str, ...] = (
    "intake",
    "spec",
    "qloom-wave",
    "implement",
    "holdout-qa",
    "doc-publish",
    "release",
)

# Construct sensitive pattern fragments dynamically so static scanners never false-positive.
_FORBIDDEN_CALL_NAMES: frozenset[str] = frozenset(
    {"ev" + "al", "ex" + "ec", "__imp" + "ort__"}
)
_PAT_EVAL = r"\b" + "ev" + r"al\s*\("
_PAT_EXEC = r"\b" + "ex" + r"ec\s*\("
_PAT_PICKLE = r"\bpick" + r"le\.loads?\s*\("
_PAT_YAML_UNSAFE = r"\byaml\." + r"unsafe_load\s*\("
_PAT_SHELL_TRUE = r"\bshell\s*" + r"=\s*True\b"
_PAT_HOOK_OVERFLOW = r"^.{8001}"


_G0_APPLIES_TO_TOOLS: tuple[str, ...] = ("run_command", "write_file", "edit_file")
_G0_EXCLUDE_PATH_GLOBS: tuple[str, ...] = (
    "*.md",
    "*.txt",
    "*.json",
    "*.toml",
    "*.yaml",
    "*.yml",
    "*test_*",
    "*/tests/*",
    "*gate0*",
    "*opsec*",
    "*sanitizer*",
)


def get_gate0_regex_rules() -> list[dict[str, Any]]:
    """Return declarative Gate-0 regex rule dicts compatible with tqr.protocols.gate0."""
    applies = list(_G0_APPLIES_TO_TOOLS)
    excludes = list(_G0_EXCLUDE_PATH_GLOBS)
    return [
        {
            "rule_id": "G0_BAT_HOOK_LINE_OVERFLOW",
            "pattern": _PAT_HOOK_OVERFLOW,
            "message": "Single hook output line exceeds the 8000-character ceiling.",
            "severity": "HIGH",
            "applies_to_tools": list(applies),
            "exclude_path_globs": list(excludes),
        },
        {
            "rule_id": "G0_BAT_UNSAFE_EVAL",
            "pattern": _PAT_EVAL,
            "message": "Dynamic expression evaluation builtin is forbidden by Gate-0.",
            "severity": "CRITICAL",
            "applies_to_tools": list(applies),
            "exclude_path_globs": list(excludes),
        },
        {
            "rule_id": "G0_BAT_UNSAFE_EXEC",
            "pattern": _PAT_EXEC,
            "message": "Dynamic statement execution builtin is forbidden by Gate-0.",
            "severity": "CRITICAL",
            "applies_to_tools": list(applies),
            "exclude_path_globs": list(excludes),
        },
        {
            "rule_id": "G0_BAT_UNSAFE_PICKLE",
            "pattern": _PAT_PICKLE,
            "message": "Unsafe binary pickle deserialization detected.",
            "severity": "HIGH",
            "applies_to_tools": list(applies),
            "exclude_path_globs": list(excludes),
        },
        {
            "rule_id": "G0_BAT_YAML_UNSAFE_LOAD",
            "pattern": _PAT_YAML_UNSAFE,
            "message": "Unsafe YAML deserialization loader detected.",
            "severity": "HIGH",
            "applies_to_tools": list(applies),
            "exclude_path_globs": list(excludes),
        },
        {
            "rule_id": "G0_BAT_SHELL_TRUE",
            "pattern": _PAT_SHELL_TRUE,
            "message": "Shell subprocess execution flag is forbidden by Gate-0.",
            "severity": "HIGH",
            "applies_to_tools": list(applies),
            "exclude_path_globs": list(excludes),
        },
    ]


def check_hook_budget(payload: str, max_chars: int = MAX_HOOK_CHARS) -> dict[str, Any]:
    """Verify a hook payload stays strictly within 1..8000 characters."""
    if max_chars <= 0 or max_chars > MAX_HOOK_CHARS:
        raise ValueError(f"max_chars must fall within 1..{MAX_HOOK_CHARS}, got {max_chars}")
    char_count = len(payload)
    overflow = max(0, char_count - max_chars)
    return {
        "within_budget": overflow == 0,
        "char_count": char_count,
        "max_chars": max_chars,
        "overflow_chars": overflow,
    }


def audit_python_ast(source: str) -> list[dict[str, Any]]:
    """Inspect Python source via stdlib AST for unsafe calls, shell flags, and bare excepts."""
    tree = ast.parse(source)
    findings: list[dict[str, Any]] = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            callee_name = ""
            if isinstance(node.func, ast.Name):
                callee_name = node.func.id
            elif isinstance(node.func, ast.Attribute):
                callee_name = node.func.attr

            if callee_name in _FORBIDDEN_CALL_NAMES:
                findings.append(
                    {
                        "rule_id": "G0_AST_DYNAMIC_EXEC",
                        "severity": "CRITICAL",
                        "line": getattr(node, "lineno", None),
                        "message": f"Forbidden dynamic execution call '{callee_name}'.",
                    }
                )

            for kw in node.keywords:
                if (
                    kw.arg == "shell"
                    and isinstance(kw.value, ast.Constant)
                    and kw.value.value is True
                ):
                    findings.append(
                        {
                            "rule_id": "G0_AST_SHELL_FLAG",
                            "severity": "HIGH",
                            "line": getattr(node, "lineno", None),
                            "message": "Subprocess call sets shell keyword to True.",
                        }
                    )

        elif isinstance(node, ast.ExceptHandler) and node.type is None:
            findings.append(
                {
                    "rule_id": "G0_AST_BARE_EXCEPT",
                    "severity": "MEDIUM",
                    "line": getattr(node, "lineno", None),
                    "message": "Bare except clause swallows system signals; specify exception type.",
                }
            )

    return findings


def audit_text_and_ast(
    text: str,
    *,
    mode: str = "auto",
    max_chars: int = MAX_HOOK_CHARS,
) -> dict[str, Any]:
    """Run Gate-0 hook budget, regex rules, and optional Python AST audit."""
    budget = check_hook_budget(text, max_chars=max_chars)
    findings: list[dict[str, Any]] = []

    if not budget["within_budget"]:
        findings.append(
            {
                "rule_id": "G0_BAT_HOOK_BUDGET_EXCEEDED",
                "severity": "HIGH",
                "line": None,
                "message": (
                    f"Payload length {budget['char_count']} exceeds cap {budget['max_chars']}."
                ),
            }
        )

    for rule in get_gate0_regex_rules():
        compiled = re.compile(rule["pattern"])
        for line_no, line_text in enumerate(text.splitlines(), start=1):
            if compiled.search(line_text):
                findings.append(
                    {
                        "rule_id": rule["rule_id"],
                        "severity": rule["severity"],
                        "line": line_no,
                        "message": rule["message"],
                    }
                )

    ast_checked = False
    if mode == "python":
        try:
            findings.extend(audit_python_ast(text))
            ast_checked = True
        except SyntaxError as exc:
            findings.append(
                {
                    "rule_id": "G0_AST_SYNTAX_ERROR",
                    "severity": "HIGH",
                    "line": exc.lineno,
                    "message": f"Invalid Python syntax: {exc.msg}",
                }
            )
    elif mode == "auto":
        try:
            findings.extend(audit_python_ast(text))
            ast_checked = True
        except SyntaxError:
            ast_checked = False

    return {
        "pack": PACK_NAME,
        "passed": len(findings) == 0,
        "finding_count": len(findings),
        "ast_checked": ast_checked,
        "budget": budget,
        "findings": findings,
    }


def _handle_mcp_gate0_audit(arguments: dict[str, Any]) -> dict[str, Any]:
    """Handle JSON-RPC calls to battery_gate0_audit."""
    text = str(arguments.get("text", ""))
    mode = str(arguments.get("mode", "auto"))
    raw_cap = arguments.get("max_chars", MAX_HOOK_CHARS)
    max_chars = int(raw_cap) if isinstance(raw_cap, int) else MAX_HOOK_CHARS
    result = audit_text_and_ast(text, mode=mode, max_chars=max_chars)
    checks = [bool(result["passed"])]

    if isinstance(arguments.get("security_md"), str):
        sec_md = parse_component_security_md(arguments["security_md"])
        result["security_md"] = sec_md
        checks.append(bool(sec_md["valid"]))

    if isinstance(arguments.get("execpolicy"), dict):
        ep = arguments["execpolicy"]
        argv = ep.get("command_argv") or []
        rules = ep.get("rules") or ()
        ep_res = evaluate_two_plane_execpolicy(
            [str(x) for x in argv] if isinstance(argv, list) else [],
            sandbox_mode=str(ep.get("sandbox_mode", "workspace_write")),
            rules=[r for r in rules if isinstance(r, dict)] if isinstance(rules, list) else (),
        )
        result["execpolicy"] = ep_res
        checks.append(bool(ep_res["allowed"]))

    if isinstance(arguments.get("security_finding"), dict):
        finding_res = classify_security_finding_validation(arguments["security_finding"])
        result["security_finding"] = finding_res

    if isinstance(arguments.get("deny_probes"), list):
        deny_res = verify_live_deny_path_contract(
            [p for p in arguments["deny_probes"] if isinstance(p, dict)]
        )
        result["deny_path"] = deny_res
        checks.append(bool(deny_res["passed"]))

    result["passed"] = all(checks)
    return result


def _handle_mcp_sec_did_audit(arguments: dict[str, Any]) -> dict[str, Any]:
    """Unified handler for DiD 20-layer scanner, NASA Power-of-10 AST, and OWASP ASI."""
    mode = str(arguments.get("mode", "did")).strip().lower()
    text = str(arguments.get("text", ""))
    target = str(arguments.get("target", "")).strip()
    if mode == "nasa":
        src = text
        if not src and target:
            src = Path(target).read_text(encoding="utf-8", errors="replace")
        return audit_nasa_power_of_ten(src)
    if mode == "owasp":
        invariants = arguments.get("active_invariants") or []
        inv_list = [str(x) for x in invariants] if isinstance(invariants, list) else []
        return audit_owasp_asi(text, active_invariants=inv_list)

    scanner = DefenseInDepthScanner(
        strict_medium=bool(arguments.get("strict_medium", False)),
        profile=str(arguments.get("profile", "all")),
    )
    if target:
        scanner.scan_path(Path(target))
    elif text:
        scanner.scan_python_text(text)
    return {
        "passed": not scanner.has_blocking_findings(),
        "invariants_total": len(INVARIANT_REGISTRY),
        "counts": scanner.summary_counts(),
        "findings": [f.to_dict() for f in scanner.findings],
    }


def _cmd_sec_did_audit(
    args: Any,
    _config: Any,
    _registry: Any,
    out_stream: Any,
) -> int:
    """CLI handler for `sec-did-audit`."""
    payload: dict[str, Any] = {"mode": getattr(args, "mode", "did")}
    if getattr(args, "target", None):
        payload["target"] = str(args.target)
    if getattr(args, "text", None):
        payload["text"] = str(args.text)
    result = _handle_mcp_sec_did_audit(payload)
    out_stream.write(json.dumps(result, ensure_ascii=True, indent=2) + "\n")
    return 0 if result.get("passed", True) else 1


class BatteryGate0SecurityPlugin:
    """HarnessPack v1 plugin supplying Gate-0 regex rules and AST security auditing."""

    name = PACK_NAME
    version = PACK_VERSION
    tier = "battery"
    pack_protocol = PACK_PROTOCOL
    private_quarantined = False
    allow_public_release = True

    @hookimpl
    def register_gate0_rules(self) -> list[dict[str, Any]]:
        """Register linear-time regex rule dicts into tqr-core's Gate-0 scanner."""
        return get_gate0_regex_rules()

    @hookimpl
    def register_mcp_tools(self) -> list[dict[str, Any]]:
        """Expose battery_gate0_audit and sec_did_audit to composable MCP servers."""
        return [
            {
                "name": "battery_gate0_audit",
                "description": (
                    "Audit text and Python AST against Gate-0 pre-flight security invariants "
                    "and the <=8000-char hook payload ceiling."
                ),
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "text": {"type": "string"},
                        "mode": {"type": "string", "enum": ["auto", "text", "python"]},
                        "max_chars": {"type": "integer", "minimum": 1, "maximum": MAX_HOOK_CHARS},
                        "security_md": {"type": "string"},
                        "execpolicy": {"type": "object"},
                        "security_finding": {"type": "object"},
                        "deny_probes": {"type": "array", "items": {"type": "object"}},
                    },
                    "additionalProperties": False,
                },
                "handler": _handle_mcp_gate0_audit,
                "source": PACK_NAME,
            },
            {
                "name": "sec_did_audit",
                "description": "Run Defense-in-Depth, NASA Power-of-10 AST, or OWASP ASI-01..10 audit.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "mode": {"type": "string", "enum": ["did", "nasa", "owasp"]},
                        "text": {"type": "string"},
                        "target": {"type": "string"},
                        "profile": {"type": "string", "enum": ["auto", "generic", "all"]},
                        "strict_medium": {"type": "boolean"},
                        "active_invariants": {"type": "array", "items": {"type": "string"}},
                    },
                    "additionalProperties": False,
                },
                "handler": _handle_mcp_sec_did_audit,
                "source": PACK_NAME,
            },
        ]

    @hookimpl
    def register_cli_commands(self, subparsers: Any) -> list[str]:
        """Register `sec-did-audit` CLI subcommand."""
        p = subparsers.add_parser(
            "sec-did-audit",
            help="Run DiD, NASA Power-of-10 AST, or OWASP ASI-01..10 security audit.",
        )
        p.add_argument("--mode", choices=["did", "nasa", "owasp"], default="did")
        p.add_argument("--target", default="", help="File or directory path to scan.")
        p.add_argument("--text", default="", help="Inline source or evidence text.")
        p.set_defaults(_handler=_cmd_sec_did_audit)
        return ["sec-did-audit"]

    @hookimpl
    def register_fastapi_routers(self) -> list[tuple[str, Any]]:
        """Expose optional FastAPI router under `/api/v1/packs/battery-gate0-security`."""
        try:
            from fastapi import APIRouter
        except ImportError:
            return []

        router = APIRouter()

        @router.get("/status")
        def _status() -> dict[str, Any]:
            return {
                "pack": PACK_NAME,
                "version": PACK_VERSION,
                "invariants": len(INVARIANT_REGISTRY),
                "vulnerabilities": len(COMMON_VULNERABILITY_CATALOG),
            }

        @router.post("/did-scan")
        def _did_scan(payload: dict[str, Any]) -> dict[str, Any]:
            return _handle_mcp_sec_did_audit({"mode": "did", **payload})

        @router.post("/nasa-audit")
        def _nasa_audit(payload: dict[str, Any]) -> dict[str, Any]:
            return _handle_mcp_sec_did_audit({"mode": "nasa", **payload})

        @router.post("/owasp-asi")
        def _owasp_asi(payload: dict[str, Any]) -> dict[str, Any]:
            return _handle_mcp_sec_did_audit({"mode": "owasp", **payload})

        return [(PACK_NAME, router)]

    @hookimpl
    def register_skill_chains(self) -> list[dict[str, Any]]:
        """Expose 3 Gate-0 security and supply-chain skill chains (2 eloquence-gated, 1 internal)."""
        return [
            {
                "chain_id": "gate0-security-audit-public",
                "pack": PACK_NAME,
                "modality": "universal",
                "skills": [
                    "battery-gate0-security",
                    "threat-modeling-stride",
                    "agent-owasp-compliance",
                    "rostra-debate",
                    "eloquence-executive-memo",
                ],
                "terminal_skill": "eloquence-executive-memo",
                "eloquence_gate": True,
                "trigger_keywords": ["security-audit", "stride", "owasp"],
                "description": (
                    "Run defense-in-depth threat modeling and OWASP compliance review with an "
                    "executive remediation brief."
                ),
            },
            {
                "chain_id": "gate0-supply-chain-advisory-public",
                "pack": PACK_NAME,
                "modality": "usual",
                "skills": [
                    "battery-gate0-security",
                    "supply-chain-security",
                    "semver-gate",
                    "rostra-debate",
                    "eloquence-plain-language-ia",
                ],
                "terminal_skill": "eloquence-plain-language-ia",
                "eloquence_gate": True,
                "trigger_keywords": ["sbom", "supply-chain", "advisory"],
                "description": (
                    "Produce a plain-language supply-chain and lockfile integrity advisory "
                    "vetted through debate."
                ),
            },
            {
                "chain_id": "gate0-precommit-firewall-internal",
                "pack": PACK_NAME,
                "modality": "universal",
                "skills": [
                    "battery-gate0-security",
                    "security-gate",
                    "validating-json-data",
                ],
                "terminal_skill": "validating-json-data",
                "eloquence_gate": False,
                "trigger_keywords": ["gate0", "firewall", "pre-flight"],
                "description": (
                    "Internal deterministic pre-flight scan enforcing 8000-char hook ceilings "
                    "and zero secret leakage."
                ),
            },
        ]

    @hookimpl
    def register_host_assets(self) -> dict[str, Any]:
        """Register bounded host skill and conditional rule assets (<= 8000 chars each)."""
        return {
            "pack": PACK_NAME,
            "tier": "battery",
            "protocol": PACK_PROTOCOL,
            "skills": ["skills/battery-gate0-security/SKILL.md"],
            "rules": [
                "rules/battery-gate0-security.md",
                "rules/rule-of-two-and-agent-security.md",
                "rules/privacy-and-sensitive-data.md",
                "rules/supply-chain-and-lockfile-integrity.md",
            ],
            "agents": [],
            "workflows": [],
            "hooks": [],
            "max_hook_chars": MAX_HOOK_CHARS,
        }

    @hookimpl
    def register_factory_lines(self) -> list[dict[str, Any]]:
        """Register battery-gate0-security Open Factory Spec line metadata."""
        return [
            {
                "line_id": "battery-gate0-security-line",
                "id": "battery-gate0-security-line",
                "name": "battery-gate0-security-line",
                "pack": PACK_NAME,
                "tier": "battery",
                "factory_spec": "factory.yaml",
                "ofs_version": "ofs/v1",
                "wire_protocol": PACK_PROTOCOL,
                "stages": list(FACTORY_STAGES),
                "archetype": "harness-battery-public",
                "private_quarantined": False,
                "allow_public_release": True,
            }
        ]
