#!/usr/bin/env python3
"""Three-way performance comparison: reference, Pass-1 and Pass-2.

Every value is copied from ``tab:performance_comparison`` in
``chapter_04_results.tex``.  The reference column is the resimulated
``00_reference`` tree, Pass-1 is ``campaign.json`` and Pass-2 is the canonical
``campaign_iter2.json``.  No value is invented.

The bars are analytic or first-order screening quantities -- not raw DSMC
surface loads.  The labels therefore name the design/geometry variant, not a
stochastic random-seed draw; see IDENT_NOTE for the number identities shared
with ``make_ch4_summary_figures.py``.

The wake-touch, reattachment and C_PM panels use the first-order screening
proxy of ``iteration2_prandtl_meyer.py`` at the common screening
M_inf = 10.2427; they are not a wake solver and are not a like-for-like
validation.

USAGE
=====
    stellarorion_program_proc/venv_validation/bin/python3 \
        figures/make_performance_comparison.py
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.family"] = "Times New Roman"
HERE = os.path.dirname(os.path.abspath(__file__))
DPI = 200
INK = "#1d3557"
EDGE = "#264653"
COLORS = ("#457b9d", "#e9c46a", "#2a9d8f")
LABELS = ("Reference\ngeometry", "Pass-1\ngeometry", "Pass-2\ngeometry")

# (title, ylabel, [reference, Pass-1, Pass-2])
PANELS = [
    ("Drag coefficient $C_d$ (analytic)", "$C_d$",
     [1.4625, 1.5313, 1.6188]),
    ("Heat load $Q$, Fay-Riddell screening", "J/cm$^2$",
     [165.716, 212.02, 164.231]),
    ("Peak flux $\\dot{q}$, Fay-Riddell", "W/cm$^2$",
     [14.361, 13.8313, 12.0914]),
    ("Payload wake touch, common screen", "percent",
     [58.96, 67.78, 53.26]),
    ("Expansion reattachment $r_{re}$, common screen", "m",
     [0.1129, 0.0886, 0.1285]),
    ("Recirculation penalty $C_{PM}$, common screen", "dimensionless",
     [0.3476, 0.4594, 0.2836]),
]

IDENT_NOTE = (
    "Labels name the design/geometry variant, not a stochastic DSMC draw; every bar is analytic "
    "or a first-order screening value. Reference FR load 165.716 = the gate target (a documented "
    "coincidence); Pass-1 FR load 212.02 = the gate-summary figure's 'Analytic FR screening' of "
    "the selected seed-42 design."
)
CAVEAT = ("Three different conditions and objectives: not a like-for-like ranking. "
          "Wake touch is a first-order screening proxy at M_inf = 10.2427, "
          "not a wake solver. The Pass-2 raw DSMC load is not a verdict.")


def main() -> int:
    fig, axes = plt.subplots(2, 3, figsize=(12.6, 6.6), dpi=DPI)
    for ax, (title, ylabel, values) in zip(axes.flat, PANELS):
        bars = ax.bar(LABELS, values, color=COLORS, edgecolor=EDGE,
                      lw=1.2, width=0.62)
        for bar, value in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width() / 2.0,
                    bar.get_height() * 1.01,
                    ("%.4f" % value).rstrip("0").rstrip("."),
                    ha="center", va="bottom", fontsize=8.5, color=INK)
        hi = max(values)
        ax.set_ylim(0.0, hi * 1.20 if hi > 0 else 1.0)
        ax.set_title(title, fontsize=10.0, color=INK, pad=7)
        ax.set_ylabel(ylabel, fontsize=9.0, color=INK)
        ax.tick_params(axis="x", labelsize=8.0)
        ax.tick_params(axis="y", labelsize=8.0)
        ax.grid(axis="y", color="#dddddd", lw=0.6, zorder=0)
        for side in ax.spines.values():
            side.set_color(EDGE)
    fig.suptitle("Performance: reference vs Pass-1 vs Pass-2",
                  fontsize=13, color=INK, weight="bold", y=0.995)
    fig.text(0.5, 0.048, IDENT_NOTE, ha="center", va="bottom",
             fontsize=7.4, color=INK)
    fig.text(0.5, 0.012, CAVEAT, ha="center", va="bottom",
             fontsize=8.0, color=INK)
    fig.tight_layout(rect=(0, 0.09, 1, 0.965))
    out = os.path.join(HERE, "fig_performance_comparison.png")
    fig.savefig(out, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
