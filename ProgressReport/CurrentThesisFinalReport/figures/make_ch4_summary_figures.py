#!/usr/bin/env python3
"""Regenerate the two Chapter 4 summary figures (operator request 2026-12-03:
less narration, more graphics/tables).

fig_gate_summary.png
    Bar chart of the four integrated heat-load numbers already stated in the
    text. Number identities are shared with make_performance_comparison.py:
      212.02  -- analytic Fay--Riddell screening of the selected seed-42 design
                 (the "Pass-1" variant in the performance figure).
      165.716 -- analytic gate target Q_target (this coincides numerically with
                 the reference Fay--Riddell screening value in the performance
                 figure; see chapter_04_gate.tex).
      117.526 -- accepted correlation-derived screening load of that design
                 (29.08 % below target).
      195.058 -- IRVE-3 flight reconstruction (diagnostic only).
    Sources: results/seeded_ga_campaign/campaign.json and chapter_04_gate.tex.

fig_validation_parity.png
    Two-unit-panel bar chart of the quantities of Table 4.14 (tab:validation):
    peak heat flux and total heat load for IRVE-3 flight, the MDAO
    (Fay--Riddell) reference, and this work's Sutton--Graves single-point value.
    The two units are carried by separate axes; the caption states that the
    comparison is not like-for-like.

Every number is copied from the thesis tables; nothing is invented.

USAGE
=====
    stellarorion_program_proc/venv_validation/bin/python3 \\
        figures/make_ch4_summary_figures.py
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

CAVEAT = (
    "Not a validation verdict: this work's total heat load is ~15% below IRVE-3. "
    "Flight/MDAO entries are reconstructed trajectory peaks or integrated loads; "
    "the StellarOrion values are Sutton--Graves correlations at the run condition "
    "(single point / fixed 13.58 s window). Units differ between the panels."
)
GATE_NOTE = (
    "Gate basis: the accepted value is a correlation-derived screening load compared with the "
    "analytic Sutton--Graves target Q_target = 165.716 J/cm^2 (fixed 13.58 s window);\n"
    "not a like-for-like DSMC or flight validation.  'Elite seed 42' = the single selected design "
    "(x = [3.0, 0.050, 40 deg])\n"
    "submitted to the high-fidelity leg."
)


def _finish(fig, name):
    fig.savefig(os.path.join(HERE, name), dpi=DPI, bbox_inches="tight",
                facecolor="white")
    plt.close(fig)
    print("wrote", name)


def gate_summary():
    """Integrated heat loads: analytic screening, gate, accepted case, flight."""
    labels = ["Analytic FR screening\n(seed-42 design)", "Gate target",
              "Accepted screening\n(elite seed 42)",
              "IRVE-3 flight\nreconstruction (diagnostic)"]
    values = [212.02, 165.716, 117.526, 195.058]
    colors = ["#e9c46a", "#457b9d", "#2a9d8f", "#e76f51"]
    fig, ax = plt.subplots(figsize=(7.6, 4.8), dpi=DPI)
    bars = ax.bar(labels, values, color=colors, edgecolor=EDGE, lw=1.2,
                  width=0.62)
    for b, v in zip(bars, values):
        ax.text(b.get_x() + b.get_width() / 2, v + 4, f"{v:.3f}",
                ha="center", va="bottom", fontsize=12, color=INK)
    # Land the arrow on the right half of the bar top so it does not cross the
    # centred "117.526" value label; the opaque box keeps the text legible.
    ax.annotate("accepted:\n29.08 % below target",
                xy=(2.25, 117.526), xytext=(2.25, 165),
                fontsize=10.5, color="#1b7f5a", ha="center", va="bottom",
                bbox=dict(facecolor="white", edgecolor="none", alpha=1.0,
                          pad=1.5),
                arrowprops=dict(arrowstyle="->", color="#1b7f5a", lw=1.2))
    ax.set_ylabel("Integrated heat load  (J/cm$^2$)", fontsize=13,
                  color=INK)
    ax.set_ylim(0, 250)
    ax.tick_params(labelsize=12, colors=INK)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_title("Heat-load gate summary", fontsize=15, fontweight="bold",
                 color=INK, pad=10)
    # Reserve an explicit band for the note: ax.transAxes text below the axes
    # is invisible to tight_layout and would otherwise sit on the tick labels.
    fig.subplots_adjust(left=0.10, right=0.98, top=0.90, bottom=0.26)
    fig.text(0.10, 0.015, GATE_NOTE, ha="left", va="bottom", fontsize=8.0,
             color="#555555", style="italic")
    _finish(fig, "fig_gate_summary.png")


def validation_parity():
    """Peak flux and heat load: IRVE-3 vs MDAO vs this work (tab:validation).

    Each panel carries its own unit so W/cm^2 and J/cm^2 are never pooled under
    a single unlabelled "Value" scale.
    """
    names = ["IRVE-3\nflight", "MDAO\n(Fay--Riddell)",
             "This work\n(SG$^{\\dagger}$)"]
    colors = ["#e76f51", "#457b9d", "#e9c46a"]
    series = [
        ("Peak heat flux", "W/cm$^2$", [14.36, 13.83, 15.36]),
        ("Total heat load", "J/cm$^2$", [195.06, 195.17, 165.72]),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(8.4, 4.6), dpi=DPI)
    for ax, (title, unit, values) in zip(axes, series):
        bars = ax.bar(range(3), values, color=colors, edgecolor=EDGE,
                      lw=1.1, width=0.58, zorder=3)
        for bar, value in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width() / 2,
                    value + max(values) * 0.02, f"{value:.2f}",
                    ha="center", va="bottom", fontsize=10.5, color=INK)
        ax.set_xticks(range(3))
        ax.set_xticklabels(names, fontsize=10.5, color=INK)
        ax.set_title(title, fontsize=13, color=INK, pad=8)
        ax.set_ylabel(unit, fontsize=12.5, color=INK)
        ax.set_ylim(0, max(values) * 1.18)
        ax.tick_params(labelsize=10.5, colors=INK)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.grid(axis="y", color="#dddddd", lw=0.6, zorder=0)
    fig.suptitle("IRVE-3 comparison (not a validation verdict)", fontsize=15,
                 fontweight="bold", color=INK, y=0.99)
    fig.text(0.5, 0.015, CAVEAT, ha="center", va="bottom", fontsize=8.6,
             color="#555555", style="italic")
    fig.tight_layout(rect=(0, 0.13, 1, 0.92))
    _finish(fig, "fig_validation_parity.png")


if __name__ == "__main__":
    gate_summary()
    validation_parity()
