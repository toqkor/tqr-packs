---
type: Reference
title: "Visual Continuity Atlas: 10-Act Enigmatic Diptych System"
description: "Signature visual grammar, color system, zero-text law, and 67-piece visual progression map across 12 Acts for contributor (From Museum Glass to Living Instruments)."
tags: [eloquence, visual-system, diptych, storytelling, linkedin, medium, continuity]
status: stable
generated: { by: "agent:antigravity", at: "2026-12-21T15:13:00Z" }
verified: []
stale_after: "2027-06-21"
ccm_layer: eloquence
tqr_version: "2026.12.21"
---

# Visual Continuity Atlas: 12-Act Enigmatic Diptych System

**Meta-Narrative Spine:** *From Museum Glass to Living Instruments* — a 12-Act, 67-piece visual arc (`medium-01..37` + `medium-02b` + `post-01..29`) unified by one unmistakable editorial signature, including 18 non-brass daylight cover upgrades across the series to keep long feeds visually fresh.

---

## 1. Signature Palette

Every illustration across all 10 Acts uses this exact five-tone palette:

| Token | Hex | Role | Usage Ratio |
| :--- | :--- | :--- | :--- |
| **Obsidian Canvas** | `#131519` | Primary void and negative space | ~65% of frame |
| **Luminous Amber** | `#F5B041` | Invariant bars, signal paths, preserved anchors, warm focal glow | ~12–18% |
| **Architectural Frame** | `#EAECEF` | Thin hairline containment, geometric ticks, structural wireframes | ~5–8% |
| **Faded Slate Noise** | `#5D6675` | Dissolving middle chatter, pruned state, stippled background dust | ~10–15% |
| **Coral Fault Accent** | `#E05A47` | Single circuit-breaker, hazard threshold, or fault-trip accent | <= 3% (only when fault/breaker appears) |

### Act II (`medium-02b`, `post-05`) Palette Override: Andean Natural-Dye Vellum

For `medium-02b` (Seq 7) and `post-05` (Seq 8), the diptych preserves the flat architectural vellum grammar of `post-04` shifted into an Andean natural-dye palette:

| Token | Hex | Role | Usage Ratio |
| :--- | :--- | :--- | :--- |
| **Andean Highland Cotton / Camelid Parchment** | `#F2E8D5` | Primary warm matte ground and negative space | ~65% of frame |
| **Andean Añil Indigo** | `#1D2D44` | Primary architectural linework, double-lined frame, knot outlines | ~10–15% |
| **Andean Turquoise** | `#2B7A78` | Center transduction pulse bridge, positional `@table` cells, balance bars | ~10–14% |
| **Inca Ochre** | `#C88A2B` | Top schema header blocks, Merkle internal nodes, pendant/yupana accents | ~6–10% |
| **Raw Vicuña Umber** | `#8C735B` | Alternate positional `@table` cells, fine decimal tier guides | ~5–8% |
| **Cochineal Carmine** | `#A63429` | Geometric knot-seal / Merkle-root emblem and primary pendant accents | <= 4% |

### Act III `medium-03` Distinct Palette Override: Mineral Drafting Vellum & Prussian-Verdigris Metrology

For `medium-03` (Seq 10), the cover shifts to a light architectural drafting-vellum register to distinguish determinism metrology from the dark obsidian sequence:

| Token | Hex | Role | Usage Ratio |
| :--- | :--- | :--- | :--- |
| **Mineral Drafting Vellum** | `#EFECE6` | Primary light drafting canvas and negative space | ~65% of frame |
| **Prussian Indigo** | `#16324F` | Precision ink, hairline containment, and structural frame | ~10–15% |
| **Verdigris Teal** | `#2A9D8F` | Invariant signal, bounded header-first frame, deterministic path | ~12–18% |
| **Pewter Mist** | `#9AA8B6` | Pruned chatter, dissolved middle noise, stippled residue | ~8–12% |
| **Signal Vermilion** | `#D1495B` | Shear cut, severed tail-cut line, and fault boundary | <= 3% |

---

## 2. Non-Negotiable Visual Laws

1. **Strict Zero-Text / Zero-Gibberish Law:** Zero letters, zero numbers, zero pseudo-glyphs, zero watermarks, and zero UI chrome. Meaning is carried solely by physical objects and geometric invariants.
2. **Negative Space Law:** Preserve ~65% `#131519` obsidian negative space so the diptych reads calmly in dense social feeds.
3. **Diptych Grammar (`Left Physical Metaphor -> Right Geometric Invariant`):**
   - **Left Half (Physical Metaphor):** A single tactile physical scene (wood, glass, brass, string, stone, or instrument) rendered in clean editorial linework with warm `#F5B041` focal light.
   - **Center Bridge:** A subtle luminous `#F5B041` arc, ripple, or vector line transferring energy from left to right.
   - **Right Half (Engineering Invariant):** A thin `#EAECEF` architectural frame containing the geometric invariant (`#F5B041` preserved bars/nodes, `#5D6675` dissolved noise, optional `#E05A47` fault/breaker accent).
4. **Asset Format & Wiring:**
   - **LinkedIn:** Static `4:3` (`1200x900` RGB JPEG, `quality=94`), saved in `.ai/domains/eloquence/targets/social_media/assets/` and declared in frontmatter via `image: ./assets/<filename>.jpg`.
   - **Medium:** Static `16:9` (`1600x900` RGB JPEG, `quality=94`), saved in `.ai/domains/eloquence/targets/social_media/assets/` and declared in frontmatter via `image: ../social_media/assets/<filename>.jpg` (top 5 YAML lines) + `additional_images:` listing every inline figure.

### 2.5 Multi-Genre Inline Figures & PyMuPDF Rendering Contract (Ratified 2026-12-21)

- **Image Floors:** Every standard Medium essay ships **`>= 3` distinct images** (`1` zero-text cover + `>= 2` inline figures). Every single-topic flagship monograph (`19` total) ships **`4–5` diverse images** spanning **Type A** (zero-text cover), **Type B** (architecture / FSM / DAG), **Type C** (repo-verified quantitative chart), **Type D** (before/after payload or failure card), and **Type E** (protocol wireframe / matrix / chromosome / 6-plane schema).
- **Rasterizer Law:** Render SVGs **exclusively via `PyMuPDF` (`fitz`) + `Pillow`** (`RGB`, `quality=94`). **Never** invoke ImageMagick `/usr/bin/convert` (MSVG drops `fill="none"` strokes into black boxes) and **never** emit SVG `<linearGradient>`/`<radialGradient>` (`url(#...)` renders black in MuPDF; use layered solid hex fills and concentric opacity halos).
- **Daylight Anti-Monotony Balance:** Following the 3–0 ratified Westminster Parliamentary Act (`parliament_medium_35_crucible/`), **18 Medium covers** (`13, 14, 18..22, 25..33, 36, 37`) use distinct sunlit non-brass daylight craft metaphors to break dark-workshop fatigue in social and profile grids.

---

## 3. Complete 12-Act Visual Progression Map (67 Pieces)

### Act I — Opening the Museum (`2026-12-01` to `2026-12-08`)
*Theme: Why static READMEs fail, why memory lives in the pauses, and the 40M-token retry loop.*

| Seq | ID | Left Physical Metaphor | Right Geometric Engineering Invariant |
| :---: | :--- | :--- | :--- |
| 1 | `medium-01` | Shattered museum vitrine around a brass tuning fork | Open `#EAECEF` frame with 19 `#F5B041` live harmonic nodes |
| 2 | `post-01` | Open grand piano keys lit by warm amber lamp | Interactive wave-pulse grid replacing a static `#5D6675` plaque |
| 3 | `post-02` | Wooden dinner table, two glasses, candle, pause ripples | Bracketed `#F5B041` opening/closing bars; `#5D6675` stippled middle |
| 4 | `post-03` | Violin bow vibrating beside a ringing `#E05A47` alarm bell in a loop | 3-notch `#E05A47` breaker gate deflecting `#5D6675` noise down, passing `#F5B041` bars |

### Act II — Ancient Wisdom & 1966 Theorems (`2026-12-10` to `2026-12-15`)
*Theme: Multi-agent collisions, Bernstein's 1966 compiler paper, bounded retrieval, and Andean knotted cords.*

| Seq | ID | Left Physical Metaphor | Right Geometric Engineering Invariant |
| :---: | :--- | :--- | :--- |
| 5 | `medium-02` | Five chef knives converging on one scarred wooden board | Parallel `#F5B041` read lanes + serialized `#E05A47` write-lock queue |
| 6 | `post-04` | Five cutting boards & prep knives (`#EFECE6` vellum, `#16324F` ink) with two blades colliding at a `#D1495B` shear mark on one shared board | `#16324F` DAG frame (`#9AA8B6` guides): Wave 1 parallel `#2A9D8F` readers + Wave 2 sequential writers (palette parity with `medium-03`) |
| 7 | `medium-02b` | Full Chupachu/Calancha *khipu* (9 chromatic pendant cords, diagonal *cuerdas subsidiarias*, decimal knot tiers) + stepped *yupana* counting geometry (`#F2E8D5` vellum, `#1D2D44` indigo) | `#1D2D44` double-lined frame (`16:9`): 4 `#C88A2B` schema headers, `#2B7A78`/`#8C735B` positional `@table` matrix, and Merkle-tree lattice sealed by `#A63429` geometric knot-seal. Inline figures (`1600x900`): `fig1` (`medium_02b_fig1_chupachu_tactile_khipu.jpg`, sleek modern gallery architectural-tactile *khipu* on warm limestone/alabaster `#F4F1EA` with ultra-fine architectural hairlines and natural-dye cords) & `fig2` (`medium_02b_fig2_merkle_ashlar_seal.jpg`, `#0D131A` dark-mode 3D isometric Inca *ashlar* stone Merkle tree with glowing fiber-optic threads and crimson knot prism) |
| 8 | `post-05` | Calancha/Radicati/Skromnitsky Inca *quipu* (looped primary cord, 6 chromatic pendant cords, diagonal subsidiary cords, decimal knot tiers) | `#1D2D44` double-lined frame (`4:3`) with 3 `#C88A2B` schema headers, `#2B7A78`/`#8C735B` positional `@table` rows, and balance bar sealed by `#A63429` knot-seal |
| 9 | `post-06` | Archivist desk with one illuminated parchment page, dark stacks behind | 4-stage narrowing funnel (`#5D6675` wide top -> single `#F5B041` 100-line slice) |

### Act III — The Invisible Craft of Determinism (`2026-12-17` to `2026-12-22`)
*Theme: 1M+/mo packaging, ABI boundaries, clipped CLI hooks, and AST blast-radius mapping.*

| Seq | ID | Left Physical Metaphor | Right Geometric Engineering Invariant |
| :---: | :--- | :--- | :--- |
| 10 | `medium-03` | Precision mechanical watch escapement next to a severed telegraph tape (`#EFECE6` vellum, `#16324F` ink) | Clipped `#D1495B` shear-cut line vs. bounded `#2A9D8F` invariant frame (`#9AA8B6` pruned chatter) |
| 11 | `post-07` | Silent brass pendulum swinging inside a glass bell jar | Flat `#F5B041` baseline with zero `#E05A47` spikes (quiet-on-clean) |
| 12 | `post-08` | Paper telegram snipped by brass shears right before the final fold | Truncated `#5D6675` scroll vs. `#F5B041` constraint block pinned at top |
| 13 | `post-09` | Single loose amber thread pulled from a woven dark tapestry | Directed AST dependency fan showing 3 `#E05A47` downstream impact nodes |

### Act IV — Language, Precision & The Sharp Pocketknife (`2026-12-24` to `2026-12-29`)
*Theme: Aviation English (ASD-STE100), tool chaining, and Ukrainian NLP craftsmanship.*

| Seq | ID | Left Physical Metaphor | Right Geometric Engineering Invariant |
| :---: | :--- | :--- | :--- |
| 14 | `medium-04` | Cockpit altimeter dial beside a leather-bound pocket notebook | Crisp `#F5B041` one-meaning-per-bar lattice; `#5D6675` synonym clouds pruned |
| 15 | `post-10` | Worn leather field notebook with a brass fountain pen | Three linked `#F5B041` relay chevrons passing state without bloat |
| 16 | `post-11` | Twin aircraft runway beacons cutting through obsidian fog | Binary `#F5B041` / `#5D6675` pass-fail gate bars (`<= 20` unit spans) |
| 17 | `post-12` | Single folded carbon-steel pocketknife beside a heavy sledgehammer | Compact 3-blade `#F5B041` prism filtering `#5D6675` stopword dust |

### Act V — Why Before How: First-Principles Decisions & Living Prose (`2026-12-31` to `2027-01-02`)
*Theme: Why changelogs rot organizational memory, 5-layer rationales, and compiling Ukraine's 2026 Orthography Standard.*

| Seq | ID | Left Physical Metaphor | Right Geometric Engineering Invariant |
| :---: | :--- | :--- | :--- |
| 18 | `medium-05` | Mirror reflecting a brass compass back onto its own needle | 5-tier `#F5B041` rationale pyramid rejecting an unanchored `#E05A47` block |
| 19 | `post-13` | Dusty stone archway with a missing keystone | Hollow `#E05A47` void at base of an otherwise intact `#EAECEF` stack |
| 20 | `medium-06` | Thick leather-bound codex pressed into a slim brass die | 168-notch `#F5B041` rule comb aligning `#5D6675` raw prose strokes |
| 21 | `post-14` | Heavy brass printing press plate casting clean amber impressions | Fast `#F5B041` scanner beam passing over `#EAECEF` rule teeth |

### Act VI — The Parliament of Agents & Clean Handoffs (`2027-01-04` to `2027-01-09`)
*Theme: Adversarial multi-agent review, Dung's 1995 argumentation, cloned reviewers, and relay baton protocols.*

| Seq | ID | Left Physical Metaphor | Right Geometric Engineering Invariant |
| :---: | :--- | :--- | :--- |
| 22 | `medium-07` | Semicircular wooden amphitheater with opposing lanterns | Dung attack-graph: `#E05A47` counter-arcs pruning weak `#5D6675` nodes, leaving `#F5B041` grounded core |
| 23 | `post-15` | Nine identical porcelain masks facing one mirror | Single `#5D6675` echoed ring vs. 3 orthogonal `#F5B041` vector axes |
| 24 | `post-16` | Ten metronomes ticking in lockstep toward a cliff edge | `#E05A47` fault line breaking a uniform `#5D6675` chorus via one `#F5B041` dissent arc |
| 25 | `post-17` | Relay runner's hand passing a glowing brass baton in darkness | Sealed `#F5B041` capsule docking cleanly between two `#EAECEF` state sockets |

### Act VII — Sedimentary Git, Flight Recorders & Safe Rust Seams (`2027-01-11` to `2027-01-16`)
*Theme: Semver gates, polyglot lockfiles, sedimentary git analysis, flaky test isolation, and safe Rust seams.*

| Seq | ID | Left Physical Metaphor | Right Geometric Engineering Invariant |
| :---: | :--- | :--- | :--- |
| 26 | `medium-08` | Stratified cliff face beside an amber-lit flight-recorder sphere | Layered `#5D6675` / `#F5B041` geological strata with `#E05A47` fault-seam marker |
| 27 | `post-18` | Cold-glass oil lamp held up at 2 AM over a proof sheet | Fresh `#F5B041` second-pair-of-eyes lens catching a hidden `#E05A47` hairline crack |
| 28 | `post-19` | Riveted steel bridge truss showing micro-stress at one joint | Golden `#F5B041` kintsugi seam reinforcing a `#5D6675` legacy lattice |
| 29 | `post-20` | Shy firefly vanishing whenever a lantern approaches | Isolated `#E05A47` quarantine box trapping intermittent `#5D6675` pulses |

### Act VIII — Borrow Checkers for Decisions & Vault GC (`2027-01-18` to `2027-01-23`)
*Theme: Ownership lifecycles for RFCs, mark-and-sweep for second brains, and immune-system WAFs.*

| Seq | ID | Left Physical Metaphor | Right Geometric Engineering Invariant |
| :---: | :--- | :--- | :--- |
| 30 | `medium-09` | Brass key passing hand-to-hand with a fading chalk tally | Single-owner `#F5B041` lifetime arc; expired `#5D6675` pointers swept clean |
| 31 | `post-21` | Loose anchor chain dangling over an empty dock | Unbound `#E05A47` vector arrow severed from its `#EAECEF` decision block |
| 32 | `post-22` | Glass terrarium pruned with brass shears, dead leaves composted | Mark-and-sweep graph: `#F5B041` reachable roots vs. `#5D6675` swept orphan nodes |
| 33 | `post-23` | Bioluminescent cell membrane recognizing a foreign spore | Self/non-self boundary ring deflecting `#E05A47` anomaly spike without `#5D6675` blacklist |

### Act IX — Cognitive Ergonomics, Trade-Off Synthesis & Fat-Tail Calendars (`2027-01-25` to `2027-01-30`)
*Theme: Human attention htop, habits as Terraform drift, 1946 patent matrices, and fat-tail scheduling.*

| Seq | ID | Left Physical Metaphor | Right Geometric Engineering Invariant |
| :---: | :--- | :--- | :--- |
| 34 | `medium-10` | Mechanical pressure gauge hitting redline above a calm hourglass | `#F5B041` ultradian sine wave vs. `#E05A47` 98% thrashing ceiling |
| 35 | `post-24` | Nine overlapping hourglasses choking a single narrow funnel | Saturated `#E05A47` bar at 98% vs. `#F5B041` spaced 90-minute focus blocks |
| 36 | `post-25` | Compass needle drifting from true north on a wooden desk | `#EAECEF` desired-state line vs. `#E05A47` drift delta snapped back to `#F5B041` |
| 37 | `post-26` | 40-cell brass apothecary drawer solving a knot without cutting | `#F5B041` barbell distribution (two high-upside peaks, `#5D6675` flat middle) |

### Act X — Regulated Pre-Flight Gateways (`2027-02-01` to `2027-02-06`)
*Theme: Zero-dependency pre-flight gates for M&A spreadsheets, lithium cargo, XBRL filings, and cross-border rails.*

| Seq | ID | Left Physical Metaphor | Right Geometric Engineering Invariant |
| :---: | :--- | :--- | :--- |
| 38 | `medium-11` | Sealed brass airlock door before a luminous runway | Zero-dependency `#F5B041` pre-flight checklist gate blocking `#E05A47` payload leaks |
| 39 | `post-27` | Double-bottomed mahogany ledger drawer concealing a thin slip | Hidden `#E05A47` layer extracted and scrubbed from `#EAECEF` clean cube |
| 40 | `post-28` | Lithium cell resting on a precision balance scale beside a cargo bay | `#E05A47` 31% threshold line vs. `#F5B041` 30% safe-state-of-charge band |
| 41 | `post-29` | Brass railway switch locking 20 seconds before an express train | Single `#E05A47` misaligned checksum tooth corrected to `#F5B041` full-circle seal |

### Act XI — Open-Source Instruments Built After the Series Began (`2027-02-15` to `2027-04-26`)
*Theme: Agent-ready web, Git-native memory, context cascades, causal attribution, skill chaining, SPC quality, concept steering, operad capsules, WAL event spines, SMT CAD, and ZPD curricula.*

| Seq | ID | Left Physical Metaphor / Daylight Register | Right Geometric Engineering Invariant |
| :---: | :--- | :--- | :--- |
| 42 | `medium-12` | Mail room stamping empty parcels while a sealed door hides the ledger | `#F5B041` structured discovery beacon vs. `#5D6675` blank SPA shell returning `200` (`fig1..fig2`) |
| 43 | `medium-13` | **[Daylight]** Sunlit nautical chartroom map with 4 cork waypoints (`git-cortex` flagship, 5 imgs) | Four active bays & sealed hull logbooks (`fig1..fig4`: focus, worker shards, gate, recall) |
| 44 | `medium-14` | **[Daylight]** Terracotta kitchen counter with single recipe card beside closed cookbooks | L0–L4 5-layer cascade bars (`2k/3k/6k/4k/12k` tokens) + KV-cache compression (`fig1..fig2`) |
| 45 | `medium-15` | Control-room mirror splitting observed dials from a counterfactual lever | Directed causal DAG (`do(X)`) + Shapley attribution bars (`fig_surgery`, `fig2`) |
| 46 | `medium-16` | Two hundred interlocking brass keys threaded onto one guarded ring (`skill-chaining` flagship, 4 imgs) | Connected `251`-skill mesh, `SYNTHESIZE` 8-state FSM, `200/200` StateFuzz (`fig_pipeline`, `fig2..fig3`) |
| 47 | `medium-17` | Micrometer gauge centered inside green tolerances | Centered `n=4` sample (`mean=10.005`, `Cp=2.256`, `Cpk=2.1432`) + `%GRR`/Kingman curve (`fig_capability`, `fig2`) |
| 48 | `medium-18` | **[Daylight]** Slate & coral courtroom prisms splitting light to opposite walls | `Mono-Clamp` (`K=2, L2=1.000`), `ssi < 0.45` brake & Gram-Schmidt axes (`fig1..fig2`) |
| 49 | `medium-19` | **[Daylight]** Frosted white & seafoam pharmacy privacy screen with intact crimson wax seal | Intact Merkle root seal over a redacted leaf stub + colored-operad trust barrier (`fig1..fig2`) |
| 50 | `medium-20` | **[Daylight]** Birchwood & sky-blue parcel sorting rack with side shunt tray | Single append-only WAL rail, 3 fan-out lanes, DLQ hopper & W3C redaction (`fig1..fig2`) |
| 51 | `medium-21` | **[Daylight]** Pale mint drafting mat with white 3D-printed flexure hinge & graphite pencil | Rational polytope MUS conflict triangle + bounded G-code envelope cage (`fig1..fig2`) |
| 52 | `medium-22` | **[Daylight]** Sunlit conservatory bench with open sheet music & cobalt-circled measure | Shannon binary-entropy ZPD frontier + MAP-Elites mosaic + Gittins cutoff (`fig1..fig2`) |

### Act XII — The Flagship Monograph Series: Single-Purpose Open-Source Engines & Open Specifications (`2027-04-29` to `2027-06-17`)
*Theme: Single-purpose flagship engines and open specifications across prose, skill breeding, agent governance, contracts, provenance, chaining, memory, algebraic state, Ukrainian NLP, and drift auditing.*

| Seq | ID | Cover Metaphor / Register (Zero-Text) | Inline Figures & Core Invariant |
| :---: | :--- | :--- | :--- |
| 53 | `medium-23` | `[Obsidian]` `eloquence-engine` flagship diptych (5 imgs) | 7-axis control plane, `<90 µs` UTF-8 latency, `54->100` card, 7-law FSM |
| 54 | `medium-24` | `[Obsidian]` `skill-breed` flagship diptych (4 imgs) | 4-allele chromosome, meiotic crossover, heterosis gate `>= 1.15` |
| 55 | `medium-25` | **[Daylight]** Indigo & chalk stage-manager cue board (`28` strips / `6` cols) | 28-role atlas, Rezaei BWM weights, Bernstein wave DAG (`fig1..fig3`) |
| 56 | `medium-26` | **[Daylight]** Overhead emerald coastal harbor, 3 tugboats, non-crossing wakes | 10-echelon roster, Risk-Door arbiter card, SSIM visual diff (`fig1..fig3`) |
| 57 | `medium-27` | **[Daylight]** Matte crimson & steel bike repair stand with 6 aligned hex keys | 6 contract surfaces, minor-bump ABI diff card, wheel TDD witness (`fig1..fig3`) |
| 58 | `medium-28` | **[Daylight]** Gallery framed canvas with gloved hand placing dated provenance tag | Current-Only Trust Tiers (`I204`), `E301` escape guard, conflict lattice (`fig1..fig3`) |
| 59 | `medium-29` | **[Daylight]** Ceramic & sage kitchen pass counter with two plated dishes | 5-stage sandboxed sub-loop, tool-mesh edges, token savings (`fig1..fig3`) |
| 60 | `medium-30` | **[Daylight]** Sunlit maplewood loom with indigo & raw cotton warp threads | 10-artifact filament, iterative 3-color DFS, `>=1,500`-depth bench (`fig1..fig3`) |
| 61 | `medium-31` | **[Daylight]** Teal tabbed folder open on sunlit wood with clipped 3-line card | `EXP-*` trigger/anti-pattern/invariant card, WAL/FTS5 pipeline, decay curve (`fig1..fig3`) |
| 62 | `medium-32` | **[Daylight]** Top-down botanical hedge maze, gravel corridors, collision-free red exit trail | 7 FSM invariants, backward-BFS co-reachability, `SplitMix64` throughput (`fig1..fig3`) |
| 63 | `medium-33` | **[Daylight]** Sunlit lightbox with 6 translucent cyan/terracotta tracing sheets | 6 planes `@charter..@pulse`, `L4->L0` lineage, `@vault` taint card, 10 laws (`fig1..fig4`) |
| 64 | `medium-34` | `[Obsidian]` `quipu` `QUIPU/2.1` flagship diptych (5 imgs) | `1.0⊂2.0⊂2.1`, OpenAPI 3.1/JSON Schema bijection, `42–59%` table savings, cross-knot `$ref` |
| 65 | `medium-35` | `[Obsidian]` `ukrainian-stopwords` flagship diptych (4 imgs) | `1,428` core / `1,701` ext / `105` phrases, 3-apostrophe & negation card, build pipeline |
| 66 | `medium-36` | **[Daylight]** Kyiv cafe table, cobalt notebook, two espresso cups, sunlit leaf shadows | Phrase-first modifier pipeline, `ne pohanyy` flip card, `5,331`-word distribution (`fig1..fig3`) |
| 67 | `medium-37` | **[Daylight]** Open sky-blue travel suitcase, folded clothes, cloth measuring tape | Single-pass `skills/rules/hooks` audit, `20k/24KB/8k` drift gauge (`fig1..fig2`) |
