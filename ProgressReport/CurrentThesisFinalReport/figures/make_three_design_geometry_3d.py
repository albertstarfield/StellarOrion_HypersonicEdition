#!/usr/bin/env python3
"""Three-design 3D geometry comparison with the fixed spec payload.

Reference, Pass-1 and Pass-2 meridional profiles come from their own
HIAD_custom.surf records and are revolved with the shared renderer utility.
The same IRVE-3 payload (h=1.7 m, r=0.275 m, s=0.15 m) is overlaid on each
panel at the nose-arc placement. No new simulation is run.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
import numpy as np

ROOT = Path("/Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition")
SCRIPTS = ROOT / "stellarorion_program_proc" / "scripts"
sys.path.insert(0, str(SCRIPTS))
sys.dont_write_bytecode = True
from plot_hiad_3d import read_surf  # noqa: E402
from render_geometry_grid import revolve_profile  # noqa: E402

RES = ROOT / "stellarorion_program_proc" / "results"
HERE = ROOT / "ProgressReport" / "CurrentThesisFinalReport" / "figures"
OUT = HERE / "three_design_geometry_3d.png"

R_PAY, H_PAY, STANDOFF = 0.275, 1.7, 0.15
CX = math.sqrt(R_PAY ** 2 + (H_PAY / 2.0) ** 2) + STANDOFF
Z0, Z1 = CX - H_PAY / 2.0, CX + H_PAY / 2.0

DESIGNS = [
    ("Reference", RES / "00_reference" / "HIAD_custom.surf"),
    ("Pass-1 seed 42", RES / "seeded_ga_campaign" / "elite1_seed42" / "HIAD_custom.surf"),
    ("Pass-2 seed 42", RES / "seeded_ga_iteration2" / "payload_clean_20261209_c6_2200" / "HIAD_custom.surf"),
]


def payload_mesh():
    phi = np.linspace(0.0, 2.0 * np.pi, 48, endpoint=False)
    xx = np.array([Z0, Z1])[:, None] * np.ones((1, len(phi)))
    yy = R_PAY * np.cos(phi)[None, :] * np.ones((2, 1))
    zz = R_PAY * np.sin(phi)[None, :] * np.ones((2, 1))
    return xx, yy, zz


def draw(ax, name, surf):
    pts = read_surf(str(surf))
    if name.startswith("Pass-2"):
        pts = pts[:77]  # final four points are the coarse cavity box
    x = np.array([p[0] for p in pts]); r = np.array([p[1] for p in pts])
    X, Y, Z = revolve_profile(x, r)
    ax.plot_surface(X, Y, Z, facecolor="#457b9d", edgecolor="#1d3557",
                    linewidth=0.25, alpha=0.45, shade=True)
    px, py, pz = payload_mesh()
    ax.plot_surface(px, py, pz, facecolor="#00E5FF", edgecolor="#006B7D",
                    linewidth=0.5, alpha=1.0, shade=True)
    ax.set_title(name, fontsize=11)
    ax.set_xlabel("x [m]"); ax.set_ylabel("y [m]"); ax.set_zlabel("z [m]")
    ax.set_xlim(-0.2, 2.0); ax.set_ylim(-2.0, 2.0); ax.set_zlim(-2.0, 2.0)
    ax.set_xticks(np.arange(0.0, 2.01, 0.5))
    ax.set_yticks(np.arange(-2.0, 2.01, 1.0))
    ax.set_zticks(np.arange(-2.0, 2.01, 1.0))
    ax.tick_params(axis="both", labelsize=7, pad=1)
    ax.set_box_aspect((2.2, 4.0, 4.0))
    ax.view_init(elev=22, azim=-58)
    ax.grid(True, alpha=0.25)


def main() -> int:
    fig = plt.figure(figsize=(15.5, 5.6), dpi=200)
    for i, (name, surf) in enumerate(DESIGNS, 1):
        draw(fig.add_subplot(1, 3, i, projection="3d"), name, surf)
    fig.suptitle("Three-design geometry with the fixed IRVE-3 payload",
                 fontsize=13, weight="bold")
    fig.text(0.5, 0.035,
             "Blue: revolved shield from each HIAD_custom.surf; cyan: spec payload "
             "(h=1.7 m, r=0.275 m, s=0.15 m). Pass-2 coarse cavity is not the spec payload.",
             ha="center", fontsize=8.5, color="#333333")
    fig.subplots_adjust(left=0.02, right=0.98, top=0.88, bottom=0.14, wspace=0.12)
    fig.savefig(OUT, dpi=200, facecolor="white", bbox_inches="tight")
    plt.close(fig)
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
