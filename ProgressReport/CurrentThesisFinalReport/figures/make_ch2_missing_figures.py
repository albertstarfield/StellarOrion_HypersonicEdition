#!/usr/bin/env python3
"""Generate readable, illustrative schematic figures for Chapter 2.

Each figure is drawn as a labelled flow with normal-sized text and an
explicit "not to scale" note.  Every figure is fitted to its printed width
with print_fit so the declared point sizes are the printed point sizes.
No simulation data or numeric claim is invented.
"""
from __future__ import annotations

import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Ellipse
from matplotlib.textpath import TextPath

plt.rcParams['font.family'] = 'Times New Roman'
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import print_fit as pf  # noqa: E402

OUT = HERE
PRINT_W = 0.85 * pf.TEXT_W_IN  # width=0.85\textwidth for all ch2_* figures
NOTE = "Illustrative schematic; not to scale. No numeric result is claimed."


def base(title: str):
    fig, ax = plt.subplots(figsize=(pf.TEXT_W_IN * 0.85, pf.TEXT_W_IN * 0.85 * 0.5), dpi=pf.DPI)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.0)
    ax.axis("off")
    ax.set_title(title, fontsize=12, fontweight="bold", pad=8)
    fig.canvas.draw()  # establish the renderer so text can be measured in points
    return fig, ax


def wrap_lines(s, fs, weight, max_pt):
    """Word-wrap s into lines no wider than max_pt points, measured in the
    declared Times New Roman face.  A single word longer than max_pt is kept
    intact (it cannot be split), but the schematic strings used here all wrap.
    """
    fp = FontProperties(family="Times New Roman", size=fs, weight=weight)
    lines, cur = [], ""
    for word in s.split():
        trial = (cur + " " + word).strip()
        width = TextPath((0, 0), trial, prop=fp).get_extents().width
        if width <= max_pt or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def box(ax, x, y, w, h, label, text, fc="#e9f2f3", ec="#264653", fs=9.5):
    """Draw one labelled box with text wrapped to the box width and the
    wrapped lines distributed vertically.  No line overflows into a neighbour.

    2026-12-03 operator fix: the old version drew label and body as single
    lines that overlapped adjacent panels (a line could be 469 px wide inside
    a 210 px box).  Both are now wrapped to the inner box width and stacked.
    """
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.06",
                       linewidth=1.3, edgecolor=ec, facecolor=fc)
    ax.add_patch(p)
    fig = ax.figure
    renderer = fig.canvas.get_renderer()
    ax_px = ax.get_window_extent(renderer=renderer).width
    px_per_data = ax_px / 10.0
    inner_px = max(28.0, w * px_per_data - 16.0)
    max_pt = inner_px * 72.0 / fig.dpi
    body_fs = fs - 1.2
    lab_lines = wrap_lines(label, fs, "bold", max_pt)
    body_lines = wrap_lines(text, body_fs, "normal", max_pt)

    # Shrink only if the wrapped block would not fit the box height.
    line_data = (fs * 1.05) * fig.dpi / 72.0 / px_per_data
    while (len(lab_lines) + len(body_lines) + 1) * line_data > h * 0.94 and fs > 6.5:
        fs -= 0.5
        body_fs = fs - 1.2
        lab_lines = wrap_lines(label, fs, "bold", max_pt)
        body_lines = wrap_lines(text, body_fs, "normal", max_pt)
        line_data = (fs * 1.05) * fig.dpi / 72.0 / px_per_data

    total = (len(lab_lines) + len(body_lines) + 1) * line_data
    cy = y + (h + total) / 2.0
    for ln in lab_lines:
        ax.text(x + w / 2, cy, ln, ha="center", va="center",
                fontsize=fs, fontweight="bold", color="#1d3557")
        cy -= line_data
    cy -= line_data  # gap between label and body
    for ln in body_lines:
        ax.text(x + w / 2, cy, ln, ha="center", va="center",
                fontsize=body_fs, color="#222222")
        cy -= line_data


def arrow(ax, x1, y1, x2, y2, color="#e76f51", text=None):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                 mutation_scale=12, lw=1.4, color=color))
    if text:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.12, text, ha="center",
                fontsize=8.5, color=color)


def flow(title, panels, note=NOTE, extras=None):
    fig, ax = base(title)
    n = len(panels)
    dx = 9.2 / n
    x0 = 0.4
    for i, (label, text) in enumerate(panels):
        x = x0 + i * dx
        box(ax, x, 0.90, dx * 0.92, 2.45, label, text)
        if i < n - 1:
            arrow(ax, x + dx * 0.94, 2.12, x + dx, 2.12)
    ax.text(5.0, 0.40, note, ha="center", va="center", fontsize=8.5,
            color="#555555", style="italic")
    if extras:
        extras(ax)
    pf.assert_inside_canvas(fig)
    pf.save_to_print_width(fig, _name_for(title), PRINT_W, close=True)
    return


# map title -> filename provided by caller; we instead pass filename explicitly
_CURRENT = {"name": None}


def make(name, title, panels, extras=None):
    global _CURRENT
    _CURRENT["name"] = name
    fig, ax = base(title)
    n = len(panels)
    dx = 9.2 / n
    x0 = 0.4
    for i, (label, text) in enumerate(panels):
        x = x0 + i * dx
        box(ax, x, 0.90, dx * 0.92, 2.45, label, text)
        if i < n - 1:
            arrow(ax, x + dx * 0.94, 2.12, x + dx, 2.12)
    ax.text(5.0, 0.40, NOTE, ha="center", va="center", fontsize=8.5,
            color="#555555", style="italic")
    if extras:
        extras(ax)
    pf.assert_inside_canvas(fig)
    fig.savefig(os.path.join(HERE, name), dpi=pf.DPI, bbox_inches="tight",
                pad_inches=0.02, facecolor="white")
    plt.close(fig)


FIGURES = [
    ("ch2_mach_regime.png", "Mach number and the hypersonic regime",
     [("Ma < 1", "Subsonic flow"), ("1 < Ma < 5", "Supersonic flow"),
      ("Ma > 5", "Hypersonic: strong shocks,\nreal-gas effects"),
      ("Ma >> 1", "High enthalpy,\ndissociation")]),
    ("ch2_shock_wave.png", "Shock-wave formation and properties",
     [("Supersonic flow", "Obstacle turns the stream"), ("Compression", "Density and pressure rise"),
      ("Shock", "Thin discontinuity,\nentropy rise"), ("Wake", "Subsonic region behind shock")]),
    ("ch2_aero_heating.png", "Mechanisms of aerodynamic heating",
     [("Kinetic energy", "Freestream 0.5 rho V^2"), ("Shock layer", "Conversion to thermal energy"),
      ("Boundary layer", "Convective transport"), ("Surface", "Convective + radiative flux")]),
    ("ch2_standoff.png", "Bow-shock stand-off distance",
     [("Blunt nose", "Nose radius R_N"), ("Detached shock", "Stand-off distance Delta"),
      ("Scaling", "Delta ~ R_N rho_inf/rho_2"), ("Limit", "Delta -> 0 as R_N -> 0")]),
    ("ch2_localized_heating.png", "Localized peak-heating effects",
     [("Crest", "Small local radius"), ("Gradient", "q ~ 1/sqrt(R)"),
      ("Hot spot", "Crest heating exceeds valley"), ("Design", "Avoid sharp crests")]),
    ("ch2_sutton_graves.png", "Sutton-Graves stagnation-point correlation",
     [("Input", "rho_inf, V_inf, R_N"), ("Correlation", "q = C sqrt(rho/R) V^3"),
      ("Output", "Stagnation-point flux bound"), ("Use", "Screening only")]),
    ("ch2_flight_metrics.png", "Flight performance metrics",
     [("Loads", "Drag, lift, heat load"), ("Integrals", "Trajectory-time integrals"),
      ("Comparison", "Flight and MDAO reference"), ("Check", "Like-for-like quantities")]),
    ("ch2_tps_response.png", "TPS thermal response",
     [("Hot face", "Convective + radiative input"), ("Through thickness", "Conduction and storage"),
      ("Back face", "Re-radiation and limit"), ("Survival", "Back-face temperature")]),
    ("ch2_gas_selection.png", "Gas model selection for this study",
     [("Air", "N2, O2, NO, N, O"), ("VSS", "Collision model"),
      ("Wall", "Non-catalytic surface"), ("Use", "5-species reacting flow")]),
    ("ch2_gas_algebra.png", "Gas-model algebra",
     [("Mixture", "Mass fractions"), ("Equation of state", "p = rho R T"),
      ("Transport", "Viscosity and diffusivity"), ("Energy", "Enthalpy and Cp(T)")]),
    ("ch2_liouville.png", "Liouville theorem and phase space",
     [("Phase space", "Position + velocity"), ("Flow", "Hamiltonian trajectories"),
      ("Liouville", "Phase volume conserved"), ("Limit", "Continuum from kinetic")]),
    ("ch2_boltzmann.png", "Boltzmann transport equation",
     [("df/dt", "Unsteady term"), ("v . grad f", "Streaming term"),
      ("Collision", "Binary collision integral"), ("Equilibrium", "Maxwell-Boltzmann")]),
    ("ch2_h_theorem.png", "H-theorem and equilibrium",
     [("H function", "Integral of f ln f"), ("H-theorem", "dH/dt <= 0"),
      ("Equilibrium", "Maxwell-Boltzmann distribution"), ("Limit", "Entropy increases")]),
    ("ch2_chapman_enskog.png", "Chapman-Enskog expansion",
     [("Boltzmann", "Kinetic description"), ("Expansion", "Small-Kn limit"),
      ("Navier-Stokes", "Continuum equations"), ("Transport", "Coefficients")]),
    ("ch2_physical_basis.png", "Physical basis of DSMC",
     [("Molecules", "Simulated particles"), ("Collide + move", "NTC time splitting"),
      ("Macroscopic", "Sample cell averages"), ("Limit", "Continuum as Kn -> 0")]),
    ("ch2_statistical_accuracy.png", "Statistical accuracy",
     [("Samples", "Particles per cell"), ("Noise", "Scatter ~ 1/sqrt(N)"),
      ("Averaging", "Time and element windows"), ("Trade-off", "Cost vs noise")]),
    ("ch2_vss.png", "Variable Soft Sphere model",
     [("VSS", "Angular scattering law"), ("Parameters", "omega, alpha, data"),
      ("Outcome", "Viscosity and diffusion"), ("Use", "Hypersonic air")]),
    ("ch2_mean_free_path.png", "Mean free path",
     [("lambda", "1/(sqrt(2) n sigma)"), ("Kn", "lambda / L"),
      ("Regime", "Continuum to free molecular"), ("Threshold", "Kn ~ 0.01")]),
    ("ch2_design_variables.png", "HIAD design variables and constraints",
     [("Variables", "D, r_tor, theta_c, N_t"), ("Bounds", "Structural envelope"),
      ("Objective", "Heat, drag, beta, mass"), ("Search", "Bounded box")]),
    ("ch2_structural_constraint.png", "Structural integration constraint",
     [("Payload cavity", "Nose radius set by cavity"), ("Tangent", "Nose-to-cone tangency"),
      ("Envelope", "R_max limit"), ("Check", "No intersection")]),
    ("ch2_toroid_radius.png", "Toroid radius derivation",
     [("Stack", "Six stacked toroids"), ("Geometry", "Cone length and angle"),
      ("r_tor", "Set by cone closure"), ("Check", "Tangency")]),
    ("ch2_scalloped_skin.png", "Scalloped skin geometry",
     [("Smooth shell", "Baseline torus surface"), ("Ripple", "A sin(2 pi N s)"),
      ("Valley", "Recirculation and shielding"), ("Effect", "Heat-flux modulation")]),
    ("ch2_mdo.png", "Multidisciplinary design optimization",
     [("Geometry", "Parametric model"), ("Cost", "Analytic aerothermal + drag"),
      ("Search", "GA over design box"), ("Check", "Like-for-like")]),
    ("ch2_doe.png", "Design of experiments",
     [("Design box", "Bounded variables"), ("LHS", "Space-filling samples"),
      ("Population", "50 initial designs"), ("Output", "Training set")]),
    ("ch2_analytic_costs.png", "Analytic costs, no surrogate",
     [("Closed form", "Fay--Riddell + drag law"), ("Every individual", "Direct evaluation"),
      ("No solver", "DSMC only after search"), ("Benefit", "Fast screening")]),
    ("ch2_ga.png", "Genetic algorithm optimization",
     [("Selection", "Tournament k = 3"), ("Variation", "Crossover 0.7, mutation 0.1"),
      ("Elitism", "Best two preserved"), ("Stop", "Generation limit")]),
    ("ch2_cost_function.png", "Cost function and objective",
     [("J(x)", "Heat + drag + beta + mass"), ("Weights", "Normalized to references"),
      ("Penalties", "Constraints as quadratic terms"), ("Output", "Scalar J")]),
    ("ch2_model_layers.png", "Sequence of model layers",
     [("TA1-TA3", "Kinetic and flow physics"), ("TA4-TA5", "DSMC and correlations"),
      ("TA6", "Survivability objective"), ("Chain", "Boltzmann to GA")]),
    ("ch2_anchor_map.png", "Anchor-to-layer mapping",
     [("Theory anchors", "TA1-TA6"), ("Model layers", "Boltzmann to GA"),
      ("Evidence", "Chapter 3-5 checks"), ("Trace", "Anchor -> claim")]),
    ("ch2_closure.png", "Closure decisions and hand-off",
     [("Decision", "Keep verified core + wrapper"), ("Scope", "Chapters 1-5 vs appendix"),
      ("Hand-off", "Methodology to results"), ("Check", "Cross-references")]),
    ("ch2_triangulation.png", "Triangulation of expected outcomes",
     [("Flight", "IRVE-3 reconstruction"), ("Model", "DSMC + analytic screening"),
      ("Check", "Like-for-like quantities only"), ("Result", "Agreement within scatter")]),
]


def main() -> int:
    for name, title, panels in FIGURES:
        make(name, title, panels)
        print(f"  wrote {name}")
    print(f"wrote {len(FIGURES)} Chapter 2 schematic figures")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
_CURRENT = None
