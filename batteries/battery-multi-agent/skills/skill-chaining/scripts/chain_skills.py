"""TQR 247+ Skill-Chaining Dispatcher (`skills/skill-chaining/scripts/chain_skills.py`).

Binds the generic `skill-chaining` OSS package to TQR's 247+ skills, `skills/packs.yaml`,
18-Wing `okf/TUNNELS.yaml`, `okf/registries/skill_workflows_registry.yaml`, and mandatory
`rules/skill-chaining-eloquence-gate.md` (`rostra-debate -> eloquence-*` for human/public outputs).
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

import yaml
from skill_chaining import (
    MAX_STDOUT_CHARS,
    EdgeKind,
    SkillChainOrchestrator,
    SkillChainResult,
    SkillEdge,
    SkillNode,
    SkillPhase,
    SkillStateFuzzValidator,
    compact_json_output,
    extract_fsm_from_markdown,
    is_eloquence_or_comm_skill,
    is_human_or_public_query,
)
from tqr.config import resolve_tqr_home

_ANALYTICAL_ROSTRA_RE = re.compile(
    r"\b(archit|design|strateg|decision|compare|tradeoff|debate|review|audit|research|"
    r"science|legal|policy|release|security|quality|iso|contest|recommend|brief|memo)\b",
    re.IGNORECASE,
)
_RECOMMEND_TERM_RE = re.compile(r"[a-z0-9]{3,}")


def _tqr_paths(root: Path | None = None) -> tuple[Path, Path, Path, Path, Path]:
    home = root if root is not None else resolve_tqr_home()
    return (
        home / "skills",
        home / "skills" / "packs.yaml",
        home / "okf" / "TUNNELS.yaml",
        home / "okf" / "registries" / "skill_workflows_registry.yaml",
        home / "var" / "indexes" / "tqr_skill_mesh.db",
    )


def load_tqr_workflows(registry_path: Path | None = None) -> list[dict[str, Any]]:
    """Load the 32-workflow TQR Skill Workflows Register."""
    path = registry_path or (resolve_tqr_home() / "okf" / "registries" / "skill_workflows_registry.yaml")
    if not path.is_file():
        return []
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        return []
    wfs = data.get("workflows")
    return [w for w in wfs if isinstance(w, dict)] if isinstance(wfs, list) else []


def _enrich_tqr_mesh(orch: SkillChainOrchestrator, tunnels_path: Path) -> None:
    """Wire Knowledge Palace 18-Wing tunnels and rostra-debate -> eloquence-* cadence edges."""
    nodes = orch.mesh.nodes
    if tunnels_path.is_file():
        tdata = yaml.safe_load(tunnels_path.read_text(encoding="utf-8"))
        tunnels = tdata.get("tunnels") if isinstance(tdata, dict) else None
        if isinstance(tunnels, list):
            # Map domain prefix -> first matching skill in mesh
            domain_rep: dict[str, str] = {}
            for sid in sorted(nodes):
                for dom in ("public_module", "public_module", "science", "quality", "eloquence", "public_module", "decision", "coding", "rust", "python", "quipu", "okf", "agents"):
                    if dom in sid and dom not in domain_rep:
                        domain_rep[dom] = sid
            for tun in tunnels:
                if not isinstance(tun, dict):
                    continue
                src_w = str(tun.get("from") or "").split("_", 1)[0]
                dst_w = str(tun.get("to") or "").split("_", 1)[0]
                u = domain_rep.get(src_w)
                v = domain_rep.get(dst_w)
                if u and v and u != v:
                    orch.mesh.add_edge(
                        SkillEdge(source=u, target=v, kind=EdgeKind.BRIDGES_DOMAIN, weight=2.4, reason=f"tunnel:{tun.get('id', '')}")
                    )

    if "rostra-debate" in nodes:
        for py_id in (
            "python-pro",
            "python-project-scaffolding",
            "python-defense-in-depth",
            "python-performance-optimization",
            "python-testing-patterns",
            "python-release-workflow",
        ):
            if py_id in nodes:
                orch.mesh.add_edge(
                    SkillEdge(
                        source=py_id,
                        target="rostra-debate",
                        kind=EdgeKind.BRIDGES_DOMAIN,
                        weight=3.8,
                        reason="python_architecture_adversarial_review",
                    )
                )

    if "rostra-debate" in nodes:
        for eloq_id in (
            "eloquence-architect",
            "eloquence-plain-language-ia",
            "eloquence-executive-memo",
            "eloquence-scientific-manuscript",
            "eloquence-ukrainian-latinitas",
            "eloquence-social-publisher",
            "eloquence-forensic-debate",
            "eloquence-negotiation-dialogue",
        ):
            if eloq_id in nodes:
                orch.mesh.add_edge(
                    SkillEdge(
                        source="rostra-debate",
                        target=eloq_id,
                        kind=EdgeKind.POLISHES_OUTPUT,
                        weight=4.5,
                        reason="rostra_pre_eloquence_cadence",
                    )
                )
    orch.mesh.ensure_connected_mesh()


def build_tqr_orchestrator(*, root: Path | None = None, persist: bool = False) -> SkillChainOrchestrator:
    """Build SkillChainOrchestrator across all 247+ TQR skills, packs, and 18-Wing tunnels."""
    skills_dir, packs_file, tunnels_file, _, db_path = _tqr_paths(root)
    orch = SkillChainOrchestrator.from_directory(
        skills_dir,
        packs_file=packs_file,
        db_path=db_path if persist else None,
    )
    _enrich_tqr_mesh(orch, tunnels_file)
    if persist and orch.db is not None:
        orch.db.upsert_all(list(orch.mesh.nodes.values()), orch.mesh.edges)
    return orch


def _pick_tqr_terminal_eloquence(query: str, nodes: dict[str, SkillNode]) -> SkillNode | None:
    ql = query.lower()
    preferred: list[str]
    if any(k in ql for k in ("ukrainian", "non-English text", "public_module", "non-English text", "latinitas")):
        preferred = ["eloquence-ukrainian-latinitas", "eloquence-ukrainian-euphony", "eloquence-architect"]
    elif any(k in ql for k in ("executive", "board", "memo", "public_module", "decision", "investment")):
        preferred = ["eloquence-executive-memo", "eloquence-plain-language-ia", "eloquence-architect"]
    elif any(k in ql for k in ("science", "scientific", "paper", "manuscript", "research", "study")):
        preferred = ["eloquence-scientific-manuscript", "eloquence-academic-editorial", "eloquence-architect"]
    elif any(k in ql for k in ("linkedin", "medium", "social", "blog", "post", "keynote", "speech")):
        preferred = ["eloquence-social-publisher", "eloquence-story-keynote", "eloquence-architect"]
    else:
        preferred = ["eloquence-architect", "eloquence-plain-language-ia", "human-prose-craft"]
    for pid in preferred:
        if pid in nodes:
            return nodes[pid]
    return next((n for n in sorted(nodes.values(), key=lambda x: x.skill_id) if is_eloquence_or_comm_skill(n)), None)


_DOMAIN_EXCLUDED_TERMINAL_PREFIXES: dict[str, tuple[str, ...]] = {
    "os_kernel": ("public-pack",),
    "coding": ("public-pack",),
    "platform": ("public-pack",),
    "public_module": ("public-pack",),
    "eloquence": ("public-pack",),
}


def _prune_domain_scope(orch: SkillChainOrchestrator, domain_scope: str) -> None:
    scope = domain_scope.strip().lower()
    if not scope or scope in {"all", "public_module"}:
        return
    excluded_prefixes = _DOMAIN_EXCLUDED_TERMINAL_PREFIXES.get(scope, ())
    if not excluded_prefixes:
        return
    for sid in list(orch.mesh.nodes.keys()):
        if any(sid.startswith(p) for p in excluded_prefixes):
            orch.mesh.nodes.pop(sid, None)
    orch.mesh.edges = [
        e
        for e in orch.mesh.edges
        if e.source in orch.mesh.nodes and e.target in orch.mesh.nodes
    ]


def _run_registered_workflow(
    orch: SkillChainOrchestrator,
    query: str,
    *,
    intent: str,
    allow_mutation: bool,
    human_facing: bool,
    workflow_id: str,
    trials: int,
    root: Path | None,
) -> SkillChainResult:
    _, _, _, reg_path, _ = _tqr_paths(root)
    wfs = {w["workflow_id"]: w for w in load_tqr_workflows(reg_path)}
    wf = wfs.get(workflow_id)
    if wf is None:
        return SkillChainResult(
            status="REJECTED",
            query=query,
            intent=intent,
            chain_length=0,
            workflow_id=workflow_id,
            reason=f"unknown_workflow:{workflow_id}",
        )
    wf_skills = [str(s) for s in wf.get("skills", [])]
    chain = [orch.mesh.nodes[s] for s in wf_skills if s in orch.mesh.nodes]
    wf_human = bool(wf.get("public_or_human_output", False)) or human_facing
    sf = orch.validator.verify_chain(
        chain,
        allow_mutation=allow_mutation,
        human_facing=wf_human,
        mesh_has_eloquence=True,
        trials=trials,
    )
    if not sf.mutation_gate_ok:
        return SkillChainResult(
            status="REJECTED",
            query=query,
            intent=intent,
            human_facing=wf_human,
            chain_length=len(chain),
            statefuzz=sf,
            workflow_id=workflow_id,
            reason="MUTATION_GATE_BLOCKED: pass --mutate / allow_mutation=True",
        )
    if not sf.valid:
        return SkillChainResult(
            status="REJECTED",
            query=query,
            intent=intent,
            human_facing=wf_human,
            chain_length=len(chain),
            statefuzz=sf,
            workflow_id=workflow_id,
            reason=f"STATEFUZZ_VIOLATION: {', '.join(sf.violations)}",
        )
    return orch.run(
        f"{wf.get('title', workflow_id)}: {query}",
        intent=intent,
        allow_mutation=allow_mutation,
        human_facing=wf_human,
        trials=trials,
        max_skills=len(chain),
        workflow_id=workflow_id,
    )


def _rebuild_chain_with_eloquence(
    orch: SkillChainOrchestrator,
    chain_nodes: list[SkillNode],
    eloq_node: SkillNode,
    use_rostra: bool,
    max_skills: int,
) -> list[SkillNode]:
    non_eloq = [
        n
        for n in chain_nodes
        if not is_eloquence_or_comm_skill(n) and n.skill_id != "rostra-debate"
    ]
    tail_mut = non_eloq.pop() if non_eloq and non_eloq[-1].mutating else None
    prefix_reserved = (3 if tail_mut else 2) if (use_rostra and "rostra-debate" in orch.mesh.nodes) else (2 if tail_mut else 1)
    prefix = non_eloq[: max(1, max_skills - prefix_reserved)]
    middle = (
        [orch.mesh.nodes["rostra-debate"], eloq_node]
        if (use_rostra and "rostra-debate" in orch.mesh.nodes)
        else [eloq_node]
    )
    return [*prefix, *middle, *([tail_mut] if tail_mut else [])]


def _enforce_terminal_eloquence(
    orch: SkillChainOrchestrator,
    res: SkillChainResult,
    query: str,
    *,
    intent: str,
    allow_mutation: bool,
    with_rostra: bool | None,
    trials: int,
    max_skills: int,
) -> SkillChainResult:
    chain_nodes = [orch.mesh.nodes[st.skill_id] for st in res.steps if st.skill_id in orch.mesh.nodes]
    eloq_node = _pick_tqr_terminal_eloquence(query, orch.mesh.nodes)
    if eloq_node is None:
        return res
    use_rostra = with_rostra if with_rostra is not None else bool(_ANALYTICAL_ROSTRA_RE.search(query))
    new_chain = _rebuild_chain_with_eloquence(orch, chain_nodes, eloq_node, use_rostra, max_skills)
    sf_new = orch.validator.verify_chain(
        new_chain,
        allow_mutation=allow_mutation,
        human_facing=True,
        mesh_has_eloquence=True,
        trials=trials,
    )
    if not sf_new.valid:
        return res

    from skill_chaining import SkillChainStep, SkillFilamentThread

    thread = SkillFilamentThread(f"tqr-skill-chain-{intent}")
    steps = [
        SkillChainStep(
            step_index=i,
            skill_id=n.skill_id,
            phase=n.phase,
            summary=n.description[:140],
            token_cost_est=n.token_cost_est,
            symbios_signal=thread.record_step(n.skill_id, n.phase.value, "OK"),
        )
        for i, n in enumerate(new_chain)
    ]
    total_cost = sum(n.token_cost_est for n in new_chain)
    all_cost = max(total_cost + 1, sum(n.token_cost_est for n in orch.mesh.nodes.values()))
    chain_names = " -> ".join(f"{n.skill_id}[{n.phase.value}]" for n in new_chain)
    return SkillChainResult(
        status="SUCCESS",
        query=query,
        intent=intent,
        human_facing=True,
        chain_length=len(new_chain),
        steps=steps,
        statefuzz=sf_new,
        tokens_saved_ratio=max(0.0, 1.0 - total_cost / all_cost),
        progress_margin=sum(n.capability_gain for n in new_chain) - (total_cost / 16000.0),
        total_token_cost=total_cost,
        filament_thread=thread.summary(),
        synthesis=f"TQR {len(new_chain)}-skill chain ({sf_new.passed_trials}/{sf_new.trials} StateFuzz walks, human_facing=True): {chain_names}.",
        mermaid=orch.mesh.to_mermaid(new_chain),
    )


def run_tqr_skill_chain(
    query: str,
    *,
    intent: str = "auto",
    allow_mutation: bool = False,
    human_facing: bool = False,
    with_rostra: bool | None = None,
    workflow_id: str = "",
    domain_scope: str = "",
    trials: int = 200,
    max_skills: int = 6,
    root: Path | None = None,
) -> SkillChainResult:
    """Compile and StateFuzz-verify a TQR skill chain enforcing terminal eloquence + rostra cadence."""
    orch = build_tqr_orchestrator(root=root, persist=False)
    _prune_domain_scope(orch, domain_scope)
    if workflow_id:
        return _run_registered_workflow(
            orch,
            query,
            intent=intent,
            allow_mutation=allow_mutation,
            human_facing=human_facing,
            workflow_id=workflow_id,
            trials=trials,
            root=root,
        )

    effective_human = is_human_or_public_query(query, intent, human_facing=human_facing)
    res = orch.run(
        query,
        intent=intent,
        allow_mutation=allow_mutation,
        human_facing=effective_human,
        trials=trials,
        max_skills=max_skills,
    )
    if res.status != "SUCCESS" or not effective_human:
        return res
    return _enforce_terminal_eloquence(
        orch,
        res,
        query,
        intent=intent,
        allow_mutation=allow_mutation,
        with_rostra=with_rostra,
        trials=trials,
        max_skills=max_skills,
    )


def validate_workflows_registry(root: Path | None = None) -> dict[str, Any]:
    """Validate all 32 workflows in okf/registries/skill_workflows_registry.yaml."""
    orch = build_tqr_orchestrator(root=root, persist=False)
    _, _, _, reg_path, _ = _tqr_paths(root)
    wfs = load_tqr_workflows(reg_path)
    missing_skills: list[str] = []
    eloquence_violations: list[str] = []
    fsm_failures: list[str] = []
    by_modality: dict[str, int] = {}
    rostra_before_eloquence_count = 0

    for wf in wfs:
        wid = str(wf.get("workflow_id") or "")
        mod = str(wf.get("modality") or "")
        by_modality[mod] = by_modality.get(mod, 0) + 1
        skills = [str(s) for s in (wf.get("skills") or [])]
        for s in skills:
            if s not in orch.mesh.nodes:
                missing_skills.append(f"{wid}:{s}")
        nodes = [orch.mesh.nodes[s] for s in skills if s in orch.mesh.nodes]
        pub = bool(wf.get("public_or_human_output", False))
        mut = bool(wf.get("mutating", False))
        rep = orch.validator.verify_chain(
            nodes,
            allow_mutation=mut,
            human_facing=pub,
            mesh_has_eloquence=True,
            token_budget=24000,
            trials=50,
        )
        if not rep.eloquence_gate_ok:
            eloquence_violations.append(wid)
        if not rep.valid:
            fsm_failures.append(f"{wid}:{','.join(rep.violations)}")
        for i in range(len(skills) - 1):
            if skills[i] == "rostra-debate" and skills[i + 1] in orch.mesh.nodes and is_eloquence_or_comm_skill(orch.mesh.nodes[skills[i + 1]]):
                rostra_before_eloquence_count += 1

    ok = (not missing_skills) and (not eloquence_violations) and (not fsm_failures) and len(wfs) >= 32
    return {
        "ok": ok,
        "total_workflows": len(wfs),
        "by_modality": by_modality,
        "rostra_before_eloquence_count": rostra_before_eloquence_count,
        "missing_skills": missing_skills,
        "eloquence_violations": eloquence_violations,
        "fsm_failures": fsm_failures,
    }


def export_tqr_docs(root: Path | None = None) -> dict[str, Any]:
    """Generate Dual-Ledger SKILL_WORKFLOWS_REGISTER.md and tqr_skill_mesh_taxonomy.md (< 22 KB each)."""
    home = root if root is not None else resolve_tqr_home()
    refs_dir = home / "skills" / "skill-chaining" / "references"
    refs_dir.mkdir(parents=True, exist_ok=True)
    orch = build_tqr_orchestrator(root=home, persist=False)
    wfs = load_tqr_workflows(home / "okf" / "registries" / "skill_workflows_registry.yaml")
    val = validate_workflows_registry(root=home)

    # 1. SKILL_WORKFLOWS_REGISTER.md (Dual-Ledger: grouped summary + full 32-workflow register)
    reg_lines = [
        "---",
        "type: Reference",
        'title: "TQR Skill Workflows Register (32 Canonical Paths)"',
        'description: "Dual-ledger register of 32 StateFuzz-verified TQR workflows across universal, usual, possible, and desired modalities with terminal eloquence and rostra pre-adjudication."',
        "tags: [tqr, skill-chaining, workflows, eloquence, rostra, registry]",
        "status: active",
        'generated: { by: "script:chain_skills.py", at: "2026-12-16T08:00:00Z" }',
        "verified: []",
        'stale_after: "2027-06-16"',
        "---",
        "",
        "# TQR Skill Workflows Register",
        "",
        "## 1. Grouped Modality Summary",
        "",
        f"- **Total Workflows:** `{val['total_workflows']}` (`rostra-debate -> eloquence-*` pairs: `{val['rostra_before_eloquence_count']}`)",
        "- **Mandatory Tail Gate:** Every workflow with `public_or_human_output: true` enforces an Eloquence skill in `skills[-2:]`.",
        "",
        "| Modality | Count | Purpose |",
        "| :--- | :---: | :--- |",
        "| `universal` | " + str(val["by_modality"].get("universal", 0)) + " | Core cross-domain SDD, debugging, research, release & Palace loops |",
        "| `usual` | " + str(val["by_modality"].get("usual", 0)) + " | Day-to-day review, public_module, public_module, ISO quality & social publishing |",
        "| `possible` | " + str(val["by_modality"].get("possible", 0)) + " | Divergent ideation, Rust porting, contested debates & portable subsets |",
        "| `desired` | " + str(val["by_modality"].get("desired", 0)) + " | Gold-standard formal TDD, SemVer, science, legal & Kaizen loops |",
        "",
        "## 2. Full Alphabetical Register",
        "",
        "| Workflow ID | Modality | Public/Human | Skill Chain |",
        "| :--- | :--- | :---: | :--- |",
    ]
    for wf in sorted(wfs, key=lambda x: str(x.get("workflow_id", ""))):
        wid = str(wf.get("workflow_id", ""))
        mod = str(wf.get("modality", ""))
        pub = "yes" if wf.get("public_or_human_output") else "no"
        chain_s = " -> ".join(str(s) for s in (wf.get("skills") or []))
        reg_lines.append(f"| `{wid}` | `{mod}` | {pub} | `{chain_s}` |")

    reg_path = refs_dir / "SKILL_WORKFLOWS_REGISTER.md"
    reg_path.write_text("\n".join(reg_lines) + "\n", encoding="utf-8")

    # 2. tqr_skill_mesh_taxonomy.md (< 22 KB)
    conn = orch.mesh.connectivity_report()
    tax_lines = [
        "---",
        "type: Reference",
        'title: "TQR 247-Skill Connected Mesh Taxonomy"',
        'description: "Phase and category distribution, connectivity metrics, and adversarial pairings across all 247 TQR skills."',
        "tags: [tqr, skill-chaining, taxonomy, mesh]",
        "status: active",
        'generated: { by: "script:chain_skills.py", at: "2026-12-16T08:00:00Z" }',
        "verified: []",
        'stale_after: "2027-06-16"',
        "---",
        "",
        "# TQR Skill Mesh Taxonomy",
        "",
        f"- **Total Skills:** `{conn['total_skills']}` | **Total Edges:** `{conn['total_edges']}` | **Connected Components:** `{conn['connected_components']}` | **Isolated:** `{conn['isolated_count']}` | **Avg Degree:** `{conn['avg_degree']}`",
        "",
        "## Phase Distribution",
        "",
        "| Phase | Count | Sample Skills |",
        "| :--- | :---: | :--- |",
    ]
    for ph in SkillPhase:
        members = sorted(n.skill_id for n in orch.mesh.nodes.values() if n.phase == ph)
        if members:
            sample = ", ".join(f"`{m}`" for m in members[:5])
            tax_lines.append(f"| `{ph.value}` | {len(members)} | {sample} |")

    tax_lines.extend(["", "## Edge Topology Breakdown", "", "| Edge Kind | Count |", "| :--- | :---: |"])
    for ek, cnt in sorted(conn["by_edge_kind"].items()):
        tax_lines.append(f"| `{ek}` | {cnt} |")

    tax_path = refs_dir / "tqr_skill_mesh_taxonomy.md"
    tax_path.write_text("\n".join(tax_lines) + "\n", encoding="utf-8")
    return {
        "ok": True,
        "register_bytes": reg_path.stat().st_size,
        "taxonomy_bytes": tax_path.stat().st_size,
        "total_skills": conn["total_skills"],
        "total_workflows": val["total_workflows"],
    }


def export_tqr_quipu(*, root: Path | None = None) -> dict[str, Any]:
    """Serialize the 247-skill mesh & 32-workflow register as a sealed QUIPU/2.1 document (# Spec Sec. 1.12)."""
    from quipu import (
        DEFAULT_SCHEMA_DIALECT,
        DEFAULT_SCHEMA_URI,
        QUIPU_V2_1,
        benchmark_quipu_vs_json,
        data_to_quipu,
        dump_quipu,
        validate_quipu_2_1,
        verify_quipu,
    )

    home = root if root is not None else resolve_tqr_home()
    orch = build_tqr_orchestrator(root=home, persist=False)
    conn = orch.mesh.connectivity_report()
    summary = orch.mesh.summary()
    wfs = load_tqr_workflows(home / "okf" / "registries" / "skill_workflows_registry.yaml")

    phase_rows = [
        {"phase": str(ph), "count": int(cnt)}
        for ph, cnt in sorted(summary["by_phase"].items())
    ]
    workflow_rows = [
        {
            "idx": idx,
            "workflow_id": str(wf["workflow_id"]),
            "modality": str(wf["modality"]),
            "public_or_human_output": bool(wf.get("public_or_human_output", False)),
            "mutating": bool(wf.get("mutating", False)),
            "rostra_before_eloquence": bool(
                "rostra-debate" in wf.get("skills", [])
                and any(
                    s in orch.mesh.nodes and is_eloquence_or_comm_skill(orch.mesh.nodes[s])
                    for s in wf.get("skills", [])[-2:]
                )
            ),
            "skill_count": len(wf.get("skills", [])),
            "chain_arrow": " -> ".join(str(s) for s in wf.get("skills", [])),
        }
        for idx, wf in enumerate(wfs, start=1)
    ]

    payload: dict[str, Any] = {
        "@info": {
            "title": "TQR Connected Skill Mesh & 32-Workflow Register",
            "version": "2027.01.04",
            "summary": "QUIPU/2.1 schema-first attested register of 247 skills, 1005+ edges, and 32 canonical workflows.",
        },
        "@components": {
            "schemas": {
                "PhaseRow": {
                    "type": "object",
                    "required": ["phase", "count"],
                    "properties": {
                        "phase": {"type": "string", "minLength": 1},
                        "count": {"type": "integer", "minimum": 1},
                    },
                },
                "WorkflowRow": {
                    "type": "object",
                    "required": [
                        "idx",
                        "workflow_id",
                        "modality",
                        "public_or_human_output",
                        "mutating",
                        "rostra_before_eloquence",
                        "skill_count",
                        "chain_arrow",
                    ],
                    "properties": {
                        "idx": {"type": "integer", "minimum": 1},
                        "workflow_id": {"type": "string", "minLength": 3},
                        "modality": {"enum": ["universal", "usual", "possible", "desired"]},
                        "public_or_human_output": {"type": "boolean"},
                        "mutating": {"type": "boolean"},
                        "rostra_before_eloquence": {"type": "boolean"},
                        "skill_count": {"type": "integer", "minimum": 2},
                        "chain_arrow": {"type": "string", "minLength": 5},
                    },
                },
            }
        },
        "@operations": {
            "planSkillChain": {
                "summary": "Synthesize StateFuzz-verified skill chain",
                "idempotent": True,
                "input": {
                    "type": "object",
                    "required": ["query"],
                    "properties": {"query": {"type": "string", "minLength": 1}},
                },
                "output": {
                    "type": "object",
                    "required": ["chain"],
                    "properties": {
                        "chain": {"type": "array", "minItems": 1, "items": {"type": "string"}}
                    },
                },
            }
        },
        "@contracts": {
            "statefuzz_laws": 7,
            "mandatory_eloquence_gate": "rules/skill-chaining-eloquence-gate.md",
            "factory_knot_ref": "quipu://software_factory.lines.v2_0_0#/conveyor_stages",
        },
        "@schema": {
            "type": "object",
            "required": [
                "mesh_meta",
                "factory_conveyor_ref",
                "phase_distribution",
                "workflows",
            ],
            "properties": {
                "mesh_meta": {
                    "type": "object",
                    "required": ["total_skills", "total_edges", "connected_components", "isolated_count"],
                    "properties": {
                        "total_skills": {"type": "integer", "minimum": 200},
                        "total_edges": {"type": "integer", "minimum": 200},
                        "connected_components": {"type": "integer", "const": 1},
                        "isolated_count": {"type": "integer", "const": 0},
                    },
                },
                "factory_conveyor_ref": {"$ref": "quipu://software_factory.lines.v2_0_0#/conveyor_stages"},
                "phase_distribution": {
                    "type": "array",
                    "minItems": 6,
                    "items": {"$ref": "#/@components/schemas/PhaseRow"},
                },
                "workflows": {
                    "type": "array",
                    "minItems": 32,
                    "items": {"$ref": "#/@components/schemas/WorkflowRow"},
                },
            },
        },
        "mesh_meta": {
            "total_skills": int(conn["total_skills"]),
            "total_edges": int(conn["total_edges"]),
            "connected_components": int(conn["connected_components"]),
            "isolated_count": int(conn["isolated_count"]),
        },
        "factory_conveyor_ref": "quipu://software_factory.lines.v2_0_0#/conveyor_stages",
        "phase_distribution": phase_rows,
        "workflows": workflow_rows,
    }

    doc = data_to_quipu(
        payload,
        doc_id="tqr.skill_chaining.v2_1",
        mode="sealed",
        version=QUIPU_V2_1,
        schema_uri=DEFAULT_SCHEMA_URI,
        dialect=DEFAULT_SCHEMA_DIALECT,
    )
    wire = dump_quipu(doc, recompute_seal=True)
    out_path = home / "okf" / "registries" / "skill_workflows.quipu"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(wire, encoding="utf-8")

    rep = verify_quipu(wire)
    s_rep = validate_quipu_2_1(wire)
    bench = benchmark_quipu_vs_json(payload)
    return {
        "ok": bool(rep.get("valid") and s_rep.get("valid")),
        "path": str(out_path),
        "knot": rep.get("knot"),
        "verdict": rep.get("verdict"),
        "laws_checked": rep.get("laws_checked"),
        "schema_findings": s_rep.get("findings_count"),
        "quipu_sealed_chars": bench.get("quipu_sealed_chars"),
        "json_pretty_chars": bench.get("json_pretty_chars"),
        "savings_vs_pretty_json_pct": bench.get("savings_vs_pretty_json_pct"),
        "roundtrip_exact": bench.get("roundtrip_exact"),
    }


def verify_tqr_quipu(*, root: Path | None = None) -> dict[str, Any]:
    """Verify the sealed QUIPU/2.1 skill_workflows.quipu registry across all 12 QLAWs."""
    from quipu import validate_quipu_2_1, verify_quipu

    home = root if root is not None else resolve_tqr_home()
    qpath = home / "okf" / "registries" / "skill_workflows.quipu"
    if not qpath.is_file():
        return {"ok": False, "error": f"Missing {qpath}"}
    wire = qpath.read_text(encoding="utf-8")
    rep = verify_quipu(wire)
    s_rep = validate_quipu_2_1(wire)
    return {
        "ok": bool(rep.get("valid") and s_rep.get("valid")),
        "path": str(qpath),
        "version": rep.get("version"),
        "knot": rep.get("knot"),
        "verdict": rep.get("verdict"),
        "laws_checked": rep.get("laws_checked"),
        "findings_count": s_rep.get("findings_count"),
    }


def _build_cli_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="chain_skills.py", description="TQR 247-skill connected mesh & StateFuzz CLI")
    sub = parser.add_subparsers(dest="command", required=True)
    for cmd in ("init", "summary", "mesh-check", "catalog", "export-docs", "export-quipu", "verify-quipu", "benchmark"):
        sub.add_parser(cmd)

    p_s = sub.add_parser("search")
    p_s.add_argument("query")
    p_s.add_argument("--limit", type=int, default=12)

    p_f = sub.add_parser("friends")
    p_f.add_argument("skill_id")

    p_o = sub.add_parser("opponents")
    p_o.add_argument("skill_id")

    p_nb = sub.add_parser("neighbors")
    p_nb.add_argument("skill_id")
    p_nb.add_argument("--hops", type=int, default=2)

    p_p = sub.add_parser("path")
    p_p.add_argument("source_skill")
    p_p.add_argument("target_skill")
    p_p.add_argument("-k", type=int, default=3)

    p_wf = sub.add_parser("workflows")
    p_wf.add_argument("--modality", default=None)
    p_wf.add_argument("--validate", action="store_true")

    p_rec = sub.add_parser("recommend")
    p_rec.add_argument("query")
    p_rec.add_argument("--limit", type=int, default=5)

    p_fz = sub.add_parser("fuzz")
    p_fz.add_argument("plan_path", type=Path)
    p_fz.add_argument("--trials", type=int, default=200)

    p_run = sub.add_parser("run")
    p_run.add_argument("query")
    p_run.add_argument("-i", "--intent", default="auto")
    p_run.add_argument("-m", "--mutate", action="store_true")
    p_run.add_argument("--public", "--human-facing", dest="human_facing", action="store_true")
    p_run.add_argument("--with-rostra", action="store_true", default=None)
    p_run.add_argument("--workflow", default="")
    p_run.add_argument("--domain-scope", default="")
    p_run.add_argument("--trials", type=int, default=200)
    p_run.add_argument("--full", action="store_true")
    return parser


def _cmd_workflows(args: argparse.Namespace) -> int:
    if args.validate:
        v = validate_workflows_registry()
        print(compact_json_output(v))
        return 0 if v["ok"] else 1
    wfs = load_tqr_workflows()
    if args.modality:
        wfs = [w for w in wfs if str(w.get("modality")) == args.modality]
    print(
        compact_json_output(
            {
                "count": len(wfs),
                "workflows": [
                    {"workflow_id": w["workflow_id"], "modality": w["modality"], "skills": w["skills"]}
                    for w in wfs
                ],
            }
        )
    )
    return 0


def _cmd_recommend(args: argparse.Namespace) -> int:
    terms = set(_RECOMMEND_TERM_RE.findall(args.query.lower()))
    wfs = load_tqr_workflows()
    ranked = []
    for w in wfs:
        blob = f"{w['workflow_id']} {w['title']} {w['description']} {' '.join(w['skills'])}".lower()
        ov = len(terms & set(_RECOMMEND_TERM_RE.findall(blob)))
        ranked.append((ov, w))
    ranked.sort(key=lambda item: (-item[0], str(item[1]["workflow_id"])))
    print(compact_json_output({"query": args.query, "recommendations": [w for _, w in ranked[: args.limit]]}))
    return 0


def _run_standalone_command(args: argparse.Namespace) -> int | None:
    if args.command == "export-docs":
        print(compact_json_output(export_tqr_docs()))
        return 0
    if args.command in {"export-quipu", "verify-quipu"}:
        rep = export_tqr_quipu() if args.command == "export-quipu" else verify_tqr_quipu()
        print(compact_json_output(rep))
        return 0 if rep.get("ok") else 1
    if args.command == "fuzz":
        spec = extract_fsm_from_markdown(args.plan_path)
        rep = SkillStateFuzzValidator().fuzz_spec(spec, trials=args.trials)
        print(json.dumps(rep, indent=2))
        return 0 if rep.get("valid") else 1
    if args.command == "workflows":
        return _cmd_workflows(args)
    if args.command == "recommend":
        return _cmd_recommend(args)
    if args.command == "run":
        res = run_tqr_skill_chain(
            args.query,
            intent=args.intent,
            allow_mutation=bool(args.mutate),
            human_facing=bool(args.human_facing),
            with_rostra=args.with_rostra,
            workflow_id=args.workflow,
            domain_scope=args.domain_scope,
            trials=args.trials,
        )
        print(compact_json_output(res.to_dict(compact=not args.full), limit=MAX_STDOUT_CHARS))
        return 0 if res.status == "SUCCESS" else 1
    return None


def _run_orchestrator_command(args: argparse.Namespace) -> int:
    orch = build_tqr_orchestrator(persist=(args.command == "init"))
    if args.command in {"init", "summary"}:
        print(compact_json_output(orch.mesh.summary()))
        return 0
    if args.command == "mesh-check":
        rep = orch.mesh.connectivity_report()
        print(compact_json_output(rep))
        return 0 if rep["isolated_count"] == 0 and rep["connected_components"] == 1 else 1
    if args.command == "catalog":
        rows = [
            {"skill_id": n.skill_id, "phase": n.phase.value, "category": n.category}
            for n in sorted(orch.mesh.nodes.values(), key=lambda x: x.skill_id)
        ]
        print(compact_json_output({"count": len(rows), "skills": rows[:80]}))
        return 0
    if args.command == "search":
        hits = orch.mesh.search(args.query, limit=args.limit)
        print(
            compact_json_output(
                {
                    "query": args.query,
                    "count": len(hits),
                    "hits": [{"skill_id": h.skill_id, "phase": h.phase.value} for h in hits],
                }
            )
        )
        return 0
    if args.command in {"friends", "opponents"}:
        fn = orch.mesh.friends if args.command == "friends" else orch.mesh.opponents
        print(compact_json_output({"skill_id": args.skill_id, args.command: fn(args.skill_id)}))
        return 0
    if args.command == "neighbors":
        print(compact_json_output(orch.mesh.neighbors(args.skill_id, hops=args.hops)))
        return 0
    if args.command == "path":
        paths = orch.mesh.alternative_paths(args.source_skill, args.target_skill, k=args.k)
        print(compact_json_output({"source": args.source_skill, "target": args.target_skill, "found": bool(paths), "paths": paths}))
        return 0 if paths else 1
    if args.command == "benchmark":
        print(compact_json_output(orch.benchmark()))
        return 0
    return 1


def main(argv: list[str] | None = None) -> int:
    args = _build_cli_parser().parse_args(argv)
    standalone_rc = _run_standalone_command(args)
    if standalone_rc is not None:
        return standalone_rc
    return _run_orchestrator_command(args)


if __name__ == "__main__":
    raise SystemExit(main())
