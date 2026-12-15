#!/usr/bin/env python3
"""Three-design FRONT (axial) view with the fixed spec IRVE-3 payload.

PURPOSE
    Companion to figures/make_three_design_geometry_3d.py (Chapter 4,
    Figure 4.22).  That figure renders a 3D perspective (view_init elev=22,
    azim=-58); this one looks at the FRONT of the vehicle from an angle
    (view_init elev=15, azim=-25), i.e. a three-quarter front view: the nose
    and payload face are still presented to the reader, but the shield body
    recedes so its depth and the payload standoff are visible.  The same three
    designs are used: Reference, Pass-1 seed 42, Pass-2 seed 42.
    No new simulation is run; geometry is read from the same HIAD_custom.surf
    records with the same shared utilities and payload constants.

AXIOMS
    A1. A .surf record is the ground truth for a shield meridian: read_surf
        returns (Z_axial, R_radial) points, and revolving about the axial axis
        with revolve_profile gives (X, Y, Z) meshgrids.
    A2. The payload is fixed spec hardware (IRVE-3): h=1.7 m, r=0.275 m,
        standoff=0.15 m, placed on the nose arc (CX, Z0, Z1), identical in
        every panel.
    A3. For Pass-2 only pts[:77] belong to the shield meridian; the final
        four points are the coarse cavity box and are not the spec payload.

THEORIES
    T1. An angled front camera (elev=15, azim=-25) keeps the nose and payload
        face toward the reader while revealing shield depth; the silhouette
        is still dominated by the front cross-section of radius max(r).
    T2. Orthographic projection plus identical axis limits, box aspect and
        camera across all three panels makes the three radii directly
        comparable; no per-panel renormalisation is applied.  The common
        limit is derived from the data so nothing is clipped.
    T3. The payload cylinder spans x in [Z0, Z1] at radius R_PAY, so from the
        front it reads as a cyan disk with a visible standoff from the nose.

APPLICATIONS
    Chapter 4, Figure 4.22 companion: angled front view of the three designs.

CITATIONS
    [1] matplotlib 3.x -- Axes3D.view_init / set_proj_type / plot_surface
        (https://matplotlib.org/stable/api/_as_gen/mpl_toolkits.mplot3d.axes3d.Axes3D.html)
    [2] numpy -- mesh broadcasting for the revolution surface
        (https://numpy.org/doc/stable/user/basics.broadcasting.html)
    [3] Hunter, J.D. (2007) Computing in Science & Engineering 9(3):90-95 --
        the matplotlib plotting library.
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
OUT = HERE / "three_design_front_view.png"

R_PAY, H_PAY, STANDOFF = 0.275, 1.7, 0.15
CX = math.sqrt(R_PAY ** 2 + (H_PAY / 2.0) ** 2) + STANDOFF
Z0, Z1 = CX - H_PAY / 2.0, CX + H_PAY / 2.0

DESIGNS = [
    ("Reference", RES / "00_reference" / "HIAD_custom.surf"),
    ("Pass-1 seed 42", RES / "seeded_ga_campaign" / "elite1_seed42" / "HIAD_custom.surf"),
    ("Pass-2 seed 42", RES / "seeded_ga_iteration2" / "payload_clean_20261209_c6_2200" / "HIAD_custom.surf"),
]

# Common axial window: wide enough to contain every shield and the payload
# cylinder (x up to Z1 = 1.893 m); identical on all three panels.
X_MIN, X_MAX = -0.2, 2.1


def profile_points(name: str, surf: Path):
    """Return (x, r) meridian arrays for one design, applying the Pass-2 trim.

    A1/A3: read the .surf meridian; drop the Pass-2 coarse cavity box points.
    """
    pts = read_surf(str(surf))
    if name.startswith("Pass-2"):
        pts = pts[:77]  # final four points are the coarse cavity box
    x = np.array([p[0] for p in pts])
    r = np.array([p[1] for p in pts])
    return x, r


def payload_mesh():
    """Build the fixed spec payload side wall (axial x, radial y/z)."""
    phi = np.linspace(0.0, 2.0 * np.pi, 48, endpoint=False)
    xx = np.array([Z0, Z1])[:, None] * np.ones((1, len(phi)))
    yy = R_PAY * np.cos(phi)[None, :] * np.ones((2, 1))
    zz = R_PAY * np.sin(phi)[None, :] * np.ones((2, 1))
    return xx, yy, zz


def payload_front_cap():
    """Front-face disk of the payload at x = Z1, so it reads as a disk head-on."""
    ang = np.linspace(0.0, 2.0 * np.pi, 48)
    rho = np.linspace(0.0, R_PAY, 8)
    rr, aa = np.meshgrid(rho, ang)
    xx = np.full_like(rr, Z1)
    yy = rr * np.cos(aa)
    zz = rr * np.sin(aa)
    return xx, yy, zz


def common_radius_limit() -> float:
    """Largest shield radius across all designs, with a small display margin."""
    r_max = 0.0
    for name, surf in DESIGNS:
        _, r = profile_points(name, surf)
        r_max = max(r_max, float(np.max(r)))
    return r_max * 1.12


def draw(ax, name: str, surf: Path, lim: float) -> None:
    """Draw one head-on panel: revolved shield plus the spec payload disk."""
    x, r = profile_points(name, surf)
    X, Y, Z = revolve_profile(x, r)
    # Close the azimuthal seam: revolve_profile uses endpoint=False, so wrap
    # the first column onto the end to avoid a wedge at the exact front view.
    X = np.concatenate([X, X[:, :1]], axis=1)
    Y = np.concatenate([Y, Y[:, :1]], axis=1)
    Z = np.concatenate([Z, Z[:, :1]], axis=1)
    ax.plot_surface(X, Y, Z, facecolor="#457b9d", edgecolor="#1d3557",
                    linewidth=0.25, alpha=0.45, shade=True)
    px, py, pz = payload_mesh()
    ax.plot_surface(px, py, pz, facecolor="#00E5FF", edgecolor="#006B7D",
                    linewidth=0.5, alpha=1.0, shade=True)
    cx, cy, cz = payload_front_cap()
    ax.plot_surface(cx, cy, cz, facecolor="#00E5FF", edgecolor="#006B7D",
                    linewidth=0.0, alpha=1.0, shade=False)
    ax.set_title(name, fontsize=11)
    # The camera looks at the front from an angle; an axial x-label collides
    # with the right-hand tick at print size, so label only the radial axes.
    ax.set_xlabel(""); ax.set_ylabel("y [m]"); ax.set_zlabel("z [m]")
    ax.set_xlim(X_MIN, X_MAX)
    ax.set_ylim(-lim, lim)
    ax.set_zlim(-lim, lim)
    ticks = np.linspace(-lim, lim, 5)
    ax.set_yticks(ticks)
    ax.set_zticks(ticks)
    # No axial ticks: an angled front view reads radial extent, and an x tick
    # collided with the lower z-limit label at print size.
    ax.set_xticks([])
    ax.tick_params(axis="both", labelsize=7, pad=1)
    ax.set_box_aspect((X_MAX - X_MIN, 2.0 * lim, 2.0 * lim))
    ax.set_proj_type("ortho")
    ax.view_init(elev=15, azim=-25)
    ax.grid(True, alpha=0.25)


def main() -> int:
    lim = common_radius_limit()
    fig = plt.figure(figsize=(15.5, 5.6), dpi=200)
    for i, (name, surf) in enumerate(DESIGNS, 1):
        draw(fig.add_subplot(1, 3, i, projection="3d"), name, surf, lim)
    fig.suptitle("Three-design angled front view with the fixed IRVE-3 payload",
                 fontsize=13, weight="bold")
    fig.text(0.5, 0.035,
             "Blue: revolved shield; cyan: spec payload disk (r=0.275 m); "
             "viewed at the front from an angle; Pass-2 coarse cavity is not the spec payload.",
             ha="center", fontsize=8.5, color="#333333")
    fig.subplots_adjust(left=0.02, right=0.98, top=0.88, bottom=0.14, wspace=0.12)
    fig.savefig(OUT, dpi=200, facecolor="white", bbox_inches="tight")
    plt.close(fig)
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
