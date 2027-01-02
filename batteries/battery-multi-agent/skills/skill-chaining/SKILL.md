---
type: Skill
name: skill-chaining
title: "Skill Chaining"
description: "Orchestrate, chain, and verify multi-skill agent workflows across TQR skills using SkillMesh pathfinding, 4-modality workflows, StateFuzz 7-invariant FSM verification, and mandatory terminal eloquence gates."
status: stable
tags: [tqr, skill, battery-multi-agent]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: ["human:maintainer"]
stale_after: "2027-06-28"
---

## 📐 TQR Concept Contract

```yaml
routing:
  when:
    [
      skill-chaining,
      skill-chain,
      skill-mesh,
      statefuzz,
      workflows,
      skill-workflows,
      rostra-eloquence,
    ]
  reads:
    - ../../rules/battery-multi-agent.md
    - ../../ccm/README.md
  never_load:
    - tests/fixtures/
  tools: [run_command, read_file, call_mcp_tool]
  computations: ["tqr fleet --json", "tqr qloom --json"]
  complements:
    [
      tool-chaining,
      rostra-debate,
      eloquence-architect,
      tqr-palace,
      dynamic-workflow,
      parallel-agent-orchestration,
    ]
  artifact: optional
```

# Skill: Skill Chaining (247+ Connected Skill Mesh & StateFuzz FSM)

Composes TQR's **247+ skills**, `skills/packs.yaml`, 18-Wing `okf/TUNNELS.yaml`, and the 32-workflow register (`okf/registries/skill_workflows_registry.yaml`) into a single connected, StateFuzz-verified execution graph (`<= 8,000`-char output ceiling).

```mermaid
flowchart LR
    Query["User Task / Goal"] --> Dispatch["chain_skills.py / tqr skill-chain"]
    Dispatch --> Mesh["247-Skill Connected Mesh<br/>(packs.yaml + 18-Wing TUNNELS)"]
    Mesh --> Rostra["rostra-debate<br/>(Analytical / Contested Claims)"]
    Rostra --> Eloq["Terminal Eloquence Skill<br/>(Mandatory for Public / Human Output)"]
    Eloq --> Fuzz["StateFuzz 7-Law Engine<br/>(200+ Walks, Generator!=Critic, L_c<=L_d)"]
```

---

## 1. Mandatory Rules & Oracles

1. **Full Any-to-Any Connected Mesh:** Every skill connects via `COMPLEMENTS`, `PACK_SIBLING`, `PIPES_TO`, `CRITIQUES`, `BRIDGES_DOMAIN`, and `POLISHES_OUTPUT` edges (`connected_components == 1`, `isolated_count == 0`). Use `path <src> <dst>` to discover multi-hop bridges between any two skills.
2. **Mandatory Terminal Eloquence & `rostra-debate` Cadence (`skill-chaining-eloquence-gate.md`):** Whenever the final output is public or sent to humans (`--public`, `--human-facing`, `documentation`/`release`/`communication`/`publishing` intents, or public/human cues), an Eloquence/Communication skill **MUST** sit in `chain[-2:]`, frequently preceded immediately by `rostra-debate` (`... -> rostra-debate -> eloquence-*`).
3. **7-Invariant StateFuzz & Two-Tier `MUTATION_GATE`:** Every compiled chain runs 200+ seeded FSM walks and enforces `Generator != Critic`, $L_c \le L_d$, and explicit `--mutate` gating for mutating skills.
4. **Dual-Parser YAML FSM Contract (`fsm-engine` + `skill-chain fuzz`):** Format FSM `yaml` blocks with bracketed flow lists `states: [...]` (`2..32` states) and `terminals: [...]` (zero outgoing edges) plus `- { from: <src>, to: <dst> }` transition rows so both `statefuzz` (`simple_yaml_parse`) and `skill-chain fuzz` parse and verify them identically.

---

## 2. StateFuzz FSM Specification

```yaml
states: [discover_s, plan_s, execute_s, critique_s, verify_s, mutation_gate_s, synthesize_s, halt_s]
start: discover_s
terminals: [synthesize_s, halt_s]
transitions:
  - { from: discover_s, to: plan_s }
  - { from: discover_s, to: halt_s }
  - { from: plan_s, to: execute_s }
  - { from: plan_s, to: verify_s }
  - { from: plan_s, to: halt_s }
  - { from: execute_s, to: critique_s }
  - { from: execute_s, to: halt_s }
  - { from: critique_s, to: execute_s }
  - { from: critique_s, to: verify_s }
  - { from: critique_s, to: halt_s }
  - { from: verify_s, to: mutation_gate_s }
  - { from: verify_s, to: synthesize_s }
  - { from: verify_s, to: halt_s }
  - { from: mutation_gate_s, to: synthesize_s }
  - { from: mutation_gate_s, to: halt_s }
```

---

## 3. CLI, Battery & MCP Operations

```bash
# Inspect 247-skill connected mesh & validate all 32 workflows
python3 scripts/chain_skills.py mesh-check
python3 scripts/chain_skills.py workflows --validate

# Compile a public/human-facing chain (auto-places rostra-debate -> eloquence-* in tail)
tqr skill-chain run "Audit science study and write public brief for humans" --public

# Find multi-hop path between any two skills across domains
tqr skill-chain path rust-systems-craft eloquence-architect

# Battery & MCP
tqr battery run skill-chaining --params '{"query": "Write public release notes", "human_facing": true}'
```

- **Reference Register (32 Workflows):** [`references/SKILL_WORKFLOWS_REGISTER.md`](./references/SKILL_WORKFLOWS_REGISTER.md)
- **247-Skill Mesh Taxonomy:** [`references/tqr_skill_mesh_taxonomy.md`](./references/tqr_skill_mesh_taxonomy.md)
