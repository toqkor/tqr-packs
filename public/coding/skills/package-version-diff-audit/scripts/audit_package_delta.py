#!/usr/bin/env python3
"""Deterministic Multi-Version & Stacked-Branch Python Package Contract Auditor.

Compares a baseline git ref/tag (e.g. v1.9.1) against a target branch/commit
(and optional stacked branch series wave-1..wave-N), scanning AST surfaces,
PEP 562 lazy submodule imports, __slots__ instance-mocking breaks, mock.patch
string targets, pyproject.toml packaging floors, optional baseline test replay,
and downstream consumer repositories with TQR Gate 0 + Quipu attestation.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import itertools
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

try:
    from tqr.protocols import gate0 as _tqr_gate0
except ImportError:
    _tqr_gate0 = None

try:
    from tqr.protocols import quipu as _tqr_quipu
except ImportError:
    _tqr_quipu = None


def check_gate_0_invariants(text: str) -> tuple[bool, str]:
    """Scan text against real TQR Gate-0 invariants with pure-stdlib fallback."""
    if not text:
        return False, ""
    if _tqr_gate0 is not None:
        violations = _tqr_gate0.scan_text(text)
        if violations:
            return True, "; ".join(f"{v.rule_id}: {v.message}" for v in violations[:5])
        return False, ""
    if "\x00" in text:
        return True, "G0-NUL: embedded NUL byte"
    if any(ch in "\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069" for ch in text):
        return True, "G0-BIDI: bidirectional control character"
    return False, ""


def create_quipu_attestation(
    subject_or_payload: Any,
    payload: Any = None,
    *,
    signer: str = "coding.package_version_diff_audit",
) -> dict[str, Any]:
    """Create a QUIPU SHA-256 attestation via real tqr.protocols.quipu.attest_payload or stdlib fallback."""
    if payload is None:
        subject, body = signer, subject_or_payload
    else:
        subject, body = str(subject_or_payload), payload
    meta = {"signer": signer}
    if _tqr_quipu is not None:
        rec = dict(_tqr_quipu.attest_payload(subject, body, metadata=meta).to_dict())
    else:
        raw = (
            body
            if isinstance(body, bytes)
            else (
                body.encode("utf-8")
                if isinstance(body, str)
                else json.dumps(body, sort_keys=True, default=str).encode("utf-8")
            )
        )
        digest = hashlib.sha256(raw).hexdigest()
        rec = {
            "attestation_id": f"quipu-{digest[:12]}",
            "subject": subject,
            "sha256": digest,
            "merkle_root": digest,
            "created_at": datetime.now(tz=UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "metadata": meta,
        }
    rec.setdefault("knot_id", rec.get("attestation_id", ""))
    rec["signer"] = signer
    return rec

IGNORE_DIRS: frozenset[str] = frozenset(
    {
        ".git",
        ".venv",
        "venv",
        "__pycache__",
        ".mypy_cache",
        ".pytest_cache",
        ".ruff_cache",
        "node_modules",
        "build",
        "dist",
        "tests",
        "test",
        "samples",
        "scripts",
        "docs",
    }
)
REQ_NAME_RE = re.compile(r"^([A-Za-z0-9]([A-Za-z0-9._-]*[A-Za-z0-9])?)")
GIT_BIN: str = shutil.which("git") or "/usr/bin/git"


def _run_git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [GIT_BIN, "-C", str(repo), *args],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )


def _git_show(repo: Path, rev: str, rel_path: str) -> str | None:
    if rev == "WORKTREE":
        candidate = repo / rel_path
        return candidate.read_text(encoding="utf-8", errors="replace") if candidate.is_file() else None
    res = _run_git(repo, "show", f"{rev}:{rel_path}")
    return res.stdout if res.returncode == 0 else None


def _git_ls_files(repo: Path, rev: str, prefix: str = "") -> list[str]:
    if rev == "WORKTREE":
        args = ["ls-files", "--cached", "--others", "--exclude-standard"]
        if prefix:
            args.append(prefix)
        res = _run_git(repo, *args)
        if res.returncode != 0:
            return []
        return [
            line.strip()
            for line in res.stdout.splitlines()
            if line.strip() and (repo / line.strip()).is_file()
        ]
    args = ["ls-tree", "-r", "--name-only", rev]
    if prefix:
        args.append(prefix)
    res = _run_git(repo, *args)
    if res.returncode != 0:
        return []
    return [line.strip() for line in res.stdout.splitlines() if line.strip()]


def _load_toml(raw: str) -> dict[str, Any]:
    import tomllib

    return tomllib.loads(raw)
    import importlib

    tomli_mod: Any = importlib.import_module("tomli")
    return dict(tomli_mod.loads(raw))


def _match_init_candidate(parts: tuple[str, ...], explicit_pkg: str | None) -> tuple[str, str] | None:
    if len(parts) == 2 and parts[0] not in IGNORE_DIRS and explicit_pkg in (None, parts[0]):
        return parts[0], parts[0]
    if len(parts) == 3 and parts[0] == "src" and parts[1] not in IGNORE_DIRS and explicit_pkg in (None, parts[1]):
        return parts[1], f"src/{parts[1]}"
    return None


def _detect_package_layout(repo: Path, rev: str, explicit_pkg: str | None) -> tuple[str, str]:
    for candidate in _git_ls_files(repo, rev):
        if candidate.endswith("/__init__.py"):
            matched = _match_init_candidate(Path(candidate).parts, explicit_pkg)
            if matched is not None:
                return matched
    if explicit_pkg:
        return explicit_pkg, explicit_pkg
    msg = f"Could not auto-detect Python package directory in {repo} at {rev}"
    raise RuntimeError(msg)


def _verify_branch_series(
    repo: Path,
    base: str,
    target: str,
    branches_csv: str | None,
) -> dict[str, Any]:
    chain = [base]
    if branches_csv:
        chain.extend(b.strip() for b in branches_csv.split(",") if b.strip())
    if chain[-1] != target:
        chain.append(target)

    links: list[dict[str, Any]] = []
    all_ancestors = True
    for left, right in itertools.pairwise(chain):
        left_ref = "HEAD" if left == "WORKTREE" else left
        right_ref = "HEAD" if right == "WORKTREE" else right
        anc = _run_git(repo, "merge-base", "--is-ancestor", left_ref, right_ref)
        is_anc = anc.returncode == 0
        if not is_anc:
            all_ancestors = False
        links.append({"from": left, "to": right, "is_ancestor": is_anc})

    return {"chain": chain, "links": links, "valid_chain": all_ancestors}


def _normalize_dep_name(req_line: str) -> str:
    head = req_line.split(";", 1)[0].strip()
    match = REQ_NAME_RE.match(head)
    return match.group(1).lower().replace("_", "-") if match else head.lower()


def _diff_dependency_tables(
    old_proj: dict[str, Any],
    new_proj: dict[str, Any],
    base: str,
) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    old_deps = {_normalize_dep_name(d): d for d in old_proj.get("dependencies", [])}
    new_deps = {_normalize_dep_name(d): d for d in new_proj.get("dependencies", [])}
    for added in sorted(set(new_deps) - set(old_deps)):
        findings.append(
            {
                "severity": "BREAKING",
                "code": "NEW_RUNTIME_DEPENDENCY",
                "source": "pyproject.toml:[project].dependencies",
                "delta": f"Added mandatory runtime dependency {new_deps[added]!r} (absent in {base})",
                "impacted_call_sites": [],
                "action_required": "Gate optional transport/speedup dependencies under [project.optional-dependencies].",
            }
        )

    old_opt = set((old_proj.get("optional-dependencies") or {}).keys())
    new_opt = set((new_proj.get("optional-dependencies") or {}).keys())
    for extra in sorted(new_opt - old_opt):
        findings.append(
            {
                "severity": "SAFE_ADDITION",
                "code": "ADDED_OPTIONAL_EXTRA",
                "source": f"pyproject.toml:[project.optional-dependencies].{extra}",
                "delta": f"Added optional extra [{extra}]: {new_proj['optional-dependencies'][extra]}",
                "impacted_call_sites": [],
                "action_required": "None; optional extra does not affect base package installs.",
            }
        )
    return findings


def _compare_packaging(repo: Path, base: str, target: str) -> list[dict[str, Any]]:
    old_raw = _git_show(repo, base, "pyproject.toml")
    new_raw = _git_show(repo, target, "pyproject.toml")
    if not old_raw or not new_raw:
        return []
    old_proj = _load_toml(old_raw).get("project", {})
    new_proj = _load_toml(new_raw).get("project", {})
    findings: list[dict[str, Any]] = []

    old_py = str(old_proj.get("requires-python", ""))
    new_py = str(new_proj.get("requires-python", ""))
    if old_py and new_py and old_py != new_py:
        findings.append(
            {
                "severity": "BREAKING",
                "code": "PYTHON_FLOOR_RAISED",
                "source": "pyproject.toml:[project].requires-python",
                "delta": f"requires-python changed from {old_py!r} to {new_py!r}",
                "impacted_call_sites": [],
                "action_required": "Keep Python floor unchanged in minor 1.x releases or bump major version.",
            }
        )
    findings.extend(_diff_dependency_tables(old_proj, new_proj, base))
    return findings


def _parse_sig_spec(args: ast.arguments, *, is_method: bool) -> dict[str, Any]:
    positional = list(args.posonlyargs) + list(args.args)
    if is_method and positional and positional[0].arg in {"self", "cls"}:
        positional = positional[1:]
    total_pos = len(positional)
    defaults_count = len(args.defaults)
    min_pos = max(0, total_pos - defaults_count)
    max_pos = None if args.vararg is not None else total_pos
    req_kwonly = [
        kw.arg for kw, d in zip(args.kwonlyargs, args.kw_defaults, strict=False) if d is None
    ]
    return {
        "min_pos": min_pos,
        "max_pos": max_pos,
        "pos_names": [a.arg for a in positional],
        "req_kwonly": req_kwonly,
        "has_varkw": args.kwarg is not None,
        "rendered": ast.unparse(args),
    }


def _check_sig_break(old_s: dict[str, Any], new_s: dict[str, Any]) -> str | None:
    if new_s["min_pos"] > old_s["min_pos"]:
        return f"Required positional args increased ({old_s['min_pos']} -> {new_s['min_pos']})"
    if old_s["max_pos"] is not None and new_s["max_pos"] is not None and new_s["max_pos"] < old_s["max_pos"]:
        return f"Accepted positional args decreased ({old_s['max_pos']} -> {new_s['max_pos']})"
    added_req_kw = sorted(set(new_s["req_kwonly"]) - set(old_s["req_kwonly"]))
    if added_req_kw:
        return f"Added required keyword-only parameter(s): {added_req_kw}"
    return None


def _has_dict_in_slots_value(val: ast.expr | None) -> bool:
    if isinstance(val, (ast.Tuple, ast.List)):
        return any(isinstance(e, ast.Constant) and e.value == "__dict__" for e in val.elts)
    return isinstance(val, ast.Constant) and val.value == "__dict__"


def _extract_class_info(node: ast.ClassDef) -> dict[str, Any]:
    methods: dict[str, dict[str, Any]] = {}
    has_slots = False
    has_dict_slot = False
    for item in node.body:
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
            is_static = any(isinstance(d, ast.Name) and d.id == "staticmethod" for d in item.decorator_list)
            methods[item.name] = _parse_sig_spec(item.args, is_method=not is_static)
        elif isinstance(item, (ast.Assign, ast.AnnAssign)):
            targets = item.targets if isinstance(item, ast.Assign) else [item.target]
            if any(isinstance(t, ast.Name) and t.id == "__slots__" for t in targets):
                has_slots = True
                has_dict_slot = has_dict_slot or _has_dict_in_slots_value(item.value)
    return {
        "bases": [ast.unparse(b) for b in node.bases],
        "methods": methods,
        "has_slots": has_slots,
        "has_dict_slot": has_dict_slot,
    }


def _extract_dunder_all_list(val: ast.expr | None) -> list[str] | None:
    if not isinstance(val, (ast.List, ast.Tuple)):
        return None
    return [e.value for e in val.elts if isinstance(e, ast.Constant) and isinstance(e.value, str)]


def _record_assign_targets(
    node: ast.Assign | ast.AnnAssign,
    symbols: set[str],
    current_all: list[str] | None,
) -> list[str] | None:
    targets = node.targets if isinstance(node, ast.Assign) else [node.target]
    for target in targets:
        if isinstance(target, ast.Name):
            symbols.add(target.id)
            if target.id == "__all__":
                parsed = _extract_dunder_all_list(node.value)
                if parsed is not None:
                    current_all = parsed
    return current_all


def _extract_module_surface(src: str) -> dict[str, Any]:
    tree = ast.parse(src)
    classes: dict[str, dict[str, Any]] = {}
    functions: dict[str, dict[str, Any]] = {}
    symbols: set[str] = set()
    dunder_all: list[str] | None = None

    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            classes[node.name] = _extract_class_info(node)
            symbols.add(node.name)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            functions[node.name] = _parse_sig_spec(node.args, is_method=False)
            symbols.add(node.name)
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            dunder_all = _record_assign_targets(node, symbols, dunder_all)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                symbols.add(alias.asname or alias.name.split(".")[0])

    return {
        "classes": classes,
        "functions": functions,
        "symbols": symbols,
        "__all__": dunder_all,
        "has_module_getattr": "__getattr__" in functions,
    }


def _effective_methods(cname: str, classes: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    merged: dict[str, dict[str, Any]] = {}
    cinfo = classes[cname]
    for base_name in reversed(cinfo["bases"]):
        if base_name in classes:
            merged.update(_effective_methods(base_name, classes))
    merged.update(cinfo["methods"])
    return merged


def _effective_has_slots(cname: str, classes: dict[str, dict[str, Any]]) -> tuple[bool, bool]:
    cinfo = classes[cname]
    if not cinfo["has_slots"]:
        return False, True
    has_dict = bool(cinfo["has_dict_slot"])
    for base_name in cinfo["bases"]:
        if base_name in classes:
            b_slots, b_dict = _effective_has_slots(base_name, classes)
            if not b_slots or b_dict:
                has_dict = True
    return True, has_dict


def _rel_parts_to_mod(rel_path: Path, root: Path, prefix: str = "") -> str:
    rel_no_ext = rel_path.relative_to(root).with_suffix("")
    parts = ([prefix, *rel_no_ext.parts]) if prefix else list(rel_no_ext.parts)
    if parts and parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def _compare_class_methods(
    rel: str,
    cname: str,
    old_methods: dict[str, dict[str, Any]],
    new_methods: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    for mname, old_msig in old_methods.items():
        if mname not in new_methods:
            sev = "BREAKING" if not mname.startswith("_") else "TEST_MOCK_BREAK"
            findings.append(
                {
                    "severity": sev,
                    "code": "REMOVED_CLASS_METHOD",
                    "source": f"{rel}:{cname}.{mname}",
                    "delta": f"Method {cname}.{mname} existed in baseline but is absent in target MRO.",
                    "impacted_call_sites": [],
                    "action_required": f"Restore a thin delegating {cname}.{mname} method for backward compatibility.",
                }
            )
        elif reason := _check_sig_break(old_msig, new_methods[mname]):
            findings.append(
                {
                    "severity": "BREAKING",
                    "code": "SIGNATURE_BREAKING_CHANGE",
                    "source": f"{rel}:{cname}.{mname}",
                    "delta": f"{reason}: ({old_msig['rendered']}) -> ({new_methods[mname]['rendered']})",
                    "impacted_call_sites": [],
                    "action_required": "Provide default values for new parameters to preserve 1.x call sites.",
                }
            )
    return findings


def _compare_single_class(
    rel: str,
    cname: str,
    old_classes: dict[str, dict[str, Any]],
    new_classes: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    if cname not in new_classes:
        if cname.startswith("_"):
            return []
        return [
            {
                "severity": "BREAKING",
                "code": "REMOVED_PUBLIC_SYMBOL",
                "source": f"{rel}:{cname}",
                "delta": f"Public class {cname!r} removed from {rel}",
                "impacted_call_sites": [],
                "action_required": "Re-export or keep a deprecated facade class in 1.x.",
            }
        ]

    findings: list[dict[str, Any]] = []
    old_slots, old_dict = _effective_has_slots(cname, old_classes)
    new_slots, new_dict = _effective_has_slots(cname, new_classes)
    if (not old_slots or old_dict) and (new_slots and not new_dict):
        findings.append(
            {
                "severity": "TEST_MOCK_BREAK",
                "code": "NEW_SLOTS_WITHOUT_DICT",
                "source": f"{rel}:{cname}",
                "delta": f"{cname} gained strict __slots__ without '__dict__'; instance attribute/method assignment raises AttributeError.",
                "impacted_call_sites": [],
                "action_required": f"Patch {cname} on the class (`patch.object({cname}, ...)`) or transport session instead of the instance.",
            }
        )

    findings.extend(
        _compare_class_methods(
            rel,
            cname,
            _effective_methods(cname, old_classes),
            _effective_methods(cname, new_classes),
        )
    )
    return findings


def _compare_module_pair(
    rel: str,
    mod_qual: str,
    old_src: str,
    new_src: str,
) -> tuple[list[dict[str, Any]], set[str]]:
    old_s = _extract_module_surface(old_src)
    new_s = _extract_module_surface(new_src)
    findings: list[dict[str, Any]] = []

    if old_s["__all__"] is not None and new_s["__all__"] is not None:
        for dropped in sorted(set(old_s["__all__"]) - set(new_s["__all__"])):
            findings.append(
                {
                    "severity": "BREAKING",
                    "code": "REMOVED_DUNDER_ALL_EXPORT",
                    "source": f"{rel}:__all__",
                    "delta": f"{dropped!r} removed from {mod_qual}.__all__",
                    "impacted_call_sites": [],
                    "action_required": f"Restore {dropped!r} in {rel} (__all__ and lazy/direct export).",
                }
            )

    missing = {f"{mod_qual}.{sym}" for sym in sorted(old_s["symbols"] - new_s["symbols"])}
    for cname in old_s["classes"]:
        findings.extend(_compare_single_class(rel, cname, old_s["classes"], new_s["classes"]))

    for fname, old_fsig in old_s["functions"].items():
        new_fsig = new_s["functions"].get(fname)
        if new_fsig is not None and (reason := _check_sig_break(old_fsig, new_fsig)):
            findings.append(
                {
                    "severity": "BREAKING",
                    "code": "SIGNATURE_BREAKING_CHANGE",
                    "source": f"{rel}:{fname}",
                    "delta": f"{reason}: ({old_fsig['rendered']}) -> ({new_fsig['rendered']})",
                    "impacted_call_sites": [],
                    "action_required": "Keep parameter defaults backward-compatible.",
                }
            )
    return findings, missing


def _compare_ast_surfaces(
    repo: Path,
    base: str,
    target: str,
    rel_pkg_dir: str,
    pkg_name: str,
) -> tuple[list[dict[str, Any]], set[str]]:
    old_py = [f for f in _git_ls_files(repo, base, rel_pkg_dir) if f.endswith(".py")]
    new_py = {f for f in _git_ls_files(repo, target, rel_pkg_dir) if f.endswith(".py")}
    findings: list[dict[str, Any]] = []
    missing_qualnames: set[str] = set()

    for rel in old_py:
        mod_qual = _rel_parts_to_mod(Path(rel), Path(rel_pkg_dir), pkg_name)
        if rel not in new_py:
            findings.append(
                {
                    "severity": "BREAKING",
                    "code": "REMOVED_MODULE",
                    "source": rel,
                    "delta": f"Module {mod_qual!r} ({rel}) removed.",
                    "impacted_call_sites": [],
                    "action_required": "Keep a thin re-export shim module with DeprecationWarning.",
                }
            )
            missing_qualnames.add(mod_qual)
            continue

        mod_findings, mod_missing = _compare_module_pair(
            rel,
            mod_qual,
            _git_show(repo, base, rel) or "",
            _git_show(repo, target, rel) or "",
        )
        findings.extend(mod_findings)
        missing_qualnames.update(mod_missing)

    return findings, missing_qualnames


def _pythonpath_for_layout(checkout_root: Path, rel_pkg_dir: str) -> str:
    return str(checkout_root / "src") if rel_pkg_dir.startswith("src/") else str(checkout_root)


def _export_tree_to_dir(repo: Path, rev: str, prefix: str, dest_root: Path) -> None:
    for rel in _git_ls_files(repo, rev, prefix):
        out_file = dest_root / rel
        out_file.parent.mkdir(parents=True, exist_ok=True)
        if rev == "WORKTREE":
            out_file.write_bytes((repo / rel).read_bytes())
            continue
        res = subprocess.run(
            [GIT_BIN, "-C", str(repo), "show", f"{rev}:{rel}"],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=15,
            check=True,
        )
        out_file.write_bytes(res.stdout)


def _list_public_submodules(pkg_fs: Path) -> list[str]:
    names: list[str] = []
    for entry in pkg_fs.iterdir():
        if entry.name.startswith("_"):
            continue
        if entry.is_file() and entry.suffix == ".py":
            names.append(entry.stem)
        elif entry.is_dir() and (entry / "__init__.py").is_file():
            names.append(entry.name)
    return sorted(names)


_PEP562_PROBE_SOURCE = """\
import importlib
import json
import sys

pkg_name = sys.argv[1]
submods = json.loads(sys.argv[2])
qualnames = json.loads(sys.argv[3])
pkg = importlib.import_module(pkg_name)

broken_submods = []
for sm in submods:
    try:
        getattr(pkg, sm)
    except AttributeError:
        broken_submods.append(sm)

truly_missing = []
for qn in qualnames:
    mod_name, _, attr = qn.rpartition(".")
    try:
        mod = importlib.import_module(mod_name)
        if not hasattr(mod, attr):
            truly_missing.append(qn)
    except Exception:
        truly_missing.append(qn)

print(json.dumps({"broken_submods": broken_submods, "truly_missing": truly_missing}))
"""


def _probe_pep562_and_live_attrs(
    repo: Path,
    target: str,
    rel_pkg_dir: str,
    pkg_name: str,
    candidate_missing: set[str],
) -> tuple[list[dict[str, Any]], set[str]]:
    with tempfile.TemporaryDirectory(prefix="tqr_pkg_target_") as tmp:
        tmp_root = Path(tmp)
        _export_tree_to_dir(repo, target, rel_pkg_dir, tmp_root)
        py_path = _pythonpath_for_layout(tmp_root, rel_pkg_dir)
        submodules = _list_public_submodules(tmp_root / rel_pkg_dir)

        probe_file = tmp_root / "_tqr_pep562_probe.py"
        probe_file.write_text(_PEP562_PROBE_SOURCE, encoding="utf-8")

        env = os.environ.copy()
        env["PYTHONPATH"] = py_path
        res = subprocess.run(
            [
                sys.executable,
                str(probe_file),
                pkg_name,
                json.dumps(submodules),
                json.dumps(sorted(candidate_missing)),
            ],
            env=env,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
        if res.returncode != 0:
            return [], candidate_missing

        parsed = json.loads(res.stdout)
        findings: list[dict[str, Any]] = []
        if parsed["broken_submods"]:
            findings.append(
                {
                    "severity": "BREAKING",
                    "code": "PEP562_SUBMODULE_BREAK",
                    "source": f"{rel_pkg_dir}/__init__.py:__getattr__",
                    "delta": (
                        f"`import {pkg_name}; {pkg_name}.<submod>` raises AttributeError in fresh processes "
                        f"for submodules: {parsed['broken_submods']}"
                    ),
                    "impacted_call_sites": [],
                    "action_required": f"Resolve allowlisted child submodules lazily inside {pkg_name}/__init__.py:__getattr__.",
                }
            )
        return findings, set(parsed["truly_missing"])


class _ImportScanner(ast.NodeVisitor):
    def __init__(self, pkg_name: str) -> None:
        self.pkg_name = pkg_name
        self.touches_pkg = False
        self.imported_modules: set[str] = set()

    def _record_module(self, mod_name: str) -> None:
        if mod_name == self.pkg_name or mod_name.startswith(f"{self.pkg_name}."):
            self.touches_pkg = True
        self.imported_modules.add(mod_name)

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            self._record_module(alias.name)
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        if node.module:
            self._record_module(node.module)
        self.generic_visit(node)


def _iter_consumer_py(root: Path) -> list[Path]:
    skip = {".git", ".venv", "venv", "__pycache__", ".mypy_cache", ".pytest_cache", ".ruff_cache", "node_modules", "build", "dist"}
    return sorted(p for p in root.rglob("*.py") if not any(part in skip for part in p.parts))


def _scan_single_consumer_file(
    py_file: Path,
    scan_root: Path,
    pkg_name: str,
    patch_re: re.Pattern[str],
    truly_missing_qualnames: set[str],
    broken_patches: dict[str, list[str]],
) -> tuple[bool, set[str]]:
    try:
        source = py_file.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return False, set()

    rel_str = str(py_file.relative_to(scan_root))
    found_patches = patch_re.findall(source)
    for line_no, line in enumerate(source.splitlines(), 1):
        for target_str in patch_re.findall(line):
            if target_str in truly_missing_qualnames:
                broken_patches.setdefault(target_str, []).append(f"{rel_str}:{line_no}")

    try:
        tree = ast.parse(source, filename=str(py_file))
    except SyntaxError:
        return bool(found_patches or pkg_name in source), set()

    visitor = _ImportScanner(pkg_name)
    visitor.visit(tree)
    return bool(visitor.touches_pkg or found_patches), visitor.imported_modules


def _imports_any_direct_mod(imps: set[str], direct_mods: set[str]) -> bool:
    for imp in imps:
        if imp in direct_mods or any(imp.startswith(f"{dm}.") for dm in direct_mods):
            return True
    return False


def _scan_consumer_and_mocks(
    scan_root: Path,
    pkg_name: str,
    truly_missing_qualnames: set[str],
) -> tuple[list[Path], list[Path], list[dict[str, Any]]]:
    patch_re = re.compile(rf"""['"]({re.escape(pkg_name)}(?:\.[A-Za-z0-9_]+)+)['"]""")
    direct_files: set[Path] = set()
    file_imports: dict[Path, set[str]] = {}
    broken_patches: dict[str, list[str]] = {}

    for py_file in _iter_consumer_py(scan_root):
        is_direct, imps = _scan_single_consumer_file(
            py_file, scan_root, pkg_name, patch_re, truly_missing_qualnames, broken_patches
        )
        if imps:
            file_imports[py_file] = imps
        if is_direct:
            direct_files.add(py_file)

    direct_mods = {_rel_parts_to_mod(f, scan_root) for f in direct_files if _rel_parts_to_mod(f, scan_root)}
    caller_files = [
        f for f, imps in sorted(file_imports.items()) if f not in direct_files and _imports_any_direct_mod(imps, direct_mods)
    ]

    findings = [
        {
            "severity": "TEST_MOCK_BREAK",
            "code": "BROKEN_MOCK_PATCH_TARGET",
            "source": target_str,
            "delta": f"Patch/reference target {target_str!r} was moved or removed after baseline.",
            "impacted_call_sites": sites,
            "action_required": f"Re-export {target_str.rpartition('.')[2]!r} lazily in {target_str.rpartition('.')[0]} or update mock target.",
        }
        for target_str, sites in sorted(broken_patches.items())
    ]
    return sorted(direct_files), caller_files, findings


def _write_audit_bundle(
    bundle_path: Path,
    diff_text: str,
    consumer_root: Path,
    direct_files: list[Path],
    caller_files: list[Path],
) -> None:
    direct_set = set(direct_files)
    bundle_path.parent.mkdir(parents=True, exist_ok=True)
    with bundle_path.open("w", encoding="utf-8") as out:
        out.write("<PACKAGE_DIFF>\n")
        out.write(diff_text)
        out.write("\n</PACKAGE_DIFF>\n\n<APPLICATION_CODE>\n")
        for f in [*direct_files, *caller_files]:
            rel = f.relative_to(consumer_root)
            tag = "DIRECT_OR_MOCK" if f in direct_set else "WRAPPER_CALLER"
            out.write(f"=== FILE: {rel} [{tag}] ===\n")
            for idx, line in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                out.write(f"{idx:4d} | {line}\n")
            out.write("\n")
        out.write("</APPLICATION_CODE>\n")


def _replay_baseline_tests(repo: Path, base: str, target: str, rel_pkg_dir: str) -> dict[str, Any]:
    with tempfile.TemporaryDirectory(prefix="tqr_base_tests_") as tmp:
        tmp_root = Path(tmp)
        pkg_checkout = tmp_root / "target_pkg"
        tests_checkout = tmp_root / "base_tests"
        pkg_checkout.mkdir()
        tests_checkout.mkdir()
        _export_tree_to_dir(repo, target, rel_pkg_dir, pkg_checkout)
        _export_tree_to_dir(repo, base, "tests", tests_checkout)
        if not (tests_checkout / "tests").is_dir():
            return {"executed": False, "returncode": 0, "summary": "No tests/ directory in baseline ref"}

        env = os.environ.copy()
        env["PYTHONPATH"] = _pythonpath_for_layout(pkg_checkout, rel_pkg_dir)
        res = subprocess.run(
            [sys.executable, "-m", "pytest", str(tests_checkout / "tests"), "-q", "--tb=short"],
            cwd=str(tests_checkout),
            env=env,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=180,
            check=False,
        )
        tail = "\n".join((res.stdout + res.stderr).splitlines()[-25:])
        return {"executed": True, "returncode": res.returncode, "tail": tail}


def run_audit(args: argparse.Namespace) -> dict[str, Any]:
    repo = Path(args.repo).resolve()
    is_violation, violation_desc = check_gate_0_invariants(f"{args.base}..{args.target} {args.branches or ''}")
    if is_violation:
        msg = f"TQR Gate 0 violation: {violation_desc}"
        raise ValueError(msg)

    pkg_name, rel_pkg_dir = _detect_package_layout(repo, args.target, args.package)
    branch_series = _verify_branch_series(repo, args.base, args.target, args.branches)

    diff_paths = [rel_pkg_dir, "pyproject.toml", "setup.py", "setup.cfg"]
    diff_range = [args.base] if args.target == "WORKTREE" else [f"{args.base}..{args.target}"]
    diff_res = _run_git(repo, "diff", *diff_range, "--", *diff_paths)
    diff_text = diff_res.stdout

    findings = _compare_packaging(repo, args.base, args.target)
    ast_findings, candidate_missing = _compare_ast_surfaces(repo, args.base, args.target, rel_pkg_dir, pkg_name)
    findings.extend(ast_findings)

    pep562_findings, truly_missing = _probe_pep562_and_live_attrs(
        repo, args.target, rel_pkg_dir, pkg_name, candidate_missing
    )
    findings.extend(pep562_findings)

    scan_root = Path(args.consumer_repo).resolve() if args.consumer_repo else repo
    direct_files, caller_files, mock_findings = _scan_consumer_and_mocks(scan_root, pkg_name, truly_missing)
    findings.extend(mock_findings)

    if args.emit_bundle:
        _write_audit_bundle(Path(args.emit_bundle).resolve(), diff_text, scan_root, direct_files, caller_files)

    base_replay = (
        _replay_baseline_tests(repo, args.base, args.target, rel_pkg_dir)
        if args.run_base_tests
        else {"executed": False, "returncode": 0}
    )

    severity_counts: dict[str, int] = {}
    for item in findings:
        sev = str(item["severity"])
        severity_counts[sev] = severity_counts.get(sev, 0) + 1

    attestation = create_quipu_attestation(
        payload=json.dumps(
            {
                "pkg": pkg_name,
                "base": args.base,
                "target": args.target,
                "counts": severity_counts,
            },
            sort_keys=True,
        ),
        signer="tqr.package-version-diff-audit",
    )

    return {
        "package_name": pkg_name,
        "package_dir": rel_pkg_dir,
        "base_ref": args.base,
        "target_ref": args.target,
        "branch_series": branch_series,
        "diff_bytes": len(diff_text.encode("utf-8")),
        "consumer_scan": {
            "root": str(scan_root),
            "direct_or_mock_files": len(direct_files),
            "wrapper_caller_files": len(caller_files),
        },
        "severity_counts": severity_counts,
        "findings": findings,
        "base_tests_replay": base_replay,
        "gate0": {"passed": True, "violation": None},
        "attestation": attestation,
    }


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Audit API & runtime compatibility between two Python package git refs.")
    p.add_argument("--repo", default=".", help="Path to the Python package git repository.")
    p.add_argument("--base", required=True, help="Baseline release tag or git ref (e.g. v1.9.1).")
    p.add_argument(
        "--target",
        default="HEAD",
        help="Target release branch, git ref, or WORKTREE for uncommitted edits (default: HEAD).",
    )
    p.add_argument("--branches", default=None, help="Optional comma-separated stacked branch series to verify ancestry.")
    p.add_argument("--package", default=None, help="Optional explicit Python import package name.")
    p.add_argument("--consumer-repo", default=None, help="Optional downstream consumer codebase path to cross-check.")
    p.add_argument("--run-base-tests", action="store_true", help="Replay baseline tests/ unmodified against target.")
    p.add_argument("--emit-bundle", default=None, help="Optional path to write <PACKAGE_DIFF> + <APPLICATION_CODE>.")
    p.add_argument("--json-out", default=None, help="Optional path to write structured JSON report.")
    return p


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    report = run_audit(args)
    rendered = json.dumps(report, indent=2)
    if args.json_out:
        out_path = Path(args.json_out).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(rendered, encoding="utf-8")
    print(
        f"[{report['package_name']}] {report['base_ref']}..{report['target_ref']} | "
        f"findings={len(report['findings'])} {report['severity_counts']} | "
        f"seal={report['attestation']['knot_id']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
