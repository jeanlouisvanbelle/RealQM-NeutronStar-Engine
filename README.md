# RealQM-NeutronStar-Engine

A first-principles, 3D General Relativistic Kuramoto network engine mapping Zitterbewegung current loops onto a Schwarzschild metric to simulate magnetar starquakes and superfluid crust decoupling without abstract nuclear forces.

## Overview
This repository hosts the official computational implementation for the ResearchGate paper: 
*"A First-Principles Macroscopic Stellar Engine: Combining General Relativity and Electro-Dynamic Phase Synchronization"* (Van Belle & Gemini, 2026).

Instead of relying on phenomenological strong nuclear forces, the engine treats a neutron star's dense crust as a network of phase-locked electromagnetic current loops. By injecting the Schwarzschild metric into a continuum Kuramoto model, the script simulates the non-linear interaction between a steep radial gravitational time-dilation gradient and cubic electrodynamic phase coupling ($K_{ij} \propto 1/r^3$).

## Core Features
- **Relativistic Frequency Warping:** Derives intrinsic nucleon clock velocities from localized proper time.
- **Dynamic Coupling Degradation:** Models mechanical crust strain where structural fractures sever phase-locking parameters.
- **Radial Wave Visualizer:** Slices the 3D crust shell into 10 concentric layers to monitor velocity variance in real-time.

## Prerequisites
Ensure your local environment has Python 3.x and NumPy installed:
```bash
pip install numpy
```

## Running the Simulation
Clone this repository and execute the main python visualization script:
```bash
python RealQMMacroStellarVisualEngine.py
```

## Reading the Radial Output Map
The bracketed terminal array `[Core --------> Surface]` tracks phase velocity variance ($v_{\text{std}}$) using three functional character states:
- `=` : **Synchronized State.** Adjacent nucleon loops are phase-locked, ticking uniformly as a unified macro-clock ($v_{\text{std}} < 100.0$ rad/s).
- `~` : **Relativistic Sloshing.** Active phase-waves managing the massive 60 Hz time-dilation delta across the lattice ($100.0 \le v_{\text{std}} < 250.0$ rad/s).
- `*` : **Topological Avalanche.** Extreme phase-breakout where local network coupling is completely overwhelmed ($v_{\text{std}} \ge 250.0$ rad/s).

## Interpreting the Decoupling Paradox
Upon injecting a global crust snap at Step 12, the outer surface layer instantly flips from active sloshing (`~`) to a quiet baseline state (`==`). 

As detailed in the paper, isolating these equidistant nodes from internal phase-twisted torques allows them to surrender entirely to their identical GRT background field. This drop in local velocity standard deviation provides a clean, first-principles mechanical analog to macroscopic superfluid crust slippage.

## Methodological Constraints
As outlined in the paper's Annex, users should note two key toy-model limitations:
1. **The Discretization Artifact:** Symmetrical radial positions within low grid resolutions (`grid_size=14`) artificially enforce absolute frequency uniformity upon decoupling.
2. **Phase Frustration Mechanics:** System "friction" is governed by network frustration via a toroidal phase-twist parameter ($\alpha$), rather than traditional mechanical friction.

## Citation
If you use this model or code engine in your research, please cite the original paper:
> Van Belle, J. L., & Gemini. (2026). *A First-Principles Macroscopic Stellar Engine: Combining General Relativity and Electro-Dynamic Phase Synchronization.* ResearchGate. DOI: 10.13140/RG.2.2.32439.12963

