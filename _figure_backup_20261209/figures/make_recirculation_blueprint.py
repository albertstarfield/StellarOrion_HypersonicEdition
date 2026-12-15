#!/usr/bin/env python3
"""Engineering-blueprint style schematic of flow recirculation in a HIAD toroid valley.

Self-designed diagram (no external image, no numeric claim). Uses Times New Roman.
Writes figures/fig_recirculation_fixed.png (same filename used by Chapter 2).
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Arc
import print_fit as pf

plt.rcParams["font.family"] = "Times New Roman"
plt.rcParams["font.size"] = 11

HERE = os.path.dirname(os.path.abspath(__file__))

BG = "#0d2b45"        # blueprint blue
GRID = "#2e5573"      # faint grid
INK = "#e8f1f8"       # white linework
ACCENT = "#7fd4ff"    # cyan highlights
WARM = "#ffb454"      # warm flow / vortex
NOTE = "SELF-DESIGNED SCHEMATIC - NOT TO SCALE - NO NUMERIC CLAIM"


def build():
    fig, ax = plt.subplots(figsize=(8.6, 5.4), dpi=330)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7.4)
    ax.set_aspect("equal")
    ax.axis("off")

    # blueprint grid
    for x in np.arange(0, 12.01, 0.5):
        ax.axvline(x, color=GRID, lw=0.35, zorder=0)
    for y in np.arange(0, 7.41, 0.5):
        ax.axhline(y, color=GRID, lw=0.35, zorder=0)
    for x in np.arange(0, 12.01, 1.0):
        ax.axvline(x, color=GRID, lw=0.7, zorder=0)
    for y in np.arange(0, 7.41, 1.0):
        ax.axhline(y, color=GRID, lw=0.7, zorder=0)
    # border frame
    ax.plot([0.25, 11.75, 11.75, 0.25, 0.25], [0.3, 0.3, 7.1, 7.1, 0.3],
            color=INK, lw=1.2, zorder=1)

    # title
    ax.text(6.0, 6.75, "FLOW RECIRCULATION IN A HIAD TOROID VALLEY",
            ha="center", va="center", fontsize=14, fontweight="bold", color=INK)
    ax.text(6.0, 6.38, "cross-section: crest - trough - crest (axisymmetric meridional slice)",
            ha="center", va="center", fontsize=9.5, color=ACCENT, style="italic")

    # toroid crests (two circles) forming a valley between them
    cy = 2.55
    r = 1.35
    for cx in (3.0, 9.0):
        ax.add_patch(Circle((cx, cy), r, facecolor="none", edgecolor=INK, lw=2.0, zorder=3))
        ax.add_patch(Circle((cx, cy), r * 0.62, facecolor="none",
                            edgecolor=GRID, lw=0.8, zorder=3))
    ax.text(3.0, cy + 0.6, "T_n", ha="center", va="center", fontsize=11, color=INK, zorder=5)
    ax.text(9.0, cy + 0.6, "T_n+1", ha="center", va="center", fontsize=11, color=INK, zorder=5)

    # valley floor (line joining the lower inner edges of the two toroids)
    ax.plot([3.9, 8.1], [1.32, 1.32], color=INK, lw=2.2, zorder=3)
    # shear layer bridging the valley mouth (dashed)
    ax.plot([3.75, 8.25], [3.55, 3.35], color=WARM, lw=2.0,
            ls=(0, (6, 4)), zorder=4)
    ax.annotate("shear layer (bridges valley mouth)", xy=(5.4, 3.47), xytext=(4.0, 4.35),
                fontsize=9.5, color=WARM, ha="left",
                arrowprops=dict(arrowstyle="->", color=WARM, lw=1.1))

    # primary recirculation vortex (clockwise)
    ax.add_patch(Arc((6.0, 2.35), 2.6, 1.9, theta1=20, theta2=350,
                     color=WARM, lw=1.8, zorder=4))
    ax.annotate("", xy=(6.9, 2.95), xytext=(6.55, 3.1),
                arrowprops=dict(arrowstyle="-|>", color=WARM, lw=1.6))
    ax.text(6.0, 1.72, "primary vortex (clockwise)", ha="center", fontsize=9.5, color=WARM)

    # smaller counter-rotating corner eddy near downstream crest
    ax.add_patch(Arc((8.25, 1.75), 1.0, 0.8, theta1=200, theta2=540,
                     color=ACCENT, lw=1.6, zorder=4))
    ax.text(9.15, 2.05, "corner eddy", ha="left", fontsize=9, color=ACCENT)

    # reattachment point marker
    ax.plot(8.1, 1.32, marker="o", color=ACCENT, ms=7, zorder=5)
    ax.annotate("reattachment", xy=(8.1, 1.32), xytext=(8.7, 0.85),
                fontsize=9, color=ACCENT,
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.0))

    # freestream flow arrow (left to right)
    ax.add_patch(FancyArrowPatch((0.7, 4.55), (4.2, 4.55), arrowstyle="-|>",
                                 mutation_scale=16, lw=1.8, color=INK))
    ax.text(2.4, 4.78, "freestream flow", ha="center", fontsize=10, color=INK)

    # low-pressure / hot-spot note at crest
    ax.annotate("crest heating (small local radius)", xy=(3.0, 3.9), xytext=(0.7, 5.55),
                fontsize=9, color=WARM,
                arrowprops=dict(arrowstyle="->", color=WARM, lw=1.0))

    # title block (bottom-right, blueprint style)
    ax.plot([8.4, 11.75], [0.3, 0.3], color=INK, lw=1.0)
    ax.text(11.6, 0.55, "HIAD TOROID VALLEY / FLOW TOPOLOGY", ha="right",
            fontsize=8, color=GRID)
    ax.text(6.0, 0.5, NOTE, ha="center", fontsize=7.5, color=GRID, style="italic")

    fig.tight_layout(pad=0.4)
    out = os.path.join(HERE, "fig_recirculation_fixed.png")
    fig.savefig(out, dpi=330, facecolor=BG, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    print("wrote", out)


if __name__ == "__main__":
    build()
