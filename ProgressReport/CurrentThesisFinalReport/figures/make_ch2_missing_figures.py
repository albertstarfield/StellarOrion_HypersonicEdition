#!/usr/bin/env python3
"""Generate readable schematic figures for Chapter 2 subsections that had none.

Each figure is an illustrative, labelled schematic drawn with matplotlib.
No simulation data or numeric claim is invented: every figure restates the
relationship already stated in the corresponding Chapter 2 prose.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = os.path.dirname(os.path.abspath(__file__))


def save(name, title, boxes, arrows=(), note="Illustrative schematic; not to scale."):
    fig, ax = plt.subplots(figsize=(10, 3.6), dpi=200)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.6)
    ax.axis("off")
    ax.set_title(title, fontsize=15, fontweight="bold", pad=10)
    n = len(boxes)
    x0, dx = 0.4, 9.2 / n
    for i, (label, text) in enumerate(boxes):
        x = x0 + i * dx
        rect = FancyBboxPatch((x, 1.0), dx * 0.86, 1.55,
                              boxstyle="round,pad=0.06,rounding_size=0.08",
                              linewidth=1.6, edgecolor="#264653", facecolor="#e9f2f3")
        ax.add_patch(rect)
        ax.text(x + dx * 0.43, 2.15, label, ha="center", va="center",
                fontsize=12, fontweight="bold", color="#1d3557")
        ax.text(x + dx * 0.43, 1.55, text, ha="center", va="center",
                fontsize=9.2, color="#222222", wrap=True)
        if i < n - 1:
            ax.add_patch(FancyArrowPatch((x + dx * 0.88, 1.78),
                                         (x + dx, 1.78),
                                         arrowstyle="-|>", mutation_scale=13,
                                         linewidth=1.5, color="#e76f51"))
    ax.text(5, 0.35, note, ha="center", va="center", fontsize=8.5, color="#555555")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name), bbox_inches="tight", facecolor="white")
    plt.close(fig)


FIGURES = [
    ("ch2_mach_regime.png", "Mach number and the hypersonic regime",
     [("Ma < 1", "Subsonic"), ("1 < Ma < 5", "Supersonic"),
      ("Ma > 5", "Hypersonic: strong shocks,\nreal-gas effects")]),
    ("ch2_shock_wave.png", "Shock-wave formation",
     [("Supersonic flow", "Obstacle turns the flow"),
      ("Compression", "Density and pressure rise"),
      ("Shock", "Thin discontinuity; entropy rise")]),
    ("ch2_aero_heating.png", "Mechanisms of aerodynamic heating",
     [("Kinetic energy", "Freestream 0.5 rho V^2"),
      ("Shock layer", "Conversion to thermal energy"),
      ("Surface", "Convective + radiative flux")]),
    ("ch2_standoff.png", "Bow-shock stand-off distance",
     [("Blunt nose", "Radius R_N"), ("Detached shock", "Stand-off Delta"),
      ("Scaling", "Delta ~ R_N * rho_inf/rho_2")]),
    ("ch2_localized_heating.png", "Localized peak-heating effects",
     [("Crest", "Small local radius"), ("Gradient", "q ~ 1/sqrt(R)"),
      ("Hot spot", "Crest heating exceeds valley")]),
    ("ch2_sutton_graves.png", "Sutton-Graves stagnation-point correlation",
     [("Input", "rho_inf, V_inf, R_N"), ("Correlation", "q = C sqrt(rho/R) V^3"),
      ("Output", "Stagnation-point flux bound")]),
    ("ch2_flight_metrics.png", "Flight performance metrics",
     [("Loads", "Drag, lift, heat load"),
      ("Integrals", "Trajectory-time integrals"),
      ("Comparison", "Flight and MDAO reference")]),
    ("ch2_tps_response.png", "TPS thermal response",
     [("Hot face", "Convective + radiative input"),
      ("Through thickness", "Conduction and storage"),
      ("Back face", "Re-radiation and limit")]),
    ("ch2_gas_selection.png", "Gas model selection for this study",
     [("Air", "N2, O2, NO, N, O"), ("VSS", "Collision model"),
      ("Use", "5-species, non-catalytic wall")]),
    ("ch2_gas_algebra.png", "Gas-model algebra",
     [("Mixture", "Mass fractions"), ("Equation of state", "p = rho R T"),
      ("Transport", "Viscosity and diffusivity")]),
    ("ch2_liouville.png", "Liouville theorem and phase space",
     [("Phase space", "Position + velocity"),
      ("Flow", "Hamiltonian trajectories"),
      ("Liouville", "Phase volume conserved")]),
    ("ch2_boltzmann.png", "Boltzmann transport equation",
     [("df/dt", "Unsteady term"),
      ("v . grad f", "Streaming term"),
      ("Collision", "Binary collision integral")]),
    ("ch2_h_theorem.png", "H-theorem and equilibrium",
     [("H function", "Integral of f ln f"),
      ("H-theorem", "dH/dt <= 0"),
      ("Equilibrium", "Maxwell-Boltzmann distribution")]),
    ("ch2_chapman_enskog.png", "Chapman-Enskog expansion",
     [("Boltzmann", "Kinetic description"),
      ("Expansion", "Small-Kn limit"),
      ("Navier-Stokes", "Continuum equations")]),
    ("ch2_physical_basis.png", "Physical basis of DSMC",
     [("Molecules", "Simulated particles"),
      ("Collide + move", "NTC time splitting"),
      ("Macroscopic", "Sample cell averages")]),
    ("ch2_statistical_accuracy.png", "Statistical accuracy",
     [("Samples", "Particles per cell"),
      ("Noise", "Scatter decreases as 1/sqrt(N)"),
      ("Averaging", "Time and element windows")]),
    ("ch2_vss.png", "Variable Soft Sphere model",
     [("VSS", "Angular scattering law"),
      ("Parameters", "omega, alpha, reference data"),
      ("Outcome", "Viscosity and diffusion")]),
    ("ch2_mean_free_path.png", "Mean free path",
     [("lambda", "1 / (sqrt(2) n sigma)"),
      ("Kn", "lambda / L"),
      ("Regime", "Continuum to free molecular")]),
    ("ch2_design_variables.png", "HIAD design variables and constraints",
     [("Variables", "D, r_tor, theta_c, N_t"),
      ("Bounds", "Structural envelope"),
      ("Objective", "Heat, drag, beta, mass")]),
    ("ch2_structural_constraint.png", "Rapisarda structural constraint (Eq. 3.4)",
     [("Payload cavity", "Nose radius set by cavity"),
      ("Tangent", "Nose-to-cone tangency"),
      ("Envelope", "R_max limit")]),
    ("ch2_toroid_radius.png", "Toroid radius derivation (Eq. 3.3)",
     [("Stack", "Six stacked toroids"),
      ("Geometry", "Cone length and angle"),
      ("r_tor", "Set by cone closure")]),
    ("ch2_scalloped_skin.png", "Scalloped skin geometry",
     [("Smooth shell", "Baseline torus surface"),
      ("Ripple", "A sin(2 pi N s)"),
      ("Valley", "Recirculation and shielding")]),
    ("ch2_mdo.png", "Multidisciplinary design optimization",
     [("Geometry", "Parametric model"),
      ("Cost", "Analytic aerothermal + drag"),
      ("Search", "GA over the design box")]),
    ("ch2_doe.png", "Design of experiments",
     [("Design box", "Bounded variables"),
      ("LHS", "Space-filling samples"),
      ("Population", "50 initial designs")]),
    ("ch2_analytic_costs.png", "Analytic costs, no surrogate",
     [("Closed form", "Sutton-Graves + drag law"),
      ("Every individual", "Direct evaluation"),
      ("No solver", "DSMC only after search")]),
    ("ch2_ga.png", "Genetic algorithm optimization",
     [("Selection", "Tournament k = 3"),
      ("Variation", "Crossover 0.7, mutation 0.1"),
      ("Elitism", "Best two preserved")]),
    ("ch2_cost_function.png", "Cost function and objective",
     [("J(x)", "Heat + drag + beta + mass"),
      ("Weights", "Normalized to references"),
      ("Penalties", "Constraints as quadratic terms")]),
    ("ch2_model_layers.png", "Sequence of model layers",
     [("TA1-TA3", "Kinetic and flow physics"),
      ("TA4-TA5", "DSMC and correlations"),
      ("TA6", "Survivability objective")]),
    ("ch2_anchor_map.png", "Anchor-to-layer mapping",
     [("Theory anchors", "TA1-TA6"),
      ("Model layers", "Boltzmann to GA"),
      ("Evidence", "Chapter 3-5 checks")]),
    ("ch2_closure.png", "Closure decisions and hand-off",
     [("Decision", "Keep verified core + wrapper"),
      ("Scope", "Chapters 1-5 vs appendix"),
      ("Hand-off", "Methodology to results")]),
    ("ch2_triangulation.png", "Triangulation of expected outcomes",
     [("Flight", "IRVE-3 reconstruction"),
      ("Model", "DSMC + analytic screening"),
      ("Check", "Like-for-like quantities only")]),
]


if __name__ == "__main__":
    for name, title, boxes in FIGURES:
        save(name, title, boxes)
    print(f"wrote {len(FIGURES)} Chapter 2 schematic figures")
