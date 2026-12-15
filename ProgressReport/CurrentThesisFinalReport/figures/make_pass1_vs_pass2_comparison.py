#!/usr/bin/env python3
"""Dedicated Pass-1 vs Pass-2 comparison figure for Chapter 4.

Uses only existing step-2200 artifacts; no new simulation. The figure shows:
  - two thermal contours with a SHARED colour scale,
  - local per-cell heat flux on one axial meridian,
  - four screening metrics in NATIVE units (no hidden normalization),
  - four wake/expansion metrics in NATIVE units.

Pass-1 = Fay-Riddell elite1_seed42; Pass-2 = canonical 2200-step leg.
"""
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.collections import PolyCollection
import numpy as np

ROOT = Path("/Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition")
SCRIPTS = ROOT / "stellarorion_program_proc" / "scripts"
sys.path.insert(0, str(SCRIPTS))
sys.dont_write_bytecode = True
from generate_field_panels import cell_mask, load_grid_dump  # noqa: E402

RES = ROOT / "stellarorion_program_proc" / "results"
HERE = ROOT / "ProgressReport" / "CurrentThesisFinalReport" / "figures"
OUT = HERE / "pass1_vs_pass2_comparison.png"
P1 = RES / "seeded_ga_campaign" / "elite1_seed42"
P2 = RES / "seeded_ga_iteration2" / "payload_clean_20261209_c6_2200"
C1, C2 = "#457b9d", "#2a9d8f"
LAB = ("Pass-1", "Pass-2")


def thermal(ax, dump: Path, title: str, vmin: float, vmax: float) -> None:
    d = load_grid_dump(str(dump))
    mask = cell_mask(d)
    good = d["temp"][mask]
    verts = np.stack([
        np.stack([d["xlo"], d["ylo"]], axis=1),
        np.stack([d["xhi"], d["ylo"]], axis=1),
        np.stack([d["xhi"], d["yhi"]], axis=1),
        np.stack([d["xlo"], d["yhi"]], axis=1),
    ], axis=1)
    pc = PolyCollection(verts, facecolors="#eeeeee", edgecolors="none")
    ax.add_collection(pc)
    hot = PolyCollection(verts[mask], facecolors=plt.cm.inferno(
        (d["temp"][mask] - vmin) / (vmax - vmin)), edgecolors="none")
    ax.add_collection(hot)
    ax.set_xlim(-0.3, 3.0); ax.set_ylim(0.0, 2.4)
    ax.set_title(title, fontsize=11)
    ax.set_xlabel("axial x [m]"); ax.set_ylabel("radial r [m]")
    ax.text(0.03, 2.25, f"{int(mask.sum())} sampled cells", fontsize=8,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.9))
    ax.set_aspect("auto")


def heat_series(vtu: Path):
    root = ET.parse(vtu).getroot(); piece = root.find(".//Piece")
    for da in piece.find("Points").findall("DataArray"):
        pts = np.array([float(v) for v in da.text.split()]).reshape(-1, 3); break
    for da in piece.find("CellData").findall("DataArray"):
        if da.get("Name") == "HeatFlux_Wm2":
            heat = np.array([float(v) for v in da.text.split()]); break
    conn = off = None
    for da in piece.find("Cells").findall("DataArray"):
        if da.get("Name") == "connectivity":
            conn = np.array([int(v) for v in da.text.split()])
        if da.get("Name") == "offsets":
            off = np.array([int(v) for v in da.text.split()])
    xs, angs, qs = [], [], []
    prev = 0
    for ci, end in enumerate(off):
        idx = conn[prev:end]; prev = end; c = pts[idx].mean(axis=0)
        xs.append(float(c[0])); angs.append(float(np.arctan2(c[2], c[1]) % (2 * np.pi)))
        qs.append(float(heat[ci]) / 1e4)
    xs = np.array(xs); angs = np.array(angs); qs = np.array(qs)
    a0 = angs[int(np.argmax(qs))]
    mask = np.abs(((angs - a0 + np.pi) % (2 * np.pi)) - np.pi) < 1e-3
    o = np.argsort(xs[mask])
    return xs[mask][o], qs[mask][o]


def mini_bar(ax, title: str, values, unit: str) -> None:
    x = np.arange(2)
    bars = ax.bar(x, values, color=[C1, C2], width=0.55)
    for b, v in zip(bars, values):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height(),
                f"{v:.4g}", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(x); ax.set_xticklabels(LAB, fontsize=8)
    ax.set_title(title, fontsize=9.5)
    ax.set_ylabel(unit, fontsize=8)
    ax.set_ylim(0, max(values) * 1.25)
    ax.grid(axis="y", alpha=0.3)


def main() -> int:
    d1 = load_grid_dump(str(P1 / "grid_final.out")); m1 = cell_mask(d1)
    d2 = load_grid_dump(str(P2 / "grid_final.out")); m2 = cell_mask(d2)
    lo = min(float(d1["temp"][m1].min()), float(d2["temp"][m2].min()))
    hi = max(float(d1["temp"][m1].max()), float(d2["temp"][m2].max()))
    cmap = plt.cm.ScalarMappable(cmap="inferno",
                                 norm=plt.Normalize(vmin=lo, vmax=hi))

    fig = plt.figure(figsize=(15.5, 11.5), dpi=200)
    gs = fig.add_gridspec(4, 4, height_ratios=[1.15, 0.95, 0.85, 0.85],
                          hspace=0.62, wspace=0.38)
    ax = fig.add_subplot(gs[0, 0:2]); thermal(ax, P1 / "grid_final.out",
        "(a) Pass-1 temperature, step 2200", lo, hi)
    ax = fig.add_subplot(gs[0, 2:4]); thermal(ax, P2 / "grid_final.out",
        "(b) Pass-2 temperature, step 2200", lo, hi)
    cb = fig.colorbar(cmap, ax=[fig.axes[0], fig.axes[1]],
                      fraction=0.025, pad=0.02)
    cb.set_label("gas temperature [K]")

    ax = fig.add_subplot(gs[1, 0:3])
    x1, q1 = heat_series(P1 / "paraview/surf_2200.vtu")
    x2, q2 = heat_series(P2 / "paraview/surf_2200.vtu")
    ax.plot(x1, q1, "-o", ms=3.2, lw=1.5, color=C1,
            label=f"Pass-1 (peak {q1.max():.1f})")
    ax.plot(x2, q2, "-s", ms=3.2, lw=1.5, color=C2,
            label=f"Pass-2 (peak {q2.max():.1f})")
    ax.set_xlabel("axial x [m]"); ax.set_ylabel("heat flux [W/cm$^2$]")
    ax.set_title("(c) Local surface heat flux, one azimuthal meridian", fontsize=10.5)
    ax.grid(alpha=0.3)  # colour key is in the definitions panel

    ax = fig.add_subplot(gs[1, 3]); ax.axis("off")
    ax.text(0.0, 0.98,
            "Definitions\n"
            "Blue = Pass-1; teal = Pass-2\n"
            "Panel (c): local per-cell values,\n"
            "not integrated heat load.\n"
            "Pass-1: Fay-Riddell elite seed 42\n"
            "Pass-2: canonical 2200-step leg\n\n"
            "Both at step 2200. Different conditions\n"
            "and objectives: not a like-for-like\n"
            "performance comparison.\n\n"
            "Panels (e) and (f) use the operator-\n"
            "selected PHYSICAL body radius.",
            transform=ax.transAxes, va="top", fontsize=8.5,
            bbox=dict(facecolor="#f8fbff", edgecolor="#bbbbbb"))

    specs = [
        ("(e1) objective cost", [4.9614, 41.0456], "dimensionless"),
        (r"(e2) $Q_{FR}$", [212.02, 164.231], "J/cm$^2$"),
        (r"(e3) $C_d$ analytic", [1.5313, 1.6188], "dimensionless"),
        (r"(e4) $\dot q_{FR}$ corr.", [13.8313, 12.0914], "W/cm$^2$"),
    ]
    for j, (title, vals, unit) in enumerate(specs):
        mini_bar(fig.add_subplot(gs[2, j]), title, vals, unit)

    wake = [
        (r"(f1) $\nu_{tot}$ expansion", [56.57, 56.57], "deg"),
        (r"(f2) reattachment $r_{re}$", [0.0886, 0.1285], "m"),
        ("(f3) payload touch", [67.78, 53.26], "%"),
        (r"(f4) $C_{PM}$ physical", [0.4594, 0.2836], "dimensionless"),
    ]
    for j, (title, vals, unit) in enumerate(wake):
        mini_bar(fig.add_subplot(gs[3, j]), title, vals, unit)

    fig.suptitle("Pass-1 vs Pass-2: step-2200 artifacts and screening metrics",
                 fontsize=14, weight="bold")
    fig.text(0.5, 0.012,
             "FR $\\dot q_{FR}$ in (e4) is not the DSMC local peak in (c). "
             "Canonical Pass-2 keeps C_PM=0 under GA-driver X1; physical C_PM=0.2836 is post hoc.",
             ha="center", fontsize=8, color="#8A2B2B")
    fig.tight_layout(rect=(0, 0.035, 1, 0.95))
    fig.savefig(OUT, dpi=200, facecolor="white", bbox_inches="tight")
    plt.close(fig)
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
