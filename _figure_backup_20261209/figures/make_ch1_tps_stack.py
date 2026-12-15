#!/usr/bin/env python3
"""Clean schematic of the five-ply flexible TPS layup actually modelled in this work.

The layup is the Gen-2 IRVE-3 schedule used by the thermal chain:
two Nicalon SiC outer plies, two Pyrogel 3350 insulation plies and a
thin Kapton back face. Ply heights are drawn for legibility, not to scale.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

plt.rcParams["font.family"] = "Times New Roman"
HERE = os.path.dirname(os.path.abspath(__file__))
DPI = 200

# (name, thickness mm, role, display height, face colour)
PLIES = [
    ("Nicalon SiC", 0.506, "outer fabric", 0.72, "#c9c2b6"),
    ("Nicalon SiC", 0.506, "outer fabric", 0.72, "#c9c2b6"),
    ("Pyrogel 3350", 3.047, "insulation", 1.45, "#e8dcc2"),
    ("Pyrogel 3350", 3.047, "insulation", 1.45, "#e8dcc2"),
    ("Kapton", 0.025, "gas barrier / back face", 0.60, "#d9b65a"),
]


def main():
    fig, ax = plt.subplots(figsize=(9.6, 5.0), dpi=DPI)
    ax.set_xlim(-3.6, 14.5)
    ax.set_ylim(0.0, 6.6)
    ax.axis("off")

    ax.text(5.0, 6.30, "Five-ply flexible TPS layup modelled in this work",
            ha="center", va="center", fontsize=15, fontweight="bold", color="#1d3557")

    # stack bands from the top down
    top = 5.55
    centres = []
    for name, thick, role, height, colour in PLIES:
        bottom = top - height
        ax.add_patch(Rectangle((0, bottom), 10, height,
                               facecolor=colour, edgecolor="#222222", lw=1.4))
        cy = (top + bottom) / 2
        ax.text(5.0, cy + 0.12, name, ha="center", va="center",
                fontsize=11.5, fontweight="bold", color="#111111")
        ax.text(5.0, cy - 0.16, f"{thick:.3f} mm  -  {role}",
                ha="center", va="center", fontsize=9, color="#333333")
        centres.append(cy)
        top = bottom

    # hot/cold face callouts
    ax.annotate("hot face\n$\\epsilon=0.80$ radiative eq.",
                xy=(0, centres[0]), xytext=(-3.35, centres[0]),
                ha="left", va="center", fontsize=8.5, color="#8a2d1d",
                arrowprops=dict(arrowstyle="->", color="#8a2d1d", lw=1.2))
    ax.annotate("cold face\n$T_{back}$ (1-D transient)",
                xy=(0, centres[-1]), xytext=(-3.35, centres[-1]),
                ha="left", va="center", fontsize=8.5, color="#1f4fa3",
                arrowprops=dict(arrowstyle="->", color="#1f4fa3", lw=1.2))

    # thermal chain note on the right
    ax.text(10.35, 4.05, "Convective load", fontsize=10, color="#1d3557", va="center")
    ax.text(10.35, 3.55, "$\\downarrow$ radiation + conduction", fontsize=9, color="#555555", va="center")
    ax.text(10.35, 2.55, "Series resistance\n$R=\\sum_i \\delta_i/k_i$", fontsize=9.5,
            color="#555555", va="center")

    ax.text(5.0, 0.25, "Not to scale: Kapton ply enlarged for legibility. "
            "Effective $\\delta_{TPS}=7.106\\,\\mathrm{mm}$ is used in the thermal model.",
            ha="center", va="center", fontsize=8.0, color="#555555", style="italic")

    out = os.path.join(HERE, "ch1_tps_five_ply_stack.png")
    fig.savefig(out, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", out)


if __name__ == "__main__":
    main()
