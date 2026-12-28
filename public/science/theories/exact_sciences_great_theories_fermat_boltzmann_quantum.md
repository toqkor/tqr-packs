---
type: Reference
title: "Exact Sciences: Fermat, Boltzmann, and Quantum Mechanics"
description: "Unified variational, statistical-mechanical, and quantum-theoretical foundations in physics and mathematics."
tags: [science, theories, physics, mathematics, fermat, boltzmann, quantum]
status: stable
generated: { by: "sci-subsystems", at: "2026-12-15T14:00:00Z" }
verified: []
stale_after: "2027-06-15"
---

# Exact Sciences: Fermat, Boltzmann, and Quantum Mechanics

## 1. Variational Principles: Fermat to Hamilton
- **Fermat's Principle of Stationary Time:** Light traverses a path between two points such that the optical path length $S = \int n(\mathbf{r})\,ds$ is stationary ($\delta S = 0$).
- **Euler-Lagrange & Hamilton's Principle:** Generalized to classical mechanics via the action functional $\mathcal{A}[q] = \int_{t_1}^{t_2} L(q, \dot{q}, t)\,dt$ with $\delta \mathcal{A} = 0$, yielding $\frac{d}{dt}\frac{\partial L}{\partial \dot{q}_i} - \frac{\partial L}{\partial q_i} = 0$.
- **Noether's Theorem:** Every differentiable continuous symmetry of the action $\mathcal{A}$ corresponds to a local conservation law (time translation $\to$ energy; spatial translation $\to$ momentum; rotation $\to$ angular momentum).

## 2. Statistical Mechanics & Boltzmann Entropy
- **Boltzmann's Equation:** $S = k_B \ln \Omega$, linking macroscopic thermodynamic entropy $S$ to the multiplicity $\Omega$ of accessible microstates consistent with macrostate constraints.
- **Boltzmann Transport & H-Theorem:** Under molecular chaos (*Stoßzahlansatz*), the $H$-functional $H(t) = \int f \ln f\,d^3v$ satisfies $dH/dt \le 0$, grounding macroscopic irreversibility statistically while preserving microscopic time-reversal symmetry.
- **Gibbs & Jaynes MaxEnt:** Equilibrium ensembles (microcanonical, canonical $p_i = Z^{-1} e^{-\beta E_i}$, grand canonical) emerge as maximum-entropy distributions subject to conserved expectation values.

## 3. Quantum Mechanics & Path Integrals
- **Hilbert Space Postulates:** Pure states are rays $|\psi\rangle \in \mathcal{H}$; observables are self-adjoint operators $\hat{A}$; unitary evolution obeys $i\hbar \partial_t |\psi\rangle = \hat{H}|\psi\rangle$.
- **Feynman Path Integral:** Unifies Fermat/Hamilton with quantum mechanics: the propagator $\langle q_f | e^{-i\hat{H}T/\hbar} | q_i \rangle = \int \mathcal{D}[q]\, e^{i\mathcal{A}[q]/\hbar}$. In the semiclassical limit $\hbar \to 0$, stationary-phase interference recovers $\delta \mathcal{A} = 0$.
- **Falsification & Boundary Conditions:** Breakdown of classical determinism at action scales $\mathcal{A} \sim \hbar$; relativistic regime requires Lorentz-covariant QFT; Bell inequalities falsify local hidden-variable completions.
