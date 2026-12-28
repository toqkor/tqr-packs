"""Pure-stdlib quantitative models for evolutionary genetics, ethology, and cybernetics.

Implements deterministic mathematical models grounded in:
- R. A. Fisher (1930): Geometric model of adaptation under pleiotropy
- S. Wright (1932) & P. C. Phillips (2008): Epistatic fitness landscapes & synthetic lethality
- J. Maynard Smith & G. R. Price (1973): Hawk-Dove & Bourgeois ESS ritualized signaling
- R. M. May (1972): Random-matrix Jacobian ecosystem complexity-stability criterion
- W. R. Ashby (1956): Law of Requisite Variety cybernetic regulation balance
- Read-only FTS5 corpus lookup (science_library_fts.db, quality_library_fts.db)
  with deterministic curated ASCII scientific axioms fallback.
"""

from __future__ import annotations

import contextlib
import math
import os
import re
import sqlite3
from collections.abc import Mapping
from pathlib import Path
from typing import Any
from urllib.parse import quote

_WORD_RE = re.compile(r"[a-z0-9]+")
_TABLE_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_PUBLIC_FTS_DATABASES: tuple[str, ...] = (
    "science_library_fts.db",
    "quality_library_fts.db",
)

EVOLUTION_MODELS_CATALOG: tuple[dict[str, str], ...] = (
    {
        "model": "fisher",
        "function": "compute_fisher_geometric_model",
        "discipline": "evolutionary_genetics",
        "citation": "Fisher (1930) Geometric Model of Adaptation",
    },
    {
        "model": "epistasis",
        "function": "compute_epistasis_landscape",
        "discipline": "evolutionary_genetics",
        "citation": "Wright (1932) Fitness Landscape Epistasis",
    },
    {
        "model": "ess",
        "function": "compute_ess_signaling_game",
        "discipline": "ethology_game_theory",
        "citation": "Maynard Smith & Price (1973) Hawk-Dove / Bourgeois ESS",
    },
    {
        "model": "may",
        "function": "compute_may_ecosystem_stability",
        "discipline": "theoretical_ecology",
        "citation": "May (1972) Complexity-Stability Criterion",
    },
    {
        "model": "ashby",
        "function": "compute_ashby_variety_balance",
        "discipline": "systems_cybernetics",
        "citation": "Ashby (1956) Law of Requisite Variety",
    },
    {
        "model": "corpus",
        "function": "query_evolutionary_corpus",
        "discipline": "scientific_provenance",
        "citation": "Curated Evolutionary Biology, Ethology, Quality & Cybernetics Axioms",
    },
)

CURATED_EVOLUTION_AXIOMS: tuple[dict[str, Any], ...] = (
    {
        "axiom_id": "EVO-AX-01",
        "author": "Charles Darwin",
        "year": 1859,
        "discipline": "evolutionary_biology",
        "title": "Gradual Descent with Modification",
        "summary": (
            "Complex adaptive architectures evolve via small cumulative variations screened "
            "by selection rather than abrupt unbuffered saltations."
        ),
        "keywords": ("darwin", "selection", "gradual", "gradualism", "adaptation", "evolution", "biology"),
    },
    {
        "axiom_id": "EVO-AX-02",
        "author": "Ronald A. Fisher",
        "year": 1930,
        "discipline": "evolutionary_genetics",
        "title": "Fisher Geometric Model of Adaptation",
        "summary": (
            "In an n-dimensional pleiotropic trait space, the probability that a random "
            "mutation of radius r improves fitness decays as 0.5 * erfc(r * sqrt(n) / (2 * d)), "
            "making large abrupt leaps overwhelmingly deleterious."
        ),
        "keywords": ("fisher", "geometric", "pleiotropy", "mutation", "radius", "saltation", "genetics"),
    },
    {
        "axiom_id": "EVO-AX-03",
        "author": "Motoo Kimura",
        "year": 1968,
        "discipline": "population_genetics",
        "title": "Neutral Theory of Molecular Evolution",
        "summary": (
            "Most tolerated molecular substitutions are selectively neutral or nearly neutral; "
            "additive backward-compatible changes allow safe exploration without breaking viability."
        ),
        "keywords": ("kimura", "neutral", "drift", "synonymous", "additive", "genetics", "mutation"),
    },
    {
        "axiom_id": "EVO-AX-04",
        "author": "Sewall Wright",
        "year": 1932,
        "discipline": "evolutionary_genetics",
        "title": "Adaptive Fitness Landscapes and Epistasis",
        "summary": (
            "Gene interactions create rugged fitness landscapes with non-additive epistasis, "
            "sign reversals, and synthetic lethal valleys when incompatible alleles co-occur."
        ),
        "keywords": ("wright", "epistasis", "landscape", "fitness", "synthetic", "lethality", "genetics"),
    },
    {
        "axiom_id": "EVO-AX-05",
        "author": "Conrad H. Waddington",
        "year": 1942,
        "discipline": "developmental_biology",
        "title": "Developmental Canalization and Shock Buffering",
        "summary": (
            "Canalized pathways buffer phenotype stability against genetic and environmental "
            "perturbations through default parameters, fallbacks, and staged expand-contract transitions."
        ),
        "keywords": ("waddington", "canalization", "buffering", "phenotype", "shock", "stability", "biology"),
    },
    {
        "axiom_id": "EVO-AX-06",
        "author": "Nikolaas Tinbergen",
        "year": 1963,
        "discipline": "ethology",
        "title": "Four Questions of Ethological Analysis",
        "summary": (
            "Complete explanation of any living or cybernetic trait requires four orthogonal "
            "dimensions: mechanism (causation), ontogeny (development), adaptive value (function), "
            "and phylogeny (evolutionary lineage)."
        ),
        "keywords": ("tinbergen", "ethology", "mechanism", "ontogeny", "adaptive", "phylogeny", "lineage"),
    },
    {
        "axiom_id": "EVO-AX-07",
        "author": "Konrad Lorenz",
        "year": 1963,
        "discipline": "ethology",
        "title": "Ritualized Conflict Inhibition and Fixed Action Patterns",
        "summary": (
            "Ritualized signaling and strict boundary triggers prevent destructive intra-group "
            "collision by substituting deterministic conventions for escalated competition."
        ),
        "keywords": ("lorenz", "ethology", "ritualized", "aggression", "signaling", "inhibition", "conflict"),
    },
    {
        "axiom_id": "EVO-AX-08",
        "author": "Christopher J. Barnard",
        "year": 2004,
        "discipline": "behavioral_ecology",
        "title": "Cost-Benefit Signaling and Resource Holding Potential",
        "summary": (
            "Honest low-cost status signals and clear niche partitioning minimize wasted "
            "metabolic overhead across interacting specialists sharing an environment."
        ),
        "keywords": ("barnard", "ethology", "behavior", "ecology", "signaling", "niche", "symbiont"),
    },
    {
        "axiom_id": "EVO-AX-09",
        "author": "Robert A. Hinde",
        "year": 1970,
        "discipline": "comparative_ethology",
        "title": "Hierarchical Feedback Control of Behavior",
        "summary": (
            "Organismal coherence emerges from layered negative-feedback loops connecting "
            "local sensory probes to higher-level homeostatic control policies."
        ),
        "keywords": ("hinde", "ethology", "feedback", "hierarchy", "control", "behavior", "homeostasis"),
    },
    {
        "axiom_id": "EVO-AX-10",
        "author": "W. Ross Ashby",
        "year": 1956,
        "discipline": "systems_cybernetics",
        "title": "Law of Requisite Variety",
        "summary": (
            "Only variety can absorb variety: a regulator must maintain at least as many "
            "distinguishable control states as the disturbance states it must damp."
        ),
        "keywords": ("ashby", "variety", "requisite", "cybernetics", "regulator", "disturbance", "homeostasis"),
    },
    {
        "axiom_id": "EVO-AX-11",
        "author": "W. Edwards Deming",
        "year": 1986,
        "discipline": "quality_systems",
        "title": "Common-Cause vs Special-Cause System Variation",
        "summary": (
            "Tampering with common-cause noise amplifies variance; durable stability requires "
            "distinguishing systemic baseline drift from special-cause shocks via statistical control."
        ),
        "keywords": ("deming", "variation", "quality", "spc", "tampering", "stability", "control"),
    },
    {
        "axiom_id": "EVO-AX-12",
        "author": "Genichi Taguchi",
        "year": 1986,
        "discipline": "quality_engineering",
        "title": "Quadratic Quality Loss and Robust Tolerance Design",
        "summary": (
            "Deviation from a physiological or engineering setpoint incurs quadratic loss "
            "L(y) = k * (y - m)^2 even inside nominal pass-fail boundaries."
        ),
        "keywords": ("taguchi", "loss", "quadratic", "tolerance", "setpoint", "robustness", "quality"),
    },
    {
        "axiom_id": "EVO-AX-13",
        "author": "Robert M. May",
        "year": 1972,
        "discipline": "theoretical_ecology",
        "title": "Complexity-Stability Criterion for Large Ecosystems",
        "summary": (
            "A densely coupled random ecosystem destabilizes unless s * sqrt(N * C) < d; "
            "modular namespace isolation keeps connectance C low as species count N grows."
        ),
        "keywords": ("may", "stability", "connectance", "jacobian", "complexity", "ecology", "modular"),
    },
    {
        "axiom_id": "EVO-AX-14",
        "author": "John Maynard Smith",
        "year": 1973,
        "discipline": "evolutionary_game_theory",
        "title": "Evolutionarily Stable Strategy and Bourgeois Priority",
        "summary": (
            "In Hawk-Dove contests with conflict cost C > benefit V, the mixed Hawk equilibrium "
            "is V/C, while the asymmetric Bourgeois priority convention is a conflict-free pure ESS."
        ),
        "keywords": ("maynard", "smith", "ess", "hawk", "dove", "bourgeois", "priority", "signaling", "game"),
    },
)


def _require_finite(name: str, value: float) -> float:
    num = float(value)
    if not math.isfinite(num):
        raise ValueError(f"{name} must be a finite number, got {value!r}.")
    return num


def compute_fisher_geometric_model(
    mutation_radius: float,
    pleiotropy_dims: int,
    distance_to_optimum: float = 1.0,
) -> dict[str, Any]:
    """Compute Fisher (1930) geometric model adaptation probability and safe step radius.

    Uses x = (r * sqrt(n)) / (2 * d), P_beneficial = 0.5 * erfc(x),
    P_deleterious = 1.0 - P_beneficial, and recommended safe step radius d / sqrt(n).
    """
    r = _require_finite("mutation_radius", mutation_radius)
    d = _require_finite("distance_to_optimum", distance_to_optimum)
    if r < 0.0:
        raise ValueError(f"mutation_radius must be non-negative, got {mutation_radius}.")
    if isinstance(pleiotropy_dims, bool) or int(pleiotropy_dims) < 1:
        raise ValueError(f"pleiotropy_dims must be an integer >= 1, got {pleiotropy_dims!r}.")
    if d <= 0.0:
        raise ValueError(f"distance_to_optimum must be strictly positive, got {distance_to_optimum}.")

    n = int(pleiotropy_dims)
    scaled_x = (r * math.sqrt(n)) / (2.0 * d)
    p_beneficial = 0.5 * math.erfc(scaled_x)
    p_deleterious = 1.0 - p_beneficial
    recommended_safe_step_radius = d / math.sqrt(n)

    if p_beneficial >= 0.30:
        risk_tier = "LOW_MICROMUTATION_RISK"
    elif p_beneficial >= 0.15:
        risk_tier = "MODERATE_ADAPTIVE_STEP"
    else:
        risk_tier = "HIGH_SALTATION_RISK"

    return {
        "model": "fisher_geometric_model",
        "citation": "Fisher (1930) The Genetical Theory of Natural Selection",
        "mutation_radius": round(r, 6),
        "pleiotropy_dims": n,
        "distance_to_optimum": round(d, 6),
        "scaled_step_x": round(scaled_x, 6),
        "p_beneficial": round(p_beneficial, 6),
        "p_deleterious": round(p_deleterious, 6),
        "recommended_safe_step_radius": round(recommended_safe_step_radius, 6),
        "within_safe_radius": bool(r <= recommended_safe_step_radius),
        "risk_tier": risk_tier,
    }


def compute_epistasis_landscape(
    w_00: float,
    w_10: float,
    w_01: float,
    w_11: float,
) -> dict[str, Any]:
    """Compute additive, multiplicative, sign, reciprocal sign epistasis, and synthetic lethality."""
    f00 = _require_finite("w_00", w_00)
    f10 = _require_finite("w_10", w_10)
    f01 = _require_finite("w_01", w_01)
    f11 = _require_finite("w_11", w_11)
    if f00 <= 0.0:
        raise ValueError(f"Ancestral fitness w_00 must be strictly positive, got {w_00}.")

    expected_additive = f10 + f01 - f00
    additive_epistasis = f11 - f10 - f01 + f00

    expected_multiplicative = (f10 * f01) / f00
    multiplicative_epistasis = f11 - expected_multiplicative

    delta_a_bg0 = f10 - f00
    delta_a_bg1 = f11 - f01
    delta_b_bg0 = f01 - f00
    delta_b_bg1 = f11 - f10

    sign_reversal_a = (delta_a_bg0 * delta_a_bg1) < 0.0
    sign_reversal_b = (delta_b_bg0 * delta_b_bg1) < 0.0
    sign_epistasis = bool(sign_reversal_a or sign_reversal_b)
    reciprocal_sign_epistasis = bool(sign_reversal_a and sign_reversal_b)
    synthetic_lethality = bool(f11 <= 0.0 and f10 > 0.0 and f01 > 0.0)

    if synthetic_lethality:
        epistasis_type = "SYNTHETIC_LETHALITY"
    elif reciprocal_sign_epistasis:
        epistasis_type = "RECIPROCAL_SIGN"
    elif sign_epistasis:
        epistasis_type = "SIGN"
    elif additive_epistasis > 1e-9:
        epistasis_type = "POSITIVE_SYNERGISTIC"
    elif additive_epistasis < -1e-9:
        epistasis_type = "NEGATIVE_ANTAGONISTIC"
    else:
        epistasis_type = "NONE_ADDITIVE"

    return {
        "model": "epistasis_landscape",
        "citation": "Wright (1932) & Phillips (2008) Epistatic Fitness Landscapes",
        "fitness": {
            "w_00": round(f00, 6),
            "w_10": round(f10, 6),
            "w_01": round(f01, 6),
            "w_11": round(f11, 6),
        },
        "expected_additive": round(expected_additive, 6),
        "additive_epistasis": round(additive_epistasis, 6),
        "expected_multiplicative": round(expected_multiplicative, 6),
        "multiplicative_epistasis": round(multiplicative_epistasis, 6),
        "sign_epistasis": sign_epistasis,
        "reciprocal_sign_epistasis": reciprocal_sign_epistasis,
        "synthetic_lethality": synthetic_lethality,
        "epistasis_type": epistasis_type,
    }


def compute_ess_signaling_game(
    benefit_v: float,
    conflict_cost_c: float,
) -> dict[str, Any]:
    """Compute Maynard Smith & Price (1973) Hawk-Dove and Bourgeois ritualized signaling ESS."""
    v = _require_finite("benefit_v", benefit_v)
    c = _require_finite("conflict_cost_c", conflict_cost_c)
    if v <= 0.0:
        raise ValueError(f"benefit_v must be strictly positive, got {benefit_v}.")
    if c <= 0.0:
        raise ValueError(f"conflict_cost_c must be strictly positive, got {conflict_cost_c}.")

    hawk_eq_freq = min(1.0, v / c)
    dove_eq_freq = 1.0 - hawk_eq_freq
    bourgeois_ess = bool(c > v)

    if bourgeois_ess:
        mixed_payoff = 0.5 * v * (1.0 - (v / c))
        dominant_ess = "BOURGEOIS_RITUALIZED_PRIORITY"
        guidance = (
            "Conflict cost exceeds resource benefit (C > V): enforce deterministic priority "
            "ownership and isolated namespaces so collisions resolve without escalated fights."
        )
    else:
        mixed_payoff = 0.5 * (v - c)
        dominant_ess = "PURE_HAWK_ESCALATION"
        guidance = (
            "Resource benefit meets or exceeds conflict cost (V >= C): raise conflict deterrence "
            "or enforce hard policing gates to prevent aggressive namespace takeover."
        )

    return {
        "model": "ess_signaling_game",
        "citation": "Maynard Smith & Price (1973) The Logic of Animal Conflict",
        "benefit_v": round(v, 6),
        "conflict_cost_c": round(c, 6),
        "hawk_eq_freq": round(hawk_eq_freq, 6),
        "dove_eq_freq": round(dove_eq_freq, 6),
        "bourgeois_ess": bourgeois_ess,
        "dominant_ess": dominant_ess,
        "mixed_payoff": round(mixed_payoff, 6),
        "bourgeois_payoff": round(0.5 * v, 6),
        "architecture_guidance": guidance,
    }


def compute_may_ecosystem_stability(
    num_species: int,
    connectance: float,
    interaction_sd: float,
    self_damping: float = 1.0,
) -> dict[str, Any]:
    """Compute Robert May (1972) Jacobian stability criterion s * sqrt(N * C) < d."""
    if isinstance(num_species, bool) or int(num_species) < 1:
        raise ValueError(f"num_species must be an integer >= 1, got {num_species!r}.")
    c = _require_finite("connectance", connectance)
    s = _require_finite("interaction_sd", interaction_sd)
    d = _require_finite("self_damping", self_damping)

    if not (0.0 <= c <= 1.0):
        raise ValueError(f"connectance must lie in [0.0, 1.0], got {connectance}.")
    if s < 0.0:
        raise ValueError(f"interaction_sd must be non-negative, got {interaction_sd}.")
    if d <= 0.0:
        raise ValueError(f"self_damping must be strictly positive, got {self_damping}.")

    n = int(num_species)
    complexity_term = s * math.sqrt(n * c)
    stability_margin = d - complexity_term
    stable = bool(complexity_term < d)
    max_safe_connectance = 1.0 if s == 0.0 else min(1.0, (d * d) / (n * s * s))

    return {
        "model": "may_ecosystem_stability",
        "citation": "May (1972) Will a Large Complex System be Stable?",
        "num_species": n,
        "connectance": round(c, 6),
        "interaction_sd": round(s, 6),
        "self_damping": round(d, 6),
        "complexity_term": round(complexity_term, 6),
        "stability_margin": round(stability_margin, 6),
        "stability_ratio": round(complexity_term / d, 6),
        "max_safe_connectance": round(max_safe_connectance, 6),
        "stable": stable,
    }


def compute_ashby_variety_balance(
    regulator_states: int,
    disturbance_states: int,
) -> dict[str, Any]:
    """Compute W. Ross Ashby (1956) Law of Requisite Variety balance in bits and ratio."""
    if isinstance(regulator_states, bool) or int(regulator_states) < 1:
        raise ValueError(f"regulator_states must be an integer >= 1, got {regulator_states!r}.")
    if isinstance(disturbance_states, bool) or int(disturbance_states) < 1:
        raise ValueError(f"disturbance_states must be an integer >= 1, got {disturbance_states!r}.")

    r_states = int(regulator_states)
    d_states = int(disturbance_states)
    regulator_bits = math.log2(r_states)
    disturbance_bits = math.log2(d_states)
    variety_ratio = r_states / d_states
    variety_deficit_bits = max(0.0, disturbance_bits - regulator_bits)
    variety_surplus_bits = max(0.0, regulator_bits - disturbance_bits)
    sufficient = bool(r_states >= d_states)

    return {
        "model": "ashby_variety_balance",
        "citation": "Ashby (1956) An Introduction to Cybernetics",
        "regulator_states": r_states,
        "disturbance_states": d_states,
        "regulator_bits": round(regulator_bits, 6),
        "disturbance_bits": round(disturbance_bits, 6),
        "variety_ratio": round(variety_ratio, 6),
        "variety_deficit_bits": round(variety_deficit_bits, 6),
        "variety_surplus_bits": round(variety_surplus_bits, 6),
        "sufficient": sufficient,
    }


def _default_indexes_dir() -> Path:
    raw = os.environ.get("XDG_DATA_HOME", "").strip()
    base = Path(raw) if raw else (Path.home() / ".local" / "share")
    return base / "tqr" / "indexes"


def _quote_ident(name: str) -> str:
    if not _TABLE_IDENT_RE.fullmatch(name):
        raise ValueError(f"Unsafe SQLite identifier: {name!r}")
    return '"' + name.replace('"', '""') + '"'


def _coerce_str_dict(value: object) -> dict[str, Any]:
    if isinstance(value, Mapping):
        return {str(k): v for k, v in value.items()}
    return {}


def _search_readonly_fts_db(
    db_path: Path,
    tokens: list[str],
    limit: int,
) -> list[dict[str, str]]:
    if not tokens or not db_path.is_file():
        return []
    fts_query = " OR ".join('"' + tok.replace('"', '""') + '"' for tok in tokens[:6])
    encoded_path = quote(str(db_path.resolve()), safe="/:")
    uri = f"file:{encoded_path}?mode=ro&immutable=1"
    hits: list[dict[str, str]] = []
    try:
        with (
            contextlib.closing(sqlite3.connect(uri, uri=True)) as conn,
            contextlib.closing(conn.cursor()) as cur,
        ):
            cur.execute("PRAGMA query_only=ON")
            tables = cur.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%fts%'"
            ).fetchall()
            if not tables:
                return []
            table = str(tables[0][0])
            if not _TABLE_IDENT_RE.fullmatch(table):
                return []
            qtable = _quote_ident(table)
            col_rows = cur.execute(f"PRAGMA table_info({qtable})").fetchall()
            cols = [str(c[1]) for c in col_rows if _TABLE_IDENT_RE.fullmatch(str(c[1]))]
            if not cols:
                return []
            sel = ", ".join(_quote_ident(col) for col in cols[:3])
            rows = cur.execute(
                f"SELECT {sel} FROM {qtable} WHERE {qtable} MATCH ? LIMIT ?",
                (fts_query, limit),
            ).fetchall()
            for row in rows:
                title = str(row[0] or "").strip()
                snippet = " ".join(str(x or "") for x in row[1:]).strip()
                if title and title.isascii() and snippet.isascii():
                    hits.append(
                        {
                            "source": db_path.name,
                            "author": "mounted_fts5",
                            "title": title[:160],
                            "snippet": snippet[:320],
                            "discipline": "mounted_corpus",
                        }
                    )
    except (sqlite3.Error, OSError, ValueError):
        return []
    return hits


def _search_builtin_axioms(tokens: list[str], limit: int) -> list[dict[str, str]]:
    scored: list[tuple[int, int, dict[str, Any]]] = []
    for idx, axiom in enumerate(CURATED_EVOLUTION_AXIOMS):
        if not tokens:
            score = 1
        else:
            haystack = " ".join(
                (
                    str(axiom["author"]),
                    str(axiom["discipline"]),
                    str(axiom["title"]),
                    str(axiom["summary"]),
                    " ".join(axiom["keywords"]),
                )
            ).lower()
            kw_set = set(axiom["keywords"])
            score = sum(3 if tok in kw_set else (1 if tok in haystack else 0) for tok in tokens)
        if score > 0:
            scored.append((score, -idx, axiom))

    scored.sort(key=lambda item: (item[0], item[1]), reverse=True)
    selected = [item[2] for item in scored[:limit]]
    if not selected:
        selected = list(CURATED_EVOLUTION_AXIOMS[:limit])

    return [
        {
            "source": "builtin_axioms",
            "axiom_id": str(ax["axiom_id"]),
            "author": f"{ax['author']} ({ax['year']})",
            "title": str(ax["title"]),
            "snippet": str(ax["summary"]),
            "discipline": str(ax["discipline"]),
        }
        for ax in selected
    ]


def query_evolutionary_corpus(
    topic: str,
    indexes_dir: Path | None = None,
    limit: int = 5,
) -> dict[str, Any]:
    """Query read-only public FTS5 libraries with clean fallback to curated scientific axioms."""
    cleaned_topic = str(topic or "").strip()
    bounded_limit = max(1, min(int(limit), 50))
    tokens = _WORD_RE.findall(cleaned_topic.lower())

    resolved_dir = Path(indexes_dir) if indexes_dir is not None else _default_indexes_dir()
    checked_dbs: list[str] = []
    mounted_dbs: list[str] = []
    fts_hits: list[dict[str, str]] = []

    for db_name in _PUBLIC_FTS_DATABASES:
        checked_dbs.append(db_name)
        db_path = resolved_dir / db_name
        try:
            exists = db_path.is_file()
        except OSError:
            exists = False
        if not exists:
            continue
        mounted_dbs.append(db_name)
        remaining = bounded_limit - len(fts_hits)
        if remaining > 0 and tokens:
            fts_hits.extend(_search_readonly_fts_db(db_path, tokens, remaining))

    if fts_hits:
        return {
            "model": "evolutionary_corpus",
            "topic": cleaned_topic,
            "source": "sqlite_fts5",
            "databases_checked": checked_dbs,
            "mounted_databases": mounted_dbs,
            "fallback_used": False,
            "count": len(fts_hits),
            "hits": fts_hits[:bounded_limit],
        }

    fallback_hits = _search_builtin_axioms(tokens, bounded_limit)
    return {
        "model": "evolutionary_corpus",
        "topic": cleaned_topic,
        "source": "builtin_axioms",
        "databases_checked": checked_dbs,
        "mounted_databases": mounted_dbs,
        "fallback_used": True,
        "count": len(fallback_hits),
        "hits": fallback_hits,
    }


def _extract_float(context: dict[str, Any], keys: tuple[str, ...], default: float) -> float:
    for key in keys:
        if key in context and context[key] is not None:
            try:
                val = float(context[key])
                if math.isfinite(val):
                    return val
            except (TypeError, ValueError):
                continue
    return default


def _extract_int(context: dict[str, Any], keys: tuple[str, ...], default: int) -> int:
    for key in keys:
        if key in context and context[key] is not None:
            try:
                val = int(context[key])
                if val >= 1:
                    return val
            except (TypeError, ValueError):
                continue
    return default


def evaluate_ecosystem_evolution_policy(context: dict[str, Any]) -> dict[str, Any]:
    """Evaluate Fisher survival, Robert May stability, and Ashby variety on ecosystem telemetry."""
    ctx = _coerce_str_dict(context)
    mut_sub = _coerce_str_dict(ctx.get("mutation"))
    may_sub = _coerce_str_dict(ctx.get("may"))
    ashby_sub = _coerce_str_dict(ctx.get("ashby"))

    merged_fisher: dict[str, Any] = {**mut_sub, **ctx}
    merged_may: dict[str, Any] = {**may_sub, **ctx}
    merged_ashby: dict[str, Any] = {**ashby_sub, **ctx}

    mutation_radius = max(
        0.0,
        _extract_float(merged_fisher, ("mutation_radius", "shock_radius", "shock_index"), 0.1),
    )
    pleiotropy_dims = _extract_int(
        merged_fisher,
        ("pleiotropy_dims", "pleiotropy_index", "pleiotropy"),
        4,
    )
    distance_to_optimum = max(
        1e-6,
        _extract_float(merged_fisher, ("distance_to_optimum",), 1.0),
    )
    min_fisher_prob = max(
        0.0,
        min(0.5, _extract_float(ctx, ("min_fisher_prob",), 0.15)),
    )

    symbionts_raw: object = ctx.get("symbionts")
    default_species = (
        len(symbionts_raw)
        if isinstance(symbionts_raw, (list, tuple)) and len(symbionts_raw) > 0
        else 1
    )
    num_species = _extract_int(
        merged_may,
        ("num_species", "symbiont_count", "packs_count"),
        default_species,
    )
    connectance = max(
        0.0,
        min(1.0, _extract_float(merged_may, ("connectance", "coupling_density"), 0.15)),
    )
    interaction_sd = max(
        0.0,
        _extract_float(merged_may, ("interaction_sd", "interaction_strength"), 0.2),
    )
    self_damping = max(
        1e-6,
        _extract_float(merged_may, ("self_damping",), 1.0),
    )

    regulator_states = _extract_int(
        merged_ashby,
        ("regulator_states", "regulator_variety"),
        8,
    )
    disturbance_states = _extract_int(
        merged_ashby,
        ("disturbance_states", "disturbance_variety"),
        4,
    )

    fisher = compute_fisher_geometric_model(
        mutation_radius=mutation_radius,
        pleiotropy_dims=pleiotropy_dims,
        distance_to_optimum=distance_to_optimum,
    )
    may = compute_may_ecosystem_stability(
        num_species=num_species,
        connectance=connectance,
        interaction_sd=interaction_sd,
        self_damping=self_damping,
    )
    ashby = compute_ashby_variety_balance(
        regulator_states=regulator_states,
        disturbance_states=disturbance_states,
    )

    findings: list[str] = []
    fisher_ok = fisher["p_beneficial"] >= min_fisher_prob
    if not fisher_ok:
        findings.append(
            "Fisher survival probability "
            f"{fisher['p_beneficial']:.4f} is below threshold {min_fisher_prob:.4f} "
            f"(recommended safe radius <= {fisher['recommended_safe_step_radius']:.4f})."
        )

    may_ok = bool(may["stable"])
    if not may_ok:
        findings.append(
            "Robert May stability violated: complexity term "
            f"{may['complexity_term']:.4f} >= self_damping {may['self_damping']:.4f} "
            f"(reduce connectance <= {may['max_safe_connectance']:.4f})."
        )

    ashby_ok = bool(ashby["sufficient"])
    if not ashby_ok:
        findings.append(
            "Ashby requisite variety deficit: regulator_states "
            f"{ashby['regulator_states']} < disturbance_states {ashby['disturbance_states']} "
            f"(deficit={ashby['variety_deficit_bits']:.4f} bits)."
        )

    fisher_score = min(1.0, fisher["p_beneficial"] / 0.5)
    may_score = max(0.0, min(1.0, may["stability_margin"] / may["self_damping"])) if may_ok else 0.0
    ashby_score = min(1.0, ashby["variety_ratio"])
    composite_score = round((fisher_score + may_score + ashby_score) / 3.0, 4)

    return {
        "policy_id": "science:fisher-may-ashby",
        "passed": bool(fisher_ok and may_ok and ashby_ok),
        "score": composite_score,
        "findings": findings,
        "metrics": {
            "fisher": fisher,
            "may": may,
            "ashby": ashby,
            "components": {
                "fisher_score": round(fisher_score, 4),
                "may_score": round(may_score, 4),
                "ashby_score": round(ashby_score, 4),
            },
        },
    }


def run_evolution_model(model: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    """Dispatch quantitative evolutionary model execution by model name."""
    key = str(model or "fisher").strip().lower()
    p = _coerce_str_dict(params)

    if key == "fisher":
        return compute_fisher_geometric_model(
            mutation_radius=float(p.get("mutation_radius", p.get("radius", 0.15))),
            pleiotropy_dims=int(p.get("pleiotropy_dims", p.get("pleiotropy", 4))),
            distance_to_optimum=float(p.get("distance_to_optimum", p.get("distance", 1.0))),
        )
    if key == "epistasis":
        return compute_epistasis_landscape(
            w_00=float(p.get("w_00", p.get("w00", 1.0))),
            w_10=float(p.get("w_10", p.get("w10", 1.1))),
            w_01=float(p.get("w_01", p.get("w01", 1.05))),
            w_11=float(p.get("w_11", p.get("w11", 1.2))),
        )
    if key == "ess":
        return compute_ess_signaling_game(
            benefit_v=float(p.get("benefit_v", p.get("benefit", 2.0))),
            conflict_cost_c=float(p.get("conflict_cost_c", p.get("cost", 5.0))),
        )
    if key == "may":
        return compute_may_ecosystem_stability(
            num_species=int(p.get("num_species", p.get("species", 10))),
            connectance=float(p.get("connectance", 0.2)),
            interaction_sd=float(p.get("interaction_sd", 0.25)),
            self_damping=float(p.get("self_damping", p.get("damping", 1.0))),
        )
    if key == "ashby":
        return compute_ashby_variety_balance(
            regulator_states=int(p.get("regulator_states", 16)),
            disturbance_states=int(p.get("disturbance_states", 8)),
        )
    if key == "corpus":
        idx_raw = p.get("indexes_dir")
        idx_path = Path(str(idx_raw)) if idx_raw else None
        return query_evolutionary_corpus(
            topic=str(p.get("topic", "homeostasis")),
            indexes_dir=idx_path,
            limit=int(p.get("limit", 5)),
        )
    if key == "policy":
        return evaluate_ecosystem_evolution_policy(p)
    raise ValueError(
        f"Unknown evolutionary model {model!r}; expected one of: "
        "fisher, epistasis, ess, may, ashby, corpus, policy."
    )


__all__ = [
    "CURATED_EVOLUTION_AXIOMS",
    "EVOLUTION_MODELS_CATALOG",
    "compute_ashby_variety_balance",
    "compute_epistasis_landscape",
    "compute_ess_signaling_game",
    "compute_fisher_geometric_model",
    "compute_may_ecosystem_stability",
    "evaluate_ecosystem_evolution_policy",
    "query_evolutionary_corpus",
    "run_evolution_model",
]
