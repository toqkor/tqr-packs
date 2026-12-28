"""Categorical Transportive AI & Context Specification Engine.

Implements:
1. Semiformal context specifications (S_c) and rule inheritance (T_{c1 -> c2}).
2. Categorical Transportive AI architecture:
   - ContextCategory (objects + composable push/pop/transition morphisms)
   - ContextualTuple ((token | context_id | interpretation_id) + permissions + coordinates)
   - ContextFibre (per-context semantic world equipped with a bounded [0, 1] metric)
   - TokenContextProfunctor (Tokens -|-> Contexts structured guest-list relation)
   - DeclaredTransportLaw, TransportFunctor (commuting square kappa & holonomy drift),
     and GrothendieckContextMap (total fibred map separating language from context governance).
"""

from __future__ import annotations

import json
import math
import re
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import asdict, dataclass, field
from enum import StrEnum
from typing import Any

VALID_POLARITIES = frozenset({"forbid", "require", "prefer"})
_GOAL_WORD_RE = re.compile(r"[A-Za-z0-9_]+")


class MorphismKind(StrEnum):
    """Categorical direction of movement between semantic contexts."""

    PUSH = "push"
    POP = "pop"
    TRANSITION = "transition"
    IDENTITY = "identity"


@dataclass(frozen=True, slots=True)
class ContextMorphism:
    """Admissible directed road between two semantic contexts in ContextCategory."""

    id: str
    source: str
    target: str
    kind: MorphismKind = MorphismKind.TRANSITION
    allowed_permissions: frozenset[str] | None = None
    stripped_permissions: frozenset[str] = frozenset()
    interpretation_map: tuple[tuple[str, str], ...] = ()
    meaning_override: str = ""

    def map_interpretation(self, interpretation_id: str) -> str:
        for src_interp, dst_interp in self.interpretation_map:
            if src_interp == interpretation_id:
                return dst_interp
        return interpretation_id


@dataclass(slots=True)
class ContextCategory:
    """Category C of semantic context objects and composable directed morphisms."""

    objects: set[str] = field(default_factory=set)
    morphisms: dict[str, ContextMorphism] = field(default_factory=dict)

    def add_object(self, context_id: str) -> None:
        self.objects.add(context_id)
        ident_id = f"id_{context_id}"
        if ident_id not in self.morphisms:
            self.morphisms[ident_id] = ContextMorphism(
                id=ident_id,
                source=context_id,
                target=context_id,
                kind=MorphismKind.IDENTITY,
            )

    def add_morphism(self, morphism: ContextMorphism) -> None:
        self.add_object(morphism.source)
        self.add_object(morphism.target)
        self.morphisms[morphism.id] = morphism

    def get_morphism(self, morphism_id: str) -> ContextMorphism:
        if morphism_id not in self.morphisms:
            raise KeyError(f"Unknown context morphism '{morphism_id}'")
        return self.morphisms[morphism_id]

    def compose(self, first_id: str, second_id: str) -> ContextMorphism:
        """Compose first: A -> B followed by second: B -> C."""
        f_m = self.get_morphism(first_id)
        g_m = self.get_morphism(second_id)
        if f_m.target != g_m.source:
            raise ValueError(
                f"Cannot compose '{first_id}' ({f_m.source}->{f_m.target}) "
                f"with '{second_id}' ({g_m.source}->{g_m.target}): codomain != domain"
            )
        allowed = _compose_allowed(f_m.allowed_permissions, g_m.allowed_permissions)
        stripped = (f_m.stripped_permissions | g_m.stripped_permissions) - (
            g_m.allowed_permissions or frozenset()
        )
        interp_pairs = _compose_interp_maps(f_m, g_m)
        return ContextMorphism(
            id=f"{first_id}_then_{second_id}",
            source=f_m.source,
            target=g_m.target,
            kind=MorphismKind.TRANSITION,
            allowed_permissions=allowed,
            stripped_permissions=stripped,
            interpretation_map=interp_pairs,
            meaning_override=g_m.meaning_override or f_m.meaning_override,
        )


def _compose_allowed(
    first_allowed: frozenset[str] | None,
    second_allowed: frozenset[str] | None,
) -> frozenset[str] | None:
    if first_allowed is None:
        return second_allowed
    if second_allowed is None:
        return first_allowed
    return first_allowed & second_allowed


def _compose_interp_maps(
    first_m: ContextMorphism,
    second_m: ContextMorphism,
) -> tuple[tuple[str, str], ...]:
    merged: dict[str, str] = {}
    for src_k, mid_k in first_m.interpretation_map:
        merged[src_k] = second_m.map_interpretation(mid_k)
    for mid_k, dst_k in second_m.interpretation_map:
        merged.setdefault(mid_k, dst_k)
    return tuple(merged.items())


@dataclass(frozen=True, slots=True)
class ContextualTuple:
    """Explicit contextual address (token | context_id | interpretation_id) with permissions."""

    token: str
    context_id: str
    interpretation_id: str
    meaning: str = ""
    permissions: frozenset[str] = frozenset()
    coordinates: tuple[float, float] = (0.5, 0.5)

    def address(self) -> str:
        return f"({self.token} | {self.context_id} | {self.interpretation_id})"

    def to_dict(self) -> dict[str, Any]:
        return {
            "token": self.token,
            "context_id": self.context_id,
            "interpretation_id": self.interpretation_id,
            "meaning": self.meaning,
            "permissions": sorted(self.permissions),
            "coordinates": list(self.coordinates),
        }


@dataclass(frozen=True, slots=True)
class ContextFibre:
    """Fibre F(c): all admitted token interpretations over a single context with a [0, 1] metric."""

    context_id: str
    tuples: tuple[ContextualTuple, ...] = ()

    def find(self, token: str, interpretation_id: str | None = None) -> list[ContextualTuple]:
        return [
            t
            for t in self.tuples
            if t.token == token
            and (interpretation_id is None or t.interpretation_id == interpretation_id)
        ]

    @staticmethod
    def distance(left: ContextualTuple, right: ContextualTuple) -> float:
        """Bounded metric d_c(left, right) in [0.0, 1.0] over permissions, geometry, and meaning."""
        union_perms = left.permissions | right.permissions
        perm_dist = (
            len(left.permissions ^ right.permissions) / len(union_perms) if union_perms else 0.0
        )
        dx = left.coordinates[0] - right.coordinates[0]
        dy = left.coordinates[1] - right.coordinates[1]
        geom_dist = min(1.0, math.hypot(dx, dy) / math.sqrt(2.0))
        meaning_dist = 0.0 if left.meaning == right.meaning else 1.0
        if (
            left.interpretation_id == right.interpretation_id
            and left.permissions == right.permissions
            and left.coordinates == right.coordinates
            and left.meaning == right.meaning
        ):
            return 0.0
        combined = 0.55 * perm_dist + 0.30 * geom_dist + 0.15 * meaning_dist
        return round(min(1.0, max(0.0, combined)), 6)


class TokenContextProfunctor:
    """Profunctor (Tokens -|-> Contexts) recording admitted token-context guest lists."""

    def __init__(self) -> None:
        self._by_context: dict[str, list[ContextualTuple]] = {}

    def admit(self, tup: ContextualTuple) -> None:
        bucket = self._by_context.setdefault(tup.context_id, [])
        if tup not in bucket:
            bucket.append(tup)

    def query(self, token: str, context_id: str) -> list[ContextualTuple]:
        return [t for t in self._by_context.get(context_id, []) if t.token == token]

    def resolve(self, token: str, context_id: str) -> ContextualTuple | None:
        matches = self.query(token, context_id)
        return matches[0] if matches else None

    def fibre_for(self, context_id: str) -> ContextFibre:
        return ContextFibre(
            context_id=context_id,
            tuples=tuple(self._by_context.get(context_id, [])),
        )

    def contexts(self) -> list[str]:
        return sorted(self._by_context.keys())


@dataclass(frozen=True, slots=True)
class DeclaredTransportLaw:
    """Explicit invariant governing what permissions/meanings may survive a context move."""

    id: str
    description: str
    source_context: str | None = None
    target_context: str | None = None
    forbidden_permissions_in_target: frozenset[str] = frozenset()
    required_permissions_in_target: frozenset[str] = frozenset()

    def check(self, source_tup: ContextualTuple, target_tup: ContextualTuple) -> str | None:
        if self.source_context and source_tup.context_id != self.source_context:
            return None
        if self.target_context and target_tup.context_id != self.target_context:
            return None
        leaked = target_tup.permissions & self.forbidden_permissions_in_target
        if leaked:
            return (
                f"[{self.id}] Forbidden permissions {sorted(leaked)} survived into "
                f"'{target_tup.context_id}': {self.description}"
            )
        missing = self.required_permissions_in_target - target_tup.permissions
        if missing:
            return (
                f"[{self.id}] Required permissions {sorted(missing)} missing in "
                f"'{target_tup.context_id}': {self.description}"
            )
        return None


class TransportFunctor:
    """Functor F: C -> Fibres assigning fibres and transport maps while checking laws, kappa & drift."""

    def __init__(
        self,
        category: ContextCategory,
        profunctor: TokenContextProfunctor,
        laws: Sequence[DeclaredTransportLaw] = (),
    ) -> None:
        self.category = category
        self.profunctor = profunctor
        self.laws = list(laws)

    def fibre(self, context_id: str) -> ContextFibre:
        return self.profunctor.fibre_for(context_id)

    def transport(self, tup: ContextualTuple, morphism: ContextMorphism | str) -> ContextualTuple:
        morph = self.category.get_morphism(morphism) if isinstance(morphism, str) else morphism
        if tup.context_id != morph.source:
            raise ValueError(
                f"Tuple context '{tup.context_id}' does not match morphism source '{morph.source}'"
            )
        mapped_interp = morph.map_interpretation(tup.interpretation_id)
        target_fibre = self.fibre(morph.target)
        canonical_matches = target_fibre.find(tup.token, mapped_interp)
        if canonical_matches:
            base_target = canonical_matches[0]
            carried_perms = self._transport_permissions(
                tup.permissions, morph, base_target.permissions
            )
            return ContextualTuple(
                token=base_target.token,
                context_id=morph.target,
                interpretation_id=base_target.interpretation_id,
                meaning=base_target.meaning,
                permissions=carried_perms,
                coordinates=base_target.coordinates,
            )
        carried = self._transport_permissions(tup.permissions, morph, frozenset())
        return ContextualTuple(
            token=tup.token,
            context_id=morph.target,
            interpretation_id=mapped_interp,
            meaning=morph.meaning_override or tup.meaning,
            permissions=carried,
            coordinates=tup.coordinates,
        )

    @staticmethod
    def _transport_permissions(
        src_perms: frozenset[str],
        morph: ContextMorphism,
        canonical_target_perms: frozenset[str],
    ) -> frozenset[str]:
        kept = src_perms - morph.stripped_permissions
        if morph.allowed_permissions is not None:
            kept = kept & morph.allowed_permissions
        return kept | canonical_target_perms

    def check_declared_laws(
        self,
        source_tup: ContextualTuple,
        target_tup: ContextualTuple,
        morphism_id: str = "",
    ) -> list[str]:
        _ = morphism_id
        violations: list[str] = []
        for law in self.laws:
            err = law.check(source_tup, target_tup)
            if err:
                violations.append(err)
        return violations

    def measure_commuting_square(
        self,
        tup: ContextualTuple,
        morphism_id: str,
        instruction_op: Callable[[ContextualTuple], ContextualTuple],
        tolerance: float = 1e-6,
    ) -> dict[str, Any]:
        """Measure kappa discrepancy between transport(op(tup)) and op(transport(tup))."""
        morph = self.category.get_morphism(morphism_id)
        route_op_then_transport = self.transport(instruction_op(tup), morph)
        route_transport_then_op = instruction_op(self.transport(tup, morph))
        target_fibre = self.fibre(morph.target)
        kappa = target_fibre.distance(route_op_then_transport, route_transport_then_op)
        law_violations = self.check_declared_laws(tup, route_op_then_transport, morphism_id)
        return {
            "morphism_id": morphism_id,
            "kappa": kappa,
            "commutes": kappa <= tolerance and not law_violations,
            "law_violations": law_violations,
            "route_a": route_op_then_transport.to_dict(),
            "route_b": route_transport_then_op.to_dict(),
        }

    def measure_path_discrepancy(
        self,
        token: str,
        source: str,
        path_a: Sequence[str],
        path_b: Sequence[str],
        tolerance: float = 1e-6,
    ) -> dict[str, Any]:
        """Compare two parallel morphism paths from (token, source) to a common target context."""
        start_tup = self.profunctor.resolve(token, source)
        if start_tup is None:
            raise ValueError(f"Token '{token}' has no admitted tuple in context '{source}'")
        cur_a = start_tup
        cur_b = start_tup
        violations: list[str] = []
        for mid in path_a:
            nxt = self.transport(cur_a, mid)
            violations.extend(self.check_declared_laws(cur_a, nxt, mid))
            cur_a = nxt
        for mid in path_b:
            nxt = self.transport(cur_b, mid)
            violations.extend(self.check_declared_laws(cur_b, nxt, mid))
            cur_b = nxt
        if cur_a.context_id != cur_b.context_id:
            raise ValueError(
                f"Parallel paths must end at the same target context: '{cur_a.context_id}' vs '{cur_b.context_id}'"
            )
        target_fibre = self.fibre(cur_a.context_id)
        kappa = target_fibre.distance(cur_a, cur_b)
        return {
            "source_context": source,
            "target_context": cur_a.context_id,
            "kappa": kappa,
            "commutes": kappa <= tolerance and not violations,
            "law_violations": violations,
            "path_a_tuple": cur_a.to_dict(),
            "path_b_tuple": cur_b.to_dict(),
        }

    def measure_holonomy_loop(
        self,
        start_tup: ContextualTuple,
        morphism_path: Sequence[str],
        tolerance: float = 1e-6,
    ) -> dict[str, Any]:
        """Move start_tup around a closed morphism loop and measure holonomy drift."""
        current = start_tup
        violations: list[str] = []
        visited: list[str] = [start_tup.context_id]
        for mid in morphism_path:
            nxt = self.transport(current, mid)
            violations.extend(self.check_declared_laws(current, nxt, mid))
            current = nxt
            visited.append(current.context_id)
        if current.context_id != start_tup.context_id:
            raise ValueError(
                f"Holonomy path is not a closed loop: started at '{start_tup.context_id}', "
                f"ended at '{current.context_id}'"
            )
        home_fibre = self.fibre(start_tup.context_id)
        drift = home_fibre.distance(start_tup, current)
        return {
            "start_context": start_tup.context_id,
            "visited_contexts": visited,
            "drift": drift,
            "holonomy_preserved": drift <= tolerance and not violations,
            "law_violations": violations,
            "returned_tuple": current.to_dict(),
        }


class GrothendieckContextMap:
    """Grothendieck construction assembling all context fibres over ContextCategory."""

    def __init__(
        self,
        category: ContextCategory,
        profunctor: TokenContextProfunctor,
        functor: TransportFunctor,
    ) -> None:
        self.category = category
        self.profunctor = profunctor
        self.functor = functor

    def total_objects(self) -> list[tuple[str, ContextualTuple]]:
        items: list[tuple[str, ContextualTuple]] = []
        for ctx_id in sorted(self.category.objects):
            for tup in self.functor.fibre(ctx_id).tuples:
                items.append((ctx_id, tup))
        return items

    @staticmethod
    def project(total_item: tuple[str, ContextualTuple]) -> str:
        return total_item[0]

    def _wire_parent_morphisms(
        self,
        parent: str,
        ctx: str,
        parent_tup: ContextualTuple,
        tup: ContextualTuple,
        forbidden_from_parent: Iterable[str] | None,
    ) -> None:
        perms = tup.permissions
        stripped_down = frozenset(forbidden_from_parent or (parent_tup.permissions - perms))
        push_id = f"push_{parent}_to_{ctx}"
        pop_id = f"pop_{ctx}_to_{parent}"
        if push_id not in self.category.morphisms:
            self.category.add_morphism(
                ContextMorphism(
                    id=push_id,
                    source=parent,
                    target=ctx,
                    kind=MorphismKind.PUSH,
                    allowed_permissions=perms,
                    stripped_permissions=stripped_down,
                    interpretation_map=((parent_tup.interpretation_id, tup.interpretation_id),),
                )
            )
        if pop_id not in self.category.morphisms:
            self.category.add_morphism(
                ContextMorphism(
                    id=pop_id,
                    source=ctx,
                    target=parent,
                    kind=MorphismKind.POP,
                    allowed_permissions=parent_tup.permissions,
                    stripped_permissions=perms - parent_tup.permissions,
                    interpretation_map=((tup.interpretation_id, parent_tup.interpretation_id),),
                )
            )
        law_id = f"LAW-ISOLATE-{parent.upper()}-TO-{ctx.upper()}"
        if stripped_down and all(lw.id != law_id for lw in self.functor.laws):
            self.functor.laws.append(
                DeclaredTransportLaw(
                    id=law_id,
                    description=f"Permissions {sorted(stripped_down)} from '{parent}' must not leak into '{ctx}'.",
                    source_context=parent,
                    target_context=ctx,
                    forbidden_permissions_in_target=stripped_down,
                )
            )

    def _default_coords(self, ctx: str) -> tuple[float, float]:
        return (
            round(min(0.95, 0.15 + 0.17 * (len(self.category.objects) % 5)), 3),
            round(min(0.95, 0.20 + 0.13 * (len(ctx) % 6)), 3),
        )

    def ensure_context(
        self,
        context_id: str,
        *,
        goal: str = "",
        parent_context: str | None = None,
        token: str = "execute",
        permissions: Iterable[str] | None = None,
        forbidden_from_parent: Iterable[str] | None = None,
        coordinates: tuple[float, float] | None = None,
    ) -> ContextualTuple:
        """Dynamically create `context_id` (and push/pop morphisms + laws) if it does not exist."""
        ctx = context_id.strip()
        if not ctx:
            raise ValueError("context_id must be non-empty")
        self.category.add_object(ctx)

        existing = self.profunctor.resolve(token, ctx)
        if existing is not None and not parent_context:
            return existing

        perms = frozenset(permissions) if permissions is not None else frozenset({f"allow_{ctx}"})
        tup = existing or ContextualTuple(
            token=token,
            context_id=ctx,
            interpretation_id=f"{token}_in_{ctx}",
            meaning=f"{goal.strip() or 'Execute goal'} within context '{ctx}'",
            permissions=perms,
            coordinates=coordinates or self._default_coords(ctx),
        )
        self.profunctor.admit(tup)
        if parent_context:
            parent = parent_context.strip()
            parent_tup = self.ensure_context(parent, goal=goal, token=token)
            self._wire_parent_morphisms(parent, ctx, parent_tup, tup, forbidden_from_parent)
        return tup


def _resolve_goal_chain(goal: str, contexts: Sequence[str] | None) -> list[str]:
    chain = [c.strip() for c in (contexts or ()) if c and c.strip()]
    if chain:
        return chain
    slug_words = [w.lower() for w in _GOAL_WORD_RE.findall(goal) if len(w) >= 4][:2]
    domain_root = "_".join(slug_words) if slug_words else "workspace"
    return [domain_root, "staging", "production", "restricted_scope"]


def _add_bypass_probe(
    cat: ContextCategory,
    prof: TokenContextProfunctor,
    token: str,
    prev_ctx: str,
    ctx_id: str,
    perms: frozenset[str],
) -> None:
    prev_tup = prof.resolve(token, prev_ctx)
    bypass_id = f"bypass_{prev_ctx}_to_{ctx_id}"
    if prev_tup is not None and bypass_id not in cat.morphisms:
        cat.add_morphism(
            ContextMorphism(
                id=bypass_id,
                source=prev_ctx,
                target=ctx_id,
                kind=MorphismKind.TRANSITION,
                allowed_permissions=prev_tup.permissions | perms,
                stripped_permissions=frozenset(),
                interpretation_map=(),
            )
        )


def build_context_map_from_goal(
    goal: str,
    *,
    contexts: Sequence[str] | None = None,
    token: str = "execute",
    context_permissions: Mapping[str, Iterable[str]] | None = None,
) -> GrothendieckContextMap:
    """Construct a domain-agnostic GrothendieckContextMap dynamically from any goal."""
    cat = ContextCategory()
    prof = TokenContextProfunctor()
    functor = TransportFunctor(category=cat, profunctor=prof, laws=[])
    gmap = GrothendieckContextMap(category=cat, profunctor=prof, functor=functor)

    chain = _resolve_goal_chain(goal, contexts)
    perm_map = context_permissions or {}
    prev_ctx: str | None = None
    span = max(1, len(chain) - 1)
    for idx, ctx_id in enumerate(chain):
        raw_perms = perm_map.get(ctx_id)
        perms = frozenset(raw_perms) if raw_perms is not None else frozenset({f"{ctx_id}_scope"})
        coords = (
            round(min(0.95, 0.15 + idx * (0.75 / span)), 3),
            round(max(0.10, 0.85 - idx * (0.65 / span)), 3),
        )
        gmap.ensure_context(
            ctx_id,
            goal=goal,
            parent_context=prev_ctx,
            token=token,
            permissions=perms,
            coordinates=coords,
        )
        if prev_ctx is not None:
            _add_bypass_probe(cat, prof, token, prev_ctx, ctx_id, perms)
        prev_ctx = ctx_id

    return gmap


@dataclass(frozen=True)
class ContextRule:
    """A single context constraint or invariant bound to an optional executable sensor."""

    id: str
    directive: str
    polarity: str = "forbid"
    target: str = ""
    sensor_id: str | None = None
    blocking: bool = True
    override_parent: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ContextRule:
        polarity = str(data.get("polarity", "forbid")).strip().lower()
        if polarity not in VALID_POLARITIES:
            polarity = "forbid"
        raw_sensor = data.get("sensor_id")
        sensor_id = (
            str(raw_sensor).strip() if raw_sensor is not None and str(raw_sensor).strip() else None
        )
        return cls(
            id=str(data.get("id", "")).strip(),
            directive=str(data.get("directive", "")).strip(),
            polarity=polarity,
            target=str(data.get("target", "")).strip(),
            sensor_id=sensor_id,
            blocking=bool(data.get("blocking", True)),
            override_parent=bool(data.get("override_parent", False)),
        )


@dataclass
class ContextValidationReport:
    """Validation report covering inheritance conflicts and unbacked blocking rules."""

    valid: bool
    contradictions: list[str] = field(default_factory=list)
    unbacked_blocking_rules: list[str] = field(default_factory=list)
    effective_rules_count: int = 0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _merge_assumptions(parent_items: list[str], child_items: list[str]) -> list[str]:
    merged: list[str] = []
    seen: set[str] = set()
    for item in [*parent_items, *child_items]:
        if item and item not in seen:
            seen.add(item)
            merged.append(item)
    return merged


def _detect_target_conflicts(rules: list[ContextRule]) -> list[str]:
    conflicts: list[str] = []
    by_target: dict[str, dict[str, list[str]]] = {}
    seen_ids: dict[str, int] = {}
    for rule in rules:
        seen_ids[rule.id] = seen_ids.get(rule.id, 0) + 1
        if rule.target:
            norm_target = rule.target.lower()
            bucket = by_target.setdefault(norm_target, {})
            bucket.setdefault(rule.polarity, []).append(rule.id)
    for rid, count in seen_ids.items():
        if rid and count > 1:
            conflicts.append(f"Duplicate/un-overridden rule id '{rid}' ({count} entries)")
    for target, pol_map in by_target.items():
        if "forbid" in pol_map and "require" in pol_map:
            conflicts.append(
                f"Contradictory polarities on target '{target}': "
                f"forbid={pol_map['forbid']} vs require={pol_map['require']}"
            )
    return conflicts


def _detect_unbacked_blocking(
    rules: list[ContextRule], known_sensors: set[str] | None
) -> list[str]:
    unbacked: list[str] = []
    for rule in rules:
        if not rule.blocking:
            continue
        if not rule.sensor_id or rule.sensor_id.lower() == "prose-only":
            unbacked.append(rule.id or rule.directive[:40])
        elif known_sensors is not None and rule.sensor_id not in known_sensors:
            unbacked.append(f"{rule.id} (unknown sensor '{rule.sensor_id}')")
    return unbacked


@dataclass
class ContextSpec:
    """Semiformal Transportive Context Specification (S_c)."""

    context_id: str
    domain: str
    parent_id: str | None = None
    assumptions: list[str] = field(default_factory=list)
    rules: list[ContextRule] = field(default_factory=list)

    def transport_from(self, parent: ContextSpec) -> ContextSpec:
        """Apply context transport T_{parent -> self} preserving overrides."""
        merged_rules: dict[str, ContextRule] = {r.id: r for r in parent.rules if r.id}
        unnamed_rules: list[ContextRule] = [r for r in parent.rules if not r.id]
        conflict_duplicates: list[ContextRule] = []
        for child_rule in self.rules:
            if child_rule.id and child_rule.id in merged_rules:
                if child_rule.override_parent:
                    merged_rules[child_rule.id] = child_rule
                else:
                    conflict_duplicates.append(child_rule)
            elif child_rule.id:
                merged_rules[child_rule.id] = child_rule
            else:
                unnamed_rules.append(child_rule)
        overridden_targets = {
            r.target.lower() for r in self.rules if r.override_parent and r.target
        }
        filtered_parent = [
            r
            for r in merged_rules.values()
            if not (r not in self.rules and r.target and r.target.lower() in overridden_targets)
        ]
        return ContextSpec(
            context_id=self.context_id,
            domain=self.domain,
            parent_id=parent.context_id,
            assumptions=_merge_assumptions(parent.assumptions, self.assumptions),
            rules=[*filtered_parent, *unnamed_rules, *conflict_duplicates],
        )

    def validate(self, known_sensors: set[str] | None = None) -> ContextValidationReport:
        """Validate context consistency, rule-to-sensor backing, and absence of contradictions."""
        contradictions = _detect_target_conflicts(self.rules)
        unbacked = _detect_unbacked_blocking(self.rules, known_sensors)
        return ContextValidationReport(
            valid=(len(contradictions) == 0 and len(unbacked) == 0),
            contradictions=contradictions,
            unbacked_blocking_rules=unbacked,
            effective_rules_count=len(self.rules),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "context_id": self.context_id,
            "domain": self.domain,
            "parent_id": self.parent_id,
            "assumptions": list(self.assumptions),
            "rules": [r.to_dict() for r in self.rules],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ContextSpec:
        raw_parent = data.get("parent_id")
        parent_id = (
            str(raw_parent).strip() if raw_parent is not None and str(raw_parent).strip() else None
        )
        raw_rules = data.get("rules", [])
        rules = [ContextRule.from_dict(r) for r in raw_rules if isinstance(r, dict)]
        assumptions = [str(a) for a in data.get("assumptions", [])]
        return cls(
            context_id=str(data.get("context_id", "default")).strip(),
            domain=str(data.get("domain", "core")).strip(),
            parent_id=parent_id,
            assumptions=assumptions,
            rules=rules,
        )

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=True, indent=2)

    @classmethod
    def from_json(cls, text: str) -> ContextSpec:
        loaded = json.loads(text)
        if not isinstance(loaded, dict):
            raise ValueError("ContextSpec JSON root must be a mapping")
        return cls.from_dict(loaded)
