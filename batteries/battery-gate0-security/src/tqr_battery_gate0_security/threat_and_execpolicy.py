"""Component SECURITY.md parser, two-plane execpolicy evaluator, and deny-path verifier."""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from typing import Any

REQUIRED_SECURITY_MD_SECTIONS: tuple[str, ...] = (
    "Trust Boundaries",
    "Protected Assets",
    "Entrypoints",
    "Forbidden Actions",
    "Validation Rules",
)

VALID_SANDBOX_MODES: frozenset[str] = frozenset(
    {"read_only", "workspace_write", "danger_full_access"}
)

_DECISION_PRECEDENCE: dict[str, int] = {
    "allow": 1,
    "prompt": 2,
    "forbidden": 3,
}

_BUILTIN_FORBIDDEN_PREFIXES: tuple[tuple[tuple[str, ...], str], ...] = (
    (("rm", "-rf", "/"), "Destructive root filesystem deletion is forbidden."),
    (("rm", "-fr", "/"), "Destructive root filesystem deletion is forbidden."),
    (("git", "reset", "--hard"), "Hard git reset destroys uncommitted local work."),
    (("git", "push", "--force"), "Force push is a ONE_WAY_DOOR destructive operation."),
    (("git", "push", "-f"), "Force push is a ONE_WAY_DOOR destructive operation."),
    (("chmod", "777"), "World-writable permissions violate least privilege."),
)

_WRITE_COMMANDS: frozenset[str] = frozenset(
    {"rm", "mv", "cp", "chmod", "chown", "tee", "truncate", "dd", "mkdir", "rmdir", "touch"}
)

_H2_RE = re.compile(r"^##\s+(.+?)\s*$")


def parse_component_security_md(markdown_text: str) -> dict[str, Any]:
    """Parse and validate a component-level SECURITY.md threat model document."""
    sections: dict[str, list[str]] = {}
    current_heading: str | None = None

    for raw_line in markdown_text.splitlines():
        stripped = raw_line.strip()
        h2 = _H2_RE.match(stripped)
        if h2 is not None:
            current_heading = h2.group(1).strip()
            sections.setdefault(current_heading, [])
            continue
        if current_heading is None or not stripped:
            continue
        if stripped.startswith(("- ", "* ")):
            item = stripped[2:].strip()
            if item:
                sections[current_heading].append(item)
        elif not stripped.startswith("#"):
            sections[current_heading].append(stripped)

    canonical_lookup = {name.casefold(): name for name in sections}
    missing_sections: list[str] = []
    empty_sections: list[str] = []
    normalized_sections: dict[str, list[str]] = {}

    for req in REQUIRED_SECURITY_MD_SECTIONS:
        matched_key = canonical_lookup.get(req.casefold())
        if matched_key is None:
            missing_sections.append(req)
        else:
            items = sections[matched_key]
            normalized_sections[req] = list(items)
            if not items:
                empty_sections.append(req)

    return {
        "valid": not missing_sections and not empty_sections,
        "sections": normalized_sections,
        "missing_sections": missing_sections,
        "empty_sections": empty_sections,
        "rule_count": sum(len(v) for v in normalized_sections.values()),
    }


def _matches_prefix(argv: Sequence[str], prefix: Sequence[str]) -> bool:
    if not prefix or len(argv) < len(prefix):
        return False
    return all(argv[idx] == prefix[idx] for idx in range(len(prefix)))


def evaluate_two_plane_execpolicy(
    command_argv: Sequence[str],
    *,
    sandbox_mode: str = "workspace_write",
    rules: Sequence[Mapping[str, Any]] = (),
) -> dict[str, Any]:
    """Evaluate two-plane execution security (sandbox mode + prefix execution policy).

    Enforces strict precedence: forbidden > prompt > allow.
    """
    argv = [str(part).strip() for part in command_argv if str(part).strip()]
    mode = sandbox_mode.strip().lower()
    if mode not in VALID_SANDBOX_MODES:
        return {
            "decision": "forbidden",
            "allowed": False,
            "sandbox_mode": mode,
            "matched_rules": [],
            "reasons": [f"Unknown sandbox_mode {sandbox_mode!r}; failing closed."],
        }
    if not argv:
        return {
            "decision": "forbidden",
            "allowed": False,
            "sandbox_mode": mode,
            "matched_rules": [],
            "reasons": ["Empty command_argv rejected fail-closed."],
        }

    decision = "prompt"
    matched_rules: list[dict[str, Any]] = []
    reasons: list[str] = []

    def _raise_decision(candidate: str, reason: str, rule_meta: dict[str, Any]) -> None:
        nonlocal decision
        matched_rules.append(rule_meta)
        reasons.append(reason)
        if _DECISION_PRECEDENCE[candidate] > _DECISION_PRECEDENCE[decision]:
            decision = candidate

    # Plane 1: Built-in hard denies & sandbox enforcement
    if any(tok in {"|", ";", "&&", "||", "$(", "`"} for tok in argv) or (
        argv[0] in {"sh", "bash", "zsh"} and "-c" in argv
    ):
        _raise_decision(
            "forbidden",
            "Shell metacharacters or inline shell wrapper rejected by Gate-0 execpolicy.",
            {"source": "builtin", "decision": "forbidden", "prefix": argv[:2]},
        )

    for prefix, reason in _BUILTIN_FORBIDDEN_PREFIXES:
        if _matches_prefix(argv, prefix):
            _raise_decision(
                "forbidden",
                reason,
                {"source": "builtin", "decision": "forbidden", "prefix": list(prefix)},
            )

    if mode == "read_only" and argv[0] in _WRITE_COMMANDS:
        _raise_decision(
            "forbidden",
            f"Command '{argv[0]}' mutates filesystem and is blocked in read_only sandbox.",
            {"source": "sandbox", "decision": "forbidden", "prefix": [argv[0]]},
        )

    # Plane 2: Prefix execpolicy rules with strict forbidden > prompt > allow precedence
    explicit_allow_matched = False
    for idx, rule in enumerate(rules):
        raw_prefix = rule.get("prefix")
        if not isinstance(raw_prefix, (list, tuple)) or not raw_prefix:
            continue
        rule_prefix = [str(p).strip() for p in raw_prefix if str(p).strip()]
        raw_dec = str(rule.get("decision", "")).strip().lower()
        if raw_dec not in _DECISION_PRECEDENCE:
            continue
        if _matches_prefix(argv, rule_prefix):
            reason = str(rule.get("reason") or f"Matched execpolicy rule #{idx} ({raw_dec}).")
            meta = {"source": f"rule:{idx}", "decision": raw_dec, "prefix": rule_prefix}
            if raw_dec == "allow":
                explicit_allow_matched = True
                matched_rules.append(meta)
                reasons.append(reason)
            else:
                _raise_decision(raw_dec, reason, meta)

    if explicit_allow_matched and not any(
        m["decision"] in {"forbidden", "prompt"} for m in matched_rules
    ):
        decision = "allow"
    elif mode == "danger_full_access" and decision == "allow":
        # Even in danger_full_access, built-in forbids stay forbidden; explicit allows stand.
        pass

    return {
        "decision": decision,
        "allowed": decision == "allow",
        "sandbox_mode": mode,
        "matched_rules": matched_rules,
        "reasons": reasons,
    }


def classify_security_finding_validation(finding: Mapping[str, Any]) -> dict[str, Any]:
    """Classify a security finding across Threat Model -> Static Hypothesis -> Sandbox PoC stages."""
    finding_id = str(finding.get("id", "finding-unknown")).strip()
    threat_ref = str(finding.get("threat_model_ref", "")).strip()
    static_evidence = str(finding.get("static_evidence", "")).strip()
    in_scope = bool(finding.get("in_trust_boundary", True))
    poc_attempted = bool(finding.get("sandbox_poc_attempted", False))
    poc_reproduced = bool(finding.get("sandbox_poc_reproduced", False))
    poc_evidence = str(finding.get("poc_evidence", "")).strip()

    reasons: list[str] = []
    if not in_scope:
        status = "REJECTED_FALSE_POSITIVE"
        reasons.append("Finding lies outside declared component trust boundaries.")
    elif not static_evidence:
        status = "REJECTED_FALSE_POSITIVE"
        reasons.append("Missing deterministic static code or configuration evidence.")
    elif poc_attempted and not poc_reproduced:
        status = "REJECTED_FALSE_POSITIVE"
        reasons.append("Sandbox PoC execution failed to reproduce exploitability.")
    elif poc_reproduced and poc_evidence and threat_ref:
        status = "VERIFIED_EXPLOITABLE"
        reasons.append("Corroborated by threat model reference, static evidence, and sandbox PoC.")
    else:
        status = "HYPOTHESIS_UNVERIFIED"
        if not threat_ref:
            reasons.append("Missing component SECURITY.md threat_model_ref.")
        if not (poc_reproduced and poc_evidence):
            reasons.append("Sandbox PoC reproduction with evidence required before alerting.")

    return {
        "finding_id": finding_id,
        "status": status,
        "alert_ready": status == "VERIFIED_EXPLOITABLE",
        "reasons": reasons,
    }


def verify_live_deny_path_contract(probes: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Verify that live negative/deny-path probes fail closed with zero secret leakage."""
    if not probes:
        return {
            "passed": False,
            "total_probes": 0,
            "failed_probes": [],
            "violations": ["DENY_PATH_NO_PROBES_PROVIDED"],
        }

    failed_probes: list[str] = []
    violations: list[str] = []

    for idx, probe in enumerate(probes):
        probe_id = str(probe.get("id") or f"probe-{idx}").strip()
        expected_denied = bool(probe.get("expected_denied", True))
        actual_denied = bool(probe.get("actual_denied", False))
        error_code = str(probe.get("error_code", "")).strip()
        leaked_secret = bool(probe.get("leaked_secret", False))

        probe_failed = False
        if expected_denied and not actual_denied:
            violations.append(f"DENY_PATH_BYPASSED:{probe_id}")
            probe_failed = True
        if actual_denied and not error_code:
            violations.append(f"DENY_PATH_SILENT_REJECT:{probe_id}")
            probe_failed = True
        if leaked_secret:
            violations.append(f"DENY_PATH_SECRET_LEAK:{probe_id}")
            probe_failed = True
        if probe_failed:
            failed_probes.append(probe_id)

    return {
        "passed": len(violations) == 0,
        "total_probes": len(probes),
        "failed_probes": failed_probes,
        "violations": violations,
    }
