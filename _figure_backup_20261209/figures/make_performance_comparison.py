#!/usr/bin/env python3
"""Reference-vs-optimized performance comparison (operator request 2026-12-03).

bar chart with four like-for-like pairs taken verbatim from
``tab:performance_comparison`` in ``chapter_04_results.tex``:

  * drag coefficient C_d, analytic:  reference 1.4625, optimized 1.5313
  * heat load Q (DSMC gate leg):     target 165.716, measured 117.526
  * ballistic coefficient beta/beta_ref: 1.0000, 1.0984
  * peak heat flux (Fay--Riddell):   reference 14.361, optimized 13.8313

The analytic cost J has no reference value, so it is stated in the caption
rather than drawn as a bar.  The gate target is the Sutton--Graves value over
the fixed heating window; every number is copied from the thesis (nothing is
invented).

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
REF_COLOR = "#457b9d"
OPT_COLOR = "#2a9d8f"

# (title, ylabel, reference value, optimized value, reference bar label,
#  optimized bar label, change text)
PANELS = [
    ("Drag coefficient $C_d$ (analytic)", "$C_d$", 1.4625, 1.5313,
     "Reference", "Selected\nseed 42", "$+4.70\\,\\%$"),
    ("Integrated heat load $Q$ (DSMC gate leg)", "J/cm$^2$", 165.716, 117.526,
     "Gate target", "Measured\nDSMC", "$-29.08\\,\\%$ accepted"),
    ("Ballistic coefficient $\\beta/\\beta_{ref}$", "ratio", 1.0000, 1.0984,
     "Reference", "Selected\nseed 42", "$+9.84\\,\\%$"),
    ("Peak heat flux $\\dot{q}$ (Fay--Riddell)", "W/cm$^2$", 14.361, 13.8313,
     "Reference", "Selected\nseed 42", "$-3.69\\,\\%$"),
]

CAVEAT = ("Analytic cost $J=4.9614$ for seed 42; no reference $J$ was reported. "
          "Gate target is Sutton--Graves over the fixed heating window; the "
          "accepted verdict rests on the measured DSMC load.")


def main() -> int:
    fig, axes = plt.subplots(2, 2, figsize=(9.2, 6.2), dpi=DPI)
    for ax, (title, ylabel, ref, opt, ref_label, opt_label, change) in zip(
            axes.flat, PANELS):
        bars = ax.bar([ref_label, opt_label], [ref, opt],
                      color=[REF_COLOR, OPT_COLOR], edgecolor=EDGE,
                      lw=1.2, width=0.55)
        for bar, value in zip(bars, (ref, opt)):
            ax.text(bar.get_x() + bar.get_width() / 2.0,
                    bar.get_height() * 1.01,
                    ("%.4f" % value).rstrip("0").rstrip("."),
                    ha="center", va="bottom", fontsize=9, color=INK)
        lo, hi = min(ref, opt), max(ref, opt)
        span = hi - lo if hi > lo else hi
        ax.set_ylim(max(0.0, lo - 0.35 * span), hi + 0.55 * span)
        ax.set_title(title, fontsize=10.5, color=INK, pad=8)
        ax.set_ylabel(ylabel, fontsize=9.5, color=INK)
        ax.tick_params(axis="x", labelsize=9)
        ax.tick_params(axis="y", labelsize=8.5)
        ax.grid(axis="y", color="#dddddd", lw=0.6, zorder=0)
        for s in ax.spines.values():
            s.set_color(EDGE)
        ax.text(0.98, 0.92, change, transform=ax.transAxes,
                ha="right", va="top", fontsize=10.5, color=INK,
                bbox=dict(boxstyle="round,pad=0.25", facecolor="white",
                          edgecolor=EDGE, alpha=0.9))
    fig.suptitle("Performance: reference vs optimized topology",
                 fontsize=13, color=INK, weight="bold", y=0.995)
    fig.text(0.5, 0.012, CAVEAT, ha="center", va="bottom",
             fontsize=8.2, color=INK)
    fig.tight_layout(rect=(0, 0.055, 1, 0.965))
    out = os.path.join(HERE, "fig_performance_comparison.png")
    fig.savefig(out, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
