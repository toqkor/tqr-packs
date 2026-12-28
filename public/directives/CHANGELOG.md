# Changelog

All notable changes to `tqr-domain-directives` follow Keep a Changelog and Semantic Versioning.

## [2.5.0] - 2026-12-28

### Added

- Initial clean-room public `harness-pack/v1.1` release of `tqr-domain-directives`.
- `240`-entry typed single-word uppercase control directive lexicon (`DIRECTIVE_LEXICON`) across `12` categories and `11` strict scalar types (`90.8%` single-word tokens).
- Collision-proof `control-directives-v1` wire codec (`@@TOKEN key=val`) with in-band stream extraction, content-addressed `SPILL`/`SLICE` framing, Markov-idempotent normalization (`P(P(x)) == P(x)`), and FSM reply transition verification.
- `80`-entry bidirectional Agent-Script control phrasebook (`DIRECTIVE_PHRASEBOOK`) spanning `10` operational scenarios with deterministic BPE token savings calculation.
- Full `HarnessPackSpec` wiring: `tqr directives` CLI tree, `4` MCP tools (`directives_lookup`, `directives_transduce`, `directives_phrasebook`, `directives_verbwire`), `PackGateway` `control-directives-v1` codec, FastAPI router, Workbench tab `#view=pack-directives`, and `6` Knowledge Palace v2 tunnels.
- VerbWire typed `stdio` subprocess wrapper (`tqr_domain_directives.verbwire`) with fail-closed `argv` screening (`shell=False`), persistent SHA-256 CAS `SPILL`/`SLICE` store (`VerbWireCasStore`), CLI subcommands `verbwire-{run,spill,slice}`, FastAPI `/verbwire/{spill,slice}`, and host skill `skills/verbwire-stdio/SKILL.md`.
