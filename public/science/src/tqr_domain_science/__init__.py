"""Public harness-pack/v1 domain pack for scientific rigor and causal verification."""

from __future__ import annotations

from tqr_domain_science.evolution_models import (
    CURATED_EVOLUTION_AXIOMS,
    EVOLUTION_MODELS_CATALOG,
    compute_ashby_variety_balance,
    compute_epistasis_landscape,
    compute_ess_signaling_game,
    compute_fisher_geometric_model,
    compute_may_ecosystem_stability,
    evaluate_ecosystem_evolution_policy,
    query_evolutionary_corpus,
    run_evolution_model,
)
from tqr_domain_science.inquiry_fsm import (
    INQUIRY_STAGES,
    ScientificInquiryFSM,
)
from tqr_domain_science.inquiry_fsm import (
    ScientificEditionAndFreshnessGuard as InquiryEditionAndFreshnessGuard,
)
from tqr_domain_science.plugin import (
    PACK_NAME,
    PACK_PROTOCOL,
    PACK_VERSION,
    SciencePackPlugin,
    ScientificEditionAndFreshnessGuard,
    check_falsifiability,
    check_scientific_edition,
    compute_evalue,
    create_plugin,
    evaluate_tost_and_abstention,
    query_science_vault,
)

__all__ = [
    "CURATED_EVOLUTION_AXIOMS",
    "EVOLUTION_MODELS_CATALOG",
    "INQUIRY_STAGES",
    "PACK_NAME",
    "PACK_PROTOCOL",
    "PACK_VERSION",
    "InquiryEditionAndFreshnessGuard",
    "SciencePackPlugin",
    "ScientificEditionAndFreshnessGuard",
    "ScientificInquiryFSM",
    "check_falsifiability",
    "check_scientific_edition",
    "compute_ashby_variety_balance",
    "compute_epistasis_landscape",
    "compute_ess_signaling_game",
    "compute_evalue",
    "compute_fisher_geometric_model",
    "compute_may_ecosystem_stability",
    "create_plugin",
    "evaluate_ecosystem_evolution_policy",
    "evaluate_tost_and_abstention",
    "query_evolutionary_corpus",
    "query_science_vault",
    "run_evolution_model",
]
