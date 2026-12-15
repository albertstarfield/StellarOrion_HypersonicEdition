"""Compare the IRVE-3 reference with the single design selected by the
ten-seed analytic GA campaign, and illustrate the search protocol.

PURPOSE
    Writes ``figures/hiad_topology_comparison.png`` for Chapter 4. The figure
    shows the two meridional profiles that matter to the current protocol and
    replaces the historical four-tree pass-1/pass-2 comparison.

AXIOMS
    * A flown surface is the polyline stored in
      ``stellarorion_program_proc/results/<tree>/HIAD_custom.surf``.
    * Both bodies are axisymmetric; the meridian is a sufficient view.
    * The gate heat load is quoted from the campaign artifact, not recomputed.
    * The ten seeded runs use no solver; DSMC runs once, after selection.

THEORIES
    Ten repeatable analytic GA draws (seeds 42..51) produce ten winners. The
    single lowest re-evaluated cost J(x) is selected; only that design is
    re-simulated with the full DSMC chain at 2200 steps.

APPLICATIONS
    A single source of truth for Figure 4.15 of the thesis.

CITATIONS
    Rapisarda (2023) MDAO baseline; IRVE-3 flight reconstruction (2012).
"""

from pathlib import Path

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

# Only the reference and the one design selected by the ten-seed campaign.
# Short legend keys: the long originals ("selected design (seed 42, Fay--Riddell)",
# "fixed payload: h=1.7 m, r=0.275 m (IRVE-3)") overran the left axes and were
# clipped at the right border. Full provenance stays in the figure footnote.
TREES = [
    ("00_reference", "#004488", "-", "reference"),
    (
        "seeded_ga_campaign/elite1_seed42",
        "#BB5566",
        "-",
        "selected (seed 42)",
    ),
]


def load(tree):
    path = PROC / "results" / tree / "HIAD_custom.surf"
    if not path.exists():
        raise FileNotFoundError(f"missing flown surface for {tree}: {path}")
    points = read_surf(path)
    return (
        np.array([p[0] for p in points], dtype=float),
        np.array([p[1] for p in points], dtype=float),
    )


def flow_box(ax, x, y, w, h, text, color):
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
    ax.annotate(
        "",
        xy=(x, y),
        xytext=(x - 0.025, y),
        xycoords="axes fraction",
        textcoords="axes fraction",
        arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.2),
    )


def main():
    profiles = {tree: load(tree) for tree, _, _, _ in TREES}

    fig = plt.figure(figsize=(6.0, 6.10), facecolor="white")
    ax_full = fig.add_axes([0.105, 0.545, 0.345, 0.375])
    ax_zoom = fig.add_axes([0.565, 0.545, 0.405, 0.375])
    ax_flow = fig.add_axes([0.045, 0.175, 0.910, 0.285])

    for tree, color, ls, label in TREES:
        x, r = profiles[tree]
        ax_full.plot(x, r, color=color, ls=ls, lw=1.8, label=label)
        ax_full.plot(-x, r, color=color, ls=ls, lw=1.2, alpha=0.65)
    # Fixed IRVE-3 payload envelope (not an optimization variable).  Only the
    # upper half is inside the plotted radial half-section.
    payload = Rectangle(
        (0.0, -0.275), 1.7, 0.55,
        facecolor="#DDDDDD", edgecolor="#777777",
        linewidth=1.2, linestyle="--", alpha=0.85,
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

    ref_x, ref_r = profiles[TREES[0][0]]
    sel_x, sel_r = profiles[TREES[1][0]]
    ax_zoom.plot(ref_x, ref_r, color=TREES[0][1], lw=1.8, label="reference")
    ax_zoom.plot(sel_x, sel_r, color=TREES[1][1], lw=1.8, label="selected")
    ax_zoom.set_xlim(0.30, 0.78)
    ax_zoom.set_ylim(0.78, 1.10)
    ax_zoom.set_aspect("equal", adjustable="box")
    ax_zoom.set_xlabel("axial position [m]", fontsize=7)
    ax_zoom.tick_params(labelsize=6)
    ax_zoom.grid(color=GRID, lw=0.6)
    ax_zoom.set_title("Shoulder envelope detail", fontsize=8, color=INK)
    ax_zoom.legend(loc="lower left", fontsize=6, frameon=False)

    ax_flow.set_axis_off()
    ax_flow.set_title("Selection protocol (current Fay--Riddell ten-seed campaign)", fontsize=8, color=INK)
    bw, bh = 0.21, 0.40
    y = 0.30
    boxes = [
        (0.02, "10 analytic GA runs\nseeds 42..51\nno solver in the loop", "#004488"),
        (0.265, "10 winners\nre-scored by J(x)", "#DDAA33"),
        (0.51, "single lowest-cost design\nseed 42, J=4.9614\nFay--Riddell correlation", "#228833"),
        (0.755, "one DSMC leg\n2200 steps\nq=117.526 J/cm2\n-29.08% vs target", "#BB5566"),
    ]
    for x, text, color in boxes:
        flow_box(ax_flow, x, y, bw, bh, text, color)
    for x in (0.265, 0.51, 0.755):
        flow_arrow(ax_flow, x, y + bh / 2)

    fig.text(
        0.045,
        0.020,
        "Profiles read from results/00_reference/HIAD_custom.surf and\n"
        "results/seeded_ga_campaign/elite1_seed42/HIAD_custom.surf (Fay--Riddell).\n"
        "The gate target is 165.716 J/cm2 (Sutton-Graves over a fixed 13.58 s window).\n"
        "The DSMC heat load is a single-point value; -39.75% against the\n"
        "trajectory-integrated flight value is not a like-for-like pass.",
        fontsize=6.4,
        color=INK,
        linespacing=1.5,
    )

    out = FIG_DIR / "hiad_topology_comparison.png"
    fig.savefig(out, dpi=300, facecolor="white")
    print(f"wrote {out}")
    for tree, _, _, label in TREES:
        x, r = profiles[tree]
        print(f"{label}: {tree} L={x.max():.4f} m r_max={r.max():.4f} m")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
