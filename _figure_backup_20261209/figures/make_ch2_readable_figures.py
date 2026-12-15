#!/usr/bin/env python3
"""Regenerate the five unreadable Chapter 2 schematic figures.

All five are illustrative schematics (no numeric claim).  The earlier versions
placed long strings inside narrow boxes on a single row, so labels overflowed
and descriptions overlapped.  Here every box uses wrapped text, the four-box
figures use a 2x2 grid, and all type is sized for the printed width.
"""
import os
import sys
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Arc, Ellipse

plt.rcParams['font.family'] = 'Times New Roman'
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import print_fit as pf

OUT = HERE
DPI = pf.DPI
INK = "#1d3557"
EDGE = "#264653"
ACCENT = "#e76f51"
NOTE = "Illustrative schematic; not to scale. No numeric result is claimed."


def canvas(title, w_in=7.2, h_in=5.0):
    fig, ax = plt.subplots(figsize=(w_in, h_in), dpi=DPI)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(title, fontsize=15, fontweight="bold", color=INK, pad=12)
    return fig, ax


def wrap(text, width):
    return "\n".join(textwrap.wrap(text, width=width))


def box(ax, x, y, w, h, label, text, fs=11):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.04,rounding_size=0.08",
        linewidth=1.4, edgecolor=EDGE, facecolor="#e9f2f3",
    ))
    ax.text(x + w / 2, y + h * 0.86, label, ha="center", va="center",
            fontsize=fs, fontweight="bold", color=INK)
    ax.text(x + w / 2, y + h * 0.42, wrap(text, 30), ha="center", va="center",
            fontsize=fs - 2.0, color="#222222", linespacing=1.2)


def grid4(ax, panels):
    """2x2 grid: (top-left, top-right, bottom-left, bottom-right)."""
    w, h = 4.3, 2.7
    for i, (label, text) in enumerate(panels):
        col, row = i % 2, i // 2
        x = 0.45 + col * 4.85
        y = 6.2 - row * 3.1
        box(ax, x, y, w, h, label, text)
    ax.annotate("", xy=(5.25, 7.55), xytext=(4.75, 7.55),
                arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=1.6))
    ax.annotate("", xy=(5.25, 4.45), xytext=(4.75, 4.45),
                arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=1.6))


def finish(fig, ax, name):
    ax.text(5.0, 0.55, NOTE, ha="center", va="center",
            fontsize=8.5, color="#555555", style="italic")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name), dpi=DPI, bbox_inches="tight",
                facecolor="white")
    plt.close(fig)
    print("wrote", name)


def aerothermodynamics():
    fig, ax = canvas("Hypersonic aerothermodynamics: shock layer and boundary layer", 7.6, 4.6)
    # Wall / TPS
    ax.add_patch(plt.Rectangle((0.7, 1.3), 8.6, 0.55, facecolor="#8d99ae", edgecolor=EDGE, lw=1.3))
    ax.text(5.0, 0.75, "Vehicle surface / thermal protection system", ha="center",
            fontsize=10.5, color=INK)
    # Hot shock layer
    ax.add_patch(Ellipse((1.9, 4.4), 3.0, 6.4, facecolor="#ffd6a5", edgecolor="none", alpha=0.85))
    ax.text(2.9, 6.2, "shock layer\n(high temperature)", ha="center", fontsize=10.5, color="#7f3f00")
    # Bow shock arc
    ax.add_patch(Arc((1.9, 4.4), 3.6, 7.0, theta1=-88, theta2=88,
                     color="#d62828", lw=2.4))
    ax.text(4.0, 8.5, "detached bow shock", color="#d62828", fontsize=11, ha="left")
    # Boundary layer edge
    ax.plot([0.7, 9.3], [2.2, 1.95], ls="--", lw=1.8, color="#0077b6")
    ax.text(7.2, 2.75, "boundary-layer edge", color="#0077b6", fontsize=10.5)
    ax.text(7.2, 2.15, "boundary layer", color="#0077b6", fontsize=10.5)
    # Incoming flow and fluxes
    ax.annotate("", xy=(5.2, 1.6), xytext=(5.2, 3.4),
                arrowprops=dict(arrowstyle="-|>", color="#d62828", lw=2.0))
    ax.text(5.45, 2.6, "$q_c$ convective", color="#d62828", fontsize=10.5)
    ax.annotate("", xy=(3.9, 1.6), xytext=(3.9, 3.4),
                arrowprops=dict(arrowstyle="-|>", color="#6a4c93", lw=2.0))
    ax.text(2.2, 2.6, "$q_R$ radiative", color="#6a4c93", fontsize=10.5)
    ax.annotate("", xy=(0.9, 6.0), xytext=(-0.05, 6.0),
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6),
                annotation_clip=False)
    ax.text(0.55, 6.45, "freestream", fontsize=10.5, color=INK)
    finish(fig, ax, "fig_aerothermodynamics_fixed.png")


def aero_heating():
    fig, ax = canvas("Path from freestream kinetic energy to surface heating", 7.4, 5.4)
    grid4(ax, [
        ("1  Freestream", "Kinetic energy of the incoming flow scales with half the density times velocity squared. At hypersonic speed this reservoir is very large."),
        ("2  Shock layer", "The bow shock decelerates the flow. Kinetic energy is converted into internal energy, raising static temperature sharply."),
        ("3  Boundary layer", "Hot gas conducts and diffuses to the wall. Recovery temperature and enthalpy set the convective flux."),
        ("4  Surface", "The TPS receives convective and radiative flux; ablation and re-radiation set the net heat load."),
    ])
    finish(fig, ax, "ch2_aero_heating.png")


def standoff():
    fig, ax = canvas("Shock standoff at a blunt nose", 7.4, 5.4)
    grid4(ax, [
        ("1  Blunt nose", "A large nose radius pushes the bow shock away from the body, thickening the shock layer."),
        ("2  Detached shock", "The shock stands off from the nose; the hot gas behind it is no longer in direct contact with the wall."),
        ("3  Scaling", "Stagnation-point heating scales as velocity cubed over the square root of nose radius: a larger nose lowers peak flux."),
        ("4  Limit", "The trade is drag and packing volume. A blunt body decelerates high but pays in wave drag."),
    ])
    finish(fig, ax, "ch2_standoff.png")


def sbli():
    fig, ax = canvas("Shock-wave / boundary-layer interaction on a scalloped wall", 7.8, 5.0)
    # Wall with a trough
    xs = [0.7, 2.6, 3.2, 4.0, 4.8, 5.4, 9.3]
    ys = [1.8, 1.8, 1.25, 1.05, 1.25, 1.8, 1.8]
    ax.plot(xs, ys, color=EDGE, lw=3.0)
    ax.text(5.0, 0.75, "scalloped wall: crest - valley - crest", ha="center", fontsize=10.5, color=INK)
    # Boundary layer edge
    ax.plot([0.7, 3.0, 4.0, 5.0, 9.3], [2.6, 2.6, 2.15, 2.6, 2.6],
            ls="--", lw=1.8, color="#0077b6")
    ax.text(7.0, 2.85, "boundary-layer edge", color="#0077b6", fontsize=10)
    # Incident shock
    ax.plot([1.2, 3.6], [7.6, 2.5], color="#d62828", lw=2.2)
    ax.text(1.15, 7.9, "incident shock", color="#d62828", fontsize=10.5)
    # Reflected shock
    ax.plot([3.6, 6.4], [2.5, 6.6], color="#d62828", lw=2.2)
    ax.text(6.2, 6.75, "reflected shock", color="#d62828", fontsize=10.5)
    # Separation bubble
    ax.add_patch(Ellipse((3.75, 1.75), 2.1, 1.0, facecolor="#ffd6a5",
                         edgecolor="#e07a00", lw=1.5, alpha=0.85))
    ax.text(3.75, 1.72, "separation bubble", ha="center", fontsize=9.5, color="#7f3f00")
    ax.annotate("", xy=(3.0, 2.3), xytext=(4.5, 2.3),
                arrowprops=dict(arrowstyle="->", color="#e07a00", lw=1.6))
    # Streamwise vortices
    for cx in (5.9, 6.6):
        ax.add_patch(Circle((cx, 2.15), 0.22, fill=False, edgecolor="#6a4c93", lw=1.5))
    ax.text(6.25, 2.55, "streamwise vortices", fontsize=9.5, color="#6a4c93")
    ax.text(5.0, 9.0, "Impinging shock separates the boundary layer in the trough;\nreattachment downstream raises local heating.",
            ha="center", fontsize=10.5, color=INK)
    finish(fig, ax, "fig_sbli_fixed.png")


def recirculation():
    fig, ax = canvas("Recirculation in a scalloped trough", 7.8, 5.4)
    ax.set_ylim(0.5, 6.3)  # content spans y~1.15-5.5; tighten to remove empty band
    # Two toroid crests with a valley
    ax.add_patch(Circle((3.0, 2.2), 1.35, facecolor="#e9f2f3", edgecolor=EDGE, lw=2.0))
    ax.add_patch(Circle((7.0, 2.2), 1.35, facecolor="#e9f2f3", edgecolor=EDGE, lw=2.0))
    ax.text(3.0, 2.2, "$T_n$", ha="center", va="center", fontsize=13, color=INK)
    ax.text(7.0, 2.2, "$T_{n+1}$", ha="center", va="center", fontsize=13, color=INK)
    # Valley floor
    ax.plot([3.9, 6.1], [1.15, 1.15], color=EDGE, lw=2.5)
    # Shear layer bridging the trough
    ax.plot([3.5, 6.5], [3.05, 3.05], ls="--", lw=2.0, color="#0077b6")
    ax.text(5.0, 3.35, "shear layer bridging the valley mouth", ha="center", fontsize=10, color="#0077b6")
    # Primary vortex
    ax.add_patch(Circle((5.0, 2.05), 0.62, fill=False, edgecolor=ACCENT, lw=2.2))
    ax.annotate("", xy=(4.72, 2.05), xytext=(5.28, 2.05),
                arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=1.6))
    ax.text(5.0, 2.05, "primary\nvortex", ha="center", va="center", fontsize=9, color=ACCENT)
    # Corner eddy
    ax.add_patch(Circle((6.05, 1.45), 0.26, fill=False, edgecolor="#6a4c93", lw=1.6))
    ax.text(6.45, 1.3, "corner eddy", fontsize=9, color="#6a4c93")
    # Freestream direction
    ax.annotate("", xy=(2.4, 4.6), xytext=(0.7, 4.6),
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.8))
    ax.text(0.7, 4.9, "freestream", fontsize=10.5, color=INK)
    ax.text(5.0, 5.5, "Separated flow recirculates inside the trough. The valley is shielded from the hottest flow;\npeak heating occurs at the downstream crest where the shear layer reattaches.",
            ha="center", fontsize=10.5, color=INK)
    finish(fig, ax, "fig_recirculation_fixed.png")


if __name__ == "__main__":
    aerothermodynamics()
    aero_heating()
    standoff()
    sbli()
    recirculation()
