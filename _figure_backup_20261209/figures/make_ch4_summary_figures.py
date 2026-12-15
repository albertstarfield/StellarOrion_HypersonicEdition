#!/usr/bin/env python3
"""Regenerate the two Chapter 4 summary figures (operator request 2026-12-03:
less narration, more graphics/tables).

fig_gate_summary.png
    Bar chart of the four integrated heat-load numbers already stated in the
    text: analytic Fay--Riddell screening 212.02 J/cm^2, gate target
    165.716 J/cm^2, measured DSMC 117.526 J/cm^2 (accepted, 29.08 % below
    target), IRVE-3 flight reconstruction 195.058 J/cm^2.  Sources:
    results/seeded_ga_campaign/campaign.json and chapter_04_gate.tex.

fig_validation_parity.png
    Grouped bar chart of the two like-for-like quantities of Table 4.14
    (tab:validation): peak heat flux and total heat load for IRVE-3 flight,
    the MDAO (Fay--Riddell) reference, and this work's Sutton--Graves
    single-point value.  The flight/MDAO entries are trajectory-integrated
    peaks; the StellarOrion flux entry is a correlation evaluated at the
    run condition -- the chart carries that caveat as an annotation, matching
    the table footnote.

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

CAVEAT = ("Flux entries are not like-for-like: flight and MDAO are trajectory-"
          "integrated peaks, StellarOrion is a Sutton--Graves correlation at "
          "the run condition.")


def _finish(fig, name):
    fig.savefig(os.path.join(HERE, name), dpi=DPI, bbox_inches="tight",
                facecolor="white")
    plt.close(fig)
    print("wrote", name)


def gate_summary():
    """Integrated heat loads: analytic, gate, DSMC, flight."""
    labels = ["Analytic FR\nscreening", "Gate target",
              "Measured DSMC\n(elite seed 42)", "IRVE-3 flight\nreconstruction"]
    values = [212.02, 165.716, 117.526, 195.058]
    colors = ["#e9c46a", "#457b9d", "#2a9d8f", "#e76f51"]
    fig, ax = plt.subplots(figsize=(7.2, 4.4), dpi=DPI)
    bars = ax.bar(labels, values, color=colors, edgecolor=EDGE, lw=1.2,
                  width=0.62)
    for b, v in zip(bars, values):
        ax.text(b.get_x() + b.get_width() / 2, v + 4, f"{v:.3f}",
                ha="center", va="bottom", fontsize=12, color=INK)
    # accepted-DSMC annotation
    ax.annotate("accepted:\n29.08 % below target",
                xy=(2, 117.526), xytext=(2.45, 78),
                fontsize=10.5, color="#1b7f5a", ha="left",
                arrowprops=dict(arrowstyle="->", color="#1b7f5a", lw=1.2))
    ax.set_ylabel("Integrated heat load  (J/cm$^2$)", fontsize=13,
                  color=INK)
    ax.set_ylim(0, 245)
    ax.tick_params(labelsize=12, colors=INK)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_title("Heat-load gate summary", fontsize=15, fontweight="bold",
                 color=INK, pad=10)
    fig.tight_layout()
    _finish(fig, "fig_gate_summary.png")


def validation_parity():
    """Peak flux and heat load: flight vs MDAO vs this work (tab:validation)."""
    groups = ["Peak heat flux\n(W/cm$^2$)", "Total heat load\n(J/cm$^2$)"]
    flight = [14.36, 195.06]
    mdao = [13.83, 195.17]
    so = [15.36, 165.72]
    x = range(len(groups))
    w = 0.24
    fig, ax = plt.subplots(figsize=(7.2, 4.4), dpi=DPI)
    b1 = ax.bar([i - w for i in x], flight, w, label="IRVE-3 flight",
                color="#e76f51", edgecolor=EDGE, lw=1.1)
    b2 = ax.bar(list(x), mdao, w, label="MDAO (Fay--Riddell)",
                color="#457b9d", edgecolor=EDGE, lw=1.1)
    b3 = ax.bar([i + w for i in x], so, w, label="This work (SG$^{\\dagger}$)",
                color="#e9c46a", edgecolor=EDGE, lw=1.1)
    for bars in (b1, b2, b3):
        for b in bars:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 3,
                    f"{b.get_height():.2f}", ha="center", va="bottom",
                    fontsize=10.5, color=INK)
    ax.set_xticks(list(x))
    ax.set_xticklabels(groups, fontsize=12.5, color=INK)
    ax.set_ylabel("Value", fontsize=13, color=INK)
    ax.set_ylim(0, 235)
    ax.tick_params(labelsize=11.5, colors=INK)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(fontsize=11, frameon=False, loc="upper left")
    ax.set_title("Validation parity against IRVE-3", fontsize=15,
                 fontweight="bold", color=INK, pad=10)
    ax.text(0.5, -0.30, CAVEAT, transform=ax.transAxes, ha="center",
            fontsize=9, color="#555555", style="italic", wrap=True)
    fig.tight_layout()
    _finish(fig, "fig_validation_parity.png")


if __name__ == "__main__":
    gate_summary()
    validation_parity()
