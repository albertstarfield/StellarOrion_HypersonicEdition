#!/usr/bin/env python3
"""Clean schematic of the five-species reacting air model used by the DSMC solver.

Species are exactly those modelled in this thesis: N2, O2, NO, N, O with
Variable Soft Sphere (VSS) collision physics. No fractional composition is
claimed: the figure lists the modelled species, not dry-air mole fractions.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

plt.rcParams["font.family"] = "Times New Roman"
HERE = os.path.dirname(os.path.abspath(__file__))
DPI = 200
INK = "#1d3557"
EDGE = "#264653"


def main():
    fig, ax = plt.subplots(figsize=(6.4, 3.0), dpi=DPI)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")

    ax.text(5.0, 4.55, "Five-species reacting air model (DSMC)", ha="center",
            va="center", fontsize=14, fontweight="bold", color=INK)

    species = ["N$_2$", "O$_2$", "NO", "N", "O"]
    notes = [
        "molecular N2",
        "molecular O2",
        "nitric oxide",
        "atomic nitrogen",
        "atomic oxygen",
    ]
    n = len(species)
    dx = 1.75
    x0 = 0.55
    for i, (sp, note) in enumerate(zip(species, notes)):
        x = x0 + i * dx
        patch = FancyBboxPatch((x, 1.75), 1.55, 1.55,
                               boxstyle="round,pad=0.04,rounding_size=0.08",
                               facecolor="#e9f2f3", edgecolor=EDGE, lw=1.4)
        ax.add_patch(patch)
        ax.text(x + 0.775, 2.75, sp, ha="center", va="center",
                fontsize=16, fontweight="bold", color=INK)
        ax.text(x + 0.775, 2.12, note, ha="center", va="center",
                fontsize=8.0, color="#333333")

    ax.text(5.0, 1.15, "Collisions modelled with Variable Soft Sphere (VSS)",
            ha="center", va="center", fontsize=10.5, color="#8a2d1d")
    ax.text(5.0, 0.62, "No fixed mole fractions are assumed: species emerge from the reacting-flow solution.",
            ha="center", va="center", fontsize=8.5, color="#555555", style="italic")

    out = os.path.join(HERE, "ch2_five_species_model.png")
    fig.savefig(out, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", out)


if __name__ == "__main__":
    main()
