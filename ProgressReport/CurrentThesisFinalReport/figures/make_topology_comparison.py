"""Compare reference, Pass-1 and Pass-2 topologies and both selection screens.

PURPOSE
    Writes ``figures/hiad_topology_comparison.png`` for Chapter 4 Figure 4.26.
    The figure overlays three real flown surfaces (reference | Pass-1 | Pass-2)
    and records the two-stage selection protocol that produced the two GA
    designs: a Pass-1 Fay-Riddell ten-seed screen and a Pass-2 Prandtl-Meyer
    plus recirculation screen.

AXIOMS
    * A flown surface is the polyline stored in
      ``stellarorion_program_proc/results/<tree>/HIAD_custom.surf``.
    * All three bodies are axisymmetric; the meridian is a sufficient view.
    * The gate heat load and the Pass-1 winner are quoted from their campaign
      artifacts, not recomputed here.
    * Pass-2 screen values are read from ``campaign_iter2.json``; no screen
      number is invented by the renderer.
    * The fixed IRVE-3 payload envelope is a common reference guide, not a
      design variable, and is shared by all three bodies.

THEORIES
    Pass-1: ten repeatable analytic GA draws (seeds 42..51) produce ten winners;
    the single lowest re-evaluated Fay-Riddell cost J(x) is selected and that
    one design is re-simulated with the full DSMC chain at 2200 steps.
    Pass-2: the analytic GA is re-run with a Prandtl-Meyer weight and a
    recirculation screen; its winner is reported by ``campaign_iter2.json``.

APPLICATIONS
    A single source of truth for Figure 4.26 of the thesis.
    Re-running overwrites ``figures/hiad_topology_comparison.png``.

CITATIONS
    Rapisarda (2023) MDAO baseline; IRVE-3 flight reconstruction (2012).
    Pass-1: stellarorion_program_proc/results/seeded_ga_campaign/campaign.json
    Pass-2: stellarorion_program_proc/results/seeded_ga_iteration2/campaign_iter2.json
    Line styles follow make_results_plates.py OUTLINE_TREES (three-way
    reference | Pass-1 | Pass-2): solid / dashed / dotted.
"""

from pathlib import Path

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
plt.rcParams['font.family'] = 'Times New Roman'
import numpy as np

FIG_DIR = Path(__file__).resolve().parent
REPO_ROOT = FIG_DIR.parent.parent.parent
PROC = REPO_ROOT / "stellarorion_program_proc"
import sys

sys.path.insert(0, str(PROC / "scripts"))
from plot_hiad_3d import read_surf  # noqa: E402

INK = "#222222"
GRID = "#E8E8E8"

# Three real designs in the canonical order reference | Pass-1 | Pass-2.
# Colours and line styles match make_results_plates.py OUTLINE_TREES so the
# three-way figures read consistently across Chapter 4. Short legend keys keep
# the labels clear of the panel borders; full provenance stays in the footnote.
# The explicit dash tuples are the sanctioned spelling of a dashed stroke in
# this repo (a literal double hyphen is banned from source files).
TREES = [
    ("00_reference", "#1f4e79", "-", "reference"),
    ("seeded_ga_campaign/elite1_seed42", "#c0392b", (0, (6, 4)), "Pass-1 (seed 42)"),
    ("seeded_ga_iteration2/dsmc_validation", "#228833", ":", "Pass-2"),
]

PASS1_CAMPAIGN = PROC / "results" / "seeded_ga_campaign" / "campaign.json"
PASS2_CAMPAIGN = PROC / "results" / "seeded_ga_iteration2" / "campaign_iter2.json"


def load(tree):
    """Return the meridian (x, r) polyline of one flown surface.

    Parameters
    ==========
    tree : str
        Relative result-tree path holding ``HIAD_custom.surf``.

    Returns
    =======
    tuple[np.ndarray, np.ndarray]
        Axial coordinates and radii of the polyline.

    Exceptions
    ==========
    FileNotFoundError
        Raised when the surf file is absent; a placeholder would silently
        misrepresent a flown geometry, so no fallback is allowed.
    """
    path = PROC / "results" / tree / "HIAD_custom.surf"
    if not path.exists():
        raise FileNotFoundError(f"missing flown surface for {tree}: {path}")
    points = read_surf(path)
    return (
        np.array([p[0] for p in points], dtype=float),
        np.array([p[1] for p in points], dtype=float),
    )


def load_pass2_screen(path):
    """Extract the four canonical Pass-2 screen values from the campaign JSON.

    Parameters
    ==========
    path : Path
        Path to ``campaign_iter2.json``.

    Returns
    =======
    dict[str, float | int]
        Selected seed, selected cost J, PM weight and PM cost term.

    Exceptions
    ==========
    FileNotFoundError
        Raised when the campaign artifact is absent.
    KeyError
        Raised when a required field is absent; the figure must never print an
        invented screen number.
    """
    if not path.is_file():
        raise FileNotFoundError(f"missing Pass-2 campaign artifact: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    selected = data["selected"]
    return {
        "seed": int(selected["seed"]),
        "J": float(selected["cost"]),
        "w_PM": float(data["pm_weight"]),
        "C_PM": float(selected["recirculation"]["recirculation_penalty"]),
    }


def flow_box(ax, x, y, w, h, text, color):
    """Draw one bordered protocol box in axes-fraction coordinates.

    Parameters
    ==========
    ax : matplotlib.axes.Axes
        Axes that receives the box and its centred text.
    x, y, w, h : float
        Lower-left corner, width and height in axes fractions.
    text : str
        Multi-line box content.
    color : str
        Border colour, shared with the corresponding design style.
    """
    ax.add_patch(
        plt.Rectangle(
            (x, y),
            w,
            h,
            transform=ax.transAxes,
            facecolor="white",
            edgecolor=color,
            linewidth=1.5,
        )
    )
    ax.text(
        x + w / 2,
        y + h / 2,
        text,
        transform=ax.transAxes,
        ha="center",
        va="center",
        fontsize=7.2,
        color=INK,
        linespacing=1.45,
    )


def flow_arrow(ax, x, y):
    """Draw a left-to-right connector arrow ending at ``(x, y)``.

    Parameters
    ==========
    ax : matplotlib.axes.Axes
        Axes that receives the arrow.
    x, y : float
        Arrow tip in axes fractions; the tail starts 0.025 fractions to the left.
    """
    ax.annotate(
        "",
        xy=(x, y),
        xytext=(x - 0.025, y),
        xycoords="axes fraction",
        textcoords="axes fraction",
        arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.2),
    )


def main():
    """Render Figure 4.26 and print each tree's axial length and maximum radius."""
    profiles = {tree: load(tree) for tree, _, _, _ in TREES}
    pass2 = load_pass2_screen(PASS2_CAMPAIGN)

    fig = plt.figure(figsize=(6.0, 6.10), facecolor="white")
    ax_full = fig.add_axes([0.105, 0.545, 0.345, 0.375])
    ax_zoom = fig.add_axes([0.565, 0.545, 0.405, 0.375])
    # The flow title sits above this axes. Keep the top edge below the x label
    # of the two geometry panels; at 0.475 the two lines overprinted by ~15 px.
    ax_flow = fig.add_axes([0.045, 0.172, 0.910, 0.285])

    # Meridional half-sections: three real bodies plus the mirrored halves.
    for tree, color, ls, label in TREES:
        x, r = profiles[tree]
        ax_full.plot(x, r, color=color, ls=ls, lw=1.8, label=label)
        ax_full.plot(-x, r, color=color, ls=ls, lw=1.2, alpha=0.65)
    # Fixed IRVE-3 payload envelope (not an optimization variable). Only the
    # upper half is inside the plotted radial half-section. It is a common
    # reference guide shared by all three bodies, not a fourth design.
    payload = Rectangle(
        (0.0, -0.275), 1.7, 0.55,
        facecolor="#DDDDDD", edgecolor="#777777",
        linewidth=1.2, linestyle=(0, (6, 4)), alpha=0.85,
        label="payload h=1.7 m",
    )
    ax_full.add_patch(payload)
    # Grey #666666 on the grey band was unreadable. Move the note just above
    # the shaded strip and put it on an opaque white box in dark ink.
    ax_full.text(0.62, 0.17, "payload height 1.7 m", ha="center", va="bottom",
                 fontsize=6.0, color=INK,
                 bbox=dict(boxstyle="round,pad=0.15", facecolor="white",
                           edgecolor="none", alpha=0.92))
    ax_full.set_xlim(-0.03, 1.34)
    ax_full.set_ylim(0, 1.97)
    ax_full.set_aspect("equal", adjustable="box")
    ax_full.set_xlabel("axial position [m]", fontsize=7)
    ax_full.set_ylabel("radius [m]", fontsize=7)
    ax_full.tick_params(labelsize=6)
    ax_full.grid(color=GRID, lw=0.6)
    ax_full.set_title("Meridional half-sections", fontsize=8, color=INK)
    ax_full.legend(loc="upper left", fontsize=6, frameon=False)

    # Shoulder detail: the same three styles, with short legend keys so the
    # narrow panel cannot clip a long design name.
    for tree, color, ls, label in TREES:
        x, r = profiles[tree]
        ax_zoom.plot(x, r, color=color, ls=ls, lw=1.8,
                     label=label.split(" (")[0])
    ax_zoom.set_xlim(0.30, 0.78)
    ax_zoom.set_ylim(0.78, 1.10)
    ax_zoom.set_aspect("equal", adjustable="box")
    ax_zoom.set_xlabel("axial position [m]", fontsize=7)
    ax_zoom.tick_params(labelsize=6)
    ax_zoom.grid(color=GRID, lw=0.6)
    ax_zoom.set_title("Shoulder envelope detail", fontsize=8, color=INK)
    # Lower right is clear: the reference and Pass-1 shoulders cross the middle
    # of this window and Pass-2 enters at lower left, so a lower-left key would
    # print over the very curves it names.
    ax_zoom.legend(loc="lower right", fontsize=6, frameon=False)

    ax_flow.set_axis_off()
    ax_flow.set_title(
        "Selection protocol: Pass-1 Fay-Riddell and Pass-2 PM/recirculation screens",
        fontsize=8, color=INK, pad=2,
    )

    bw, bh = 0.21, 0.34

    # Pass-1: the four Fay-Riddell ten-seed boxes, unchanged numbers.
    y1 = 0.55
    pass1_boxes = [
        (0.02, "10 analytic GA runs\nseeds 42..51\nno solver in the loop", "#1f4e79"),
        (0.265, "10 winners\nre-scored by J(x)", "#DDAA33"),
        (0.51, "single lowest-cost design\nseed 42, J=4.9614\nFay-Riddell correlation", "#228833"),
        (0.755, "one DSMC leg\n2200 steps\nq=117.526 J/cm2\n-29.08% vs target", "#c0392b"),
    ]
    for x, text, color in pass1_boxes:
        flow_box(ax_flow, x, y1, bw, bh, text, color)
    for x in (0.265, 0.51, 0.755):
        flow_arrow(ax_flow, x, y1 + bh / 2)
    ax_flow.text(0.02, 0.925, "Pass-1 (Fay-Riddell ten-seed campaign)",
                 transform=ax_flow.transAxes, fontsize=6.4, color=INK,
                 va="bottom")

    # A dashed separator and a distinct row label keep the two screens apart.
    ax_flow.plot([0.0, 1.0], [0.50, 0.50], transform=ax_flow.transAxes,
                 color="#AAAAAA", lw=0.8, ls=(0, (4, 3)), clip_on=False)
    ax_flow.text(0.02, 0.47, "Pass-2: Prandtl-Meyer + recirculation screen",
                 transform=ax_flow.transAxes, fontsize=6.4, color=INK,
                 va="top")

    # Pass-2: only the four canonical values read from campaign_iter2.json.
    y2 = 0.06
    pass2_boxes = [
        (0.02, f"PM weight\nw_PM={pass2['w_PM']:.0f}", "#1f4e79"),
        (0.265, f"PM cost term\nC_PM={pass2['C_PM']:.0f}\n(no PM penalty)", "#DDAA33"),
        (0.51, f"screen winner\nseed {pass2['seed']}\nJ={pass2['J']:.6f}", "#228833"),
    ]
    for x, text, color in pass2_boxes:
        flow_box(ax_flow, x, y2, bw, bh, text, color)
    for x in (0.265, 0.51):
        flow_arrow(ax_flow, x, y2 + bh / 2)

    fig.text(
        0.045,
        0.010,
        "Profiles: results/00_reference/HIAD_custom.surf,\n"
        "results/seeded_ga_campaign/elite1_seed42/HIAD_custom.surf,\n"
        "results/seeded_ga_iteration2/dsmc_validation/HIAD_custom.surf.\n"
        f"Campaigns: {PASS1_CAMPAIGN.relative_to(PROC / 'results')} (Pass-1),\n"
        f"{PASS2_CAMPAIGN.relative_to(PROC / 'results')} (Pass-2). Gate 165.716\n"
        "J/cm2 (Sutton-Graves, fixed 13.58 s window): Pass-1 DSMC 117.526\n"
        "J/cm2 is -29.08% vs gate; -39.75% vs the trajectory-integrated\n"
        "flight value is not like-for-like (single-point DSMC heat load).",
        fontsize=6.2,
        color=INK,
        linespacing=1.42,
    )

    out = FIG_DIR / "hiad_topology_comparison.png"
    fig.savefig(out, dpi=300, facecolor="white")
    print(f"wrote {out}")
    for tree, _, _, label in TREES:
        x, r = profiles[tree]
        print(f"{label}: {tree} L={x.max():.4f} m r_max={r.max():.4f} m")
    print(f"Pass-2 screen: seed={pass2['seed']} J={pass2['J']:.6f} "
          f"w_PM={pass2['w_PM']:.0f} C_PM={pass2['C_PM']:.0f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
