---
type: Reference
title: "SCI-EX-01: Quantum Path Integral to Fermat-Hamilton Limit"
description: "Worked derivation verifying semiclassical stationary phase recovery and dimensional consistency."
tags: [science, examples, physics, fermat, quantum, path_integral]
status: stable
generated: { by: "sci-subsystems", at: "2026-12-15T14:00:00Z" }
verified: []
stale_after: "2027-06-15"
---

# SCI-EX-01: Quantum Path Integral to Fermat–Hamilton Limit

- **Problem:** Verify how Feynman's quantum propagator recovers Hamilton's Principle ($\delta \mathcal{A} = 0$) and Fermat's Principle in optics.
- **Step 1 (Dimensional Check):** Action $\mathcal{A}[q] = \int L\,dt$ has units $[\mathrm{J}\cdot\mathrm{s}] = [\hbar]$, so $\mathcal{A}/\hbar$ is dimensionless.
- **Step 2 (Stationary Phase):** In $K(q_f, q_i; T) = \int \mathcal{D}[q]\,e^{i\mathcal{A}[q]/\hbar}$, as $\mathcal{A} \gg \hbar$, rapid phase oscillations cancel except near paths where $\delta \mathcal{A}[q] = 0$.
- **Step 3 (Fermat Recovery):** For monochromatic waves of frequency $\omega$, eikonal phase $S = \int k\,ds = \frac{\omega}{c}\int n(\mathbf{r})\,ds$ recovers $\delta \int n\,ds = 0$.
- **Falsifier:** Breakdown occurs when obstacle aperture $a \lesssim \lambda$ (diffraction regime).
