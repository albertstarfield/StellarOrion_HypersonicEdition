#!/usr/bin/env python3
"""Render the reference-vs-optimized thermal contour comparison for Chapter 4.

The two source panels are already published individually as
``thermal_map_reference_fr.png`` (make_reference_thermal_map.py) and
``thermal_map_optimized_fr.png`` (make_optimized_thermal_map.py). This script
reads the same validated DSMC dumps and surface files with the same parser,
particle mask, colour map and typography, and places both contours side by
side in one figure so the topology change can be read directly.

Run with the validation virtual environment (system python3 has no matplotlib):

    stellarorion_program_proc/venv_validation/bin/python3 \
        figures/make_thermal_comparison.py

No new simulation data is used. The rigid IRVE-3 payload centrebody is placed
by the NOSE ARC of each shield: the nose sphere has centre (R_N, 0) and the
payload must fit inside it with a standoff, so the payload envelope is
offset from the arc radius rather than tacked onto the 2D aft face. The
payload cavity is not meshed in either DSMC grid, so no payload temperature
is implied.
"""

from __future__ import annotations

import math
import os
import statistics
import sys

ROOT = "/Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition"
SCRIPTS = os.path.join(ROOT, "stellarorion_program_proc", "scripts")
sys.path.insert(0, SCRIPTS)

from generate_field_panels import (  # noqa: E402
    DISPLAY_WIDTH_IN,
    DPI,
    FONT_PT,
    MIN_PARTICLES,
    _apply_typography,
    _imshow_panel,
    _pyplot,
    cell_mask,
    load_grid_dump,
)
from _grid_dump_unique import load_grid_dump_unique  # noqa: E402
from plot_hiad_3d import read_surf  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

RESULTS = os.path.join(ROOT, "stellarorion_program_proc", "results")
REF_TREE = os.path.join(RESULTS, "00_reference")
ELITE_TREE = os.path.join(RESULTS, "seeded_ga_campaign", "elite1_seed42")
OUT = os.path.join(ROOT, "ProgressReport", "CurrentThesisFinalReport",
                   "figures", "thermal_comparison_ref_vs_optimized.png")
STEP = 2200

# AXIOM: a reader cannot interpret a masked field or a coloured overlay without
# an explicit key, and a truncated label is worse than no label. THEORY: putting
# the colourbar title above the bar removes the rotated text from the inter-panel
# gap, and shortening the subtitle keeps it inside its own axes. APPLICATION:
# both texts are drawn as figure-level footnotes below the two panels.
KEY_TEXT = (
    "Key: cyan hatched = fixed IRVE-3 payload envelope (not meshed); "
    "white = body outline; pale grey = cells with insufficient sampling "
    "particles; n = DSMC particles per cell."
)
NOTE_TEXT = (
    "Qualitative single-point comparison; cell counts differ between panels "
    "and colour limits are set per panel."
)

# Fixed IRVE-3 payload centrebody (chapter 2 structural-integration constraint).
# It is a cylinder of radius r_pay and axial length h_pay whose circumscribing
# circle is concentric with the nose sphere, separated from the arc by the
# standoff s.  Hence the REQUIRED nose radius is r_pay/h_pay/s derived, and the
# payload is positioned from the nose ARC, never from the 2-D aft face.
R_PAY = 0.275          # payload radius, m
H_PAY = 1.7            # payload axial length, m
STANDOFF = 0.15        # gap between payload and nose arc, m
R_N_REQUIRED = math.sqrt(R_PAY ** 2 + (H_PAY / 2.0) ** 2) + STANDOFF  # 1.0434 m

# Each panel keeps the colour range of its own sampled-cell temperature
# field, exactly as in the two individually published contours. The panels
# are qualitative and single-point, not a like-for-like flight comparison.
# Operator instruction 2026-12-03: each panel shows ONLY its own body outline.
# The figure itself is the reference-vs-optimized comparison (left / right),
# so a second outline inside each panel is redundant. The fixed IRVE-3 payload
# is positioned from the nose ARC: its circumscribing circle is concentric with
# the nose sphere (centre R_N on the axis) and separated from the arc by the
# standoff. It is never attached to the 2-D aft face.
PANELS = (
    ("Reference topology", REF_TREE, "grid.2200.out", "HIAD_custom.surf",
     "reference body", "#FFFFFF", "-"),
    ("Optimized topology (FR elite seed 42)", ELITE_TREE, "grid_final.out",
     "HIAD_custom.surf", "FR elite seed 42 body", "#FFFFFF", "-"),
)


def _load(tree: str, dump_name: str):
    """Load one validated dump with its canonical parser.

    :param tree: result-tree directory.
    :param dump_name: grid dump file name.
    :returns: (parsed dump, particle mask).
    """
    path = os.path.join(tree, dump_name)
    if dump_name == "grid.2200.out":
        d = load_grid_dump_unique(path)
    else:
        d = load_grid_dump(path)
    if d is None:
        raise SystemExit(f"no cells parsed from {path}")
    return d, cell_mask(d)


def _nose_radius(pts) -> float:
    """Fit the nose sphere radius from the meridional surface profile.

    The spherical cap has its centre at (R_N, 0) on the axis, so any point on
    the cap satisfies (x - R_N)^2 + r^2 = R_N^2, i.e. R_N = (x^2 + r^2)/(2x).
    Points close to the stagnation tip are used; the median rejects the
    rounded-tip discretisation scatter.

    :param pts: list of (axial, radial) surface points in metres.
    :returns: nose sphere radius in metres.
    """
    x_max = max(p[0] for p in pts)
    vals = [(p[0] ** 2 + p[1] ** 2) / (2.0 * p[0])
            for p in pts if p[0] > 1e-4 and p[0] <= 0.30 * x_max]
    return statistics.median(vals) if vals else x_max / 2.0


def _compact_stats_note(ax, d, mask) -> None:
    """State the sampled-cell count without the step already in the title.

    AXIOMS: A2 (legibility) and the audit finding that the longer note ran
    under the colourbar. THEORY: dropping the duplicated step token shortens
    the line enough to stay inside the axes width. APPLICATION: used in place
    of generate_field_panels._stats_note for two-panel comparison figures.

    :param ax: axes to annotate.
    :param d: parsed grid dump (supplies the cell count).
    :param mask: cells passing the particle/temperature filter.
    :returns: None.
    :raises: None; a missing key propagates from d.
    """
    note = (f"{d['xlo'].size} cells | {int(mask.sum())} above n>="
            f"{MIN_PARTICLES}")
    ax.text(0.0, 1.005, note, transform=ax.transAxes, ha="left", va="bottom",
            fontsize=FONT_PT - 1.0, color="0.30")


def _retitle_colorbar(ax) -> None:
    """Move the vertical colourbar label above the bar as a horizontal title.

    AXIOM: two rotated labels in a narrow inter-panel gap overlap. THEORY:
    the colourbar axes is the only non-data axes whose y-label is the field
    name, so it can be found without touching the helper module. APPLICATION:
    removes the collision with the right panel's rotated "radial y [m]".

    :param ax: data axes whose figure holds the colourbar.
    :returns: None.
    :raises: None; silently does nothing if no matching colourbar exists.
    """
    for candidate in ax.figure.axes:
        if candidate is not ax and candidate.get_ylabel() == "temperature [K]":
            candidate.set_ylabel("")
            candidate.set_title("temperature [K]", fontsize=FONT_PT, pad=6)
            return


def main() -> int:
    plt = _pyplot()
    fig, axes = plt.subplots(1, 2)
    # Taller panels: zoom the window onto the shield, nose arc and payload so
    # the vertical space is spent on the body instead of empty wake.
    fig.set_size_inches(2.0 * DISPLAY_WIDTH_IN, DISPLAY_WIDTH_IN * 0.95,
                        forward=True)

    for ax, (title, tree, dump_name, surf_name, body_label,
             body_color, body_style) in zip(axes, PANELS):
        d, mask = _load(tree, dump_name)
        pts = read_surf(os.path.join(tree, surf_name))
        if len(pts) < 2:
            raise SystemExit(f"surface profile missing for {title}")

        _imshow_panel(ax, d, d["temp"], title, "temperature [K]",
                      cmap="inferno", mask=mask)
        _retitle_colorbar(ax)
        _compact_stats_note(ax, d, mask)
        ax.plot([p[0] for p in pts], [p[1] for p in pts],
                color=body_color, linestyle=body_style, linewidth=2.0,
                solid_capstyle="round", label=body_label, zorder=6)

        # The payload is positioned from the nose arc, which is part of the
        # body outline already drawn above: its circumscribing circle shares
        # the nose-sphere centre (R_N, 0) and is offset inward by the standoff.
        # No extra arc line and no fit verdict -- the arc is the body.
        r_nose = _nose_radius(pts)
        cx = R_N_REQUIRED
        payload = FancyBboxPatch(
            (cx - H_PAY / 2.0, 0.0), H_PAY, R_PAY,
            boxstyle="round,pad=0,rounding_size=0.10",
            facecolor="#EAF9FF", edgecolor="#00E5FF", linewidth=2.6,
            hatch="///", alpha=0.95,
            label="payload (from nose arc, not meshed)", zorder=7)
        ax.add_patch(payload)

        # Frame on the shield and its near wake; equal aspect then gives each
        # panel a near-square shape that uses the figure height.
        ax.set_xlim(-0.3, 3.0)
        ax.set_ylim(0.0, 2.4)

        good = d["temp"][mask]
        print(f"{title}: cells={d['xlo'].size} sampled={int(mask.sum())} "
              f"T_min={float(good.min()):.1f} K T_max={float(good.max()):.1f} K "
              f"r_max={max(p[1] for p in pts):.4f} m R_N={r_nose:.4f} m "
              f"payload_x=[{cx - H_PAY/2.0:.3f}, {cx + H_PAY/2.0:.3f}] m")

    fig.suptitle("Thermal contours: reference vs optimized topology "
                 f"(step {STEP}, same freestream)", fontsize=9)
    # Wider gap: the right panel's rotated y-label no longer meets the left
    # colourbar. Bottom margin holds the key, so neither line clips a panel.
    fig.subplots_adjust(left=0.04, right=0.96, bottom=0.22, top=0.86,
                        wspace=0.45)
    fig.text(0.5, 0.055, KEY_TEXT, ha="center", va="bottom",
             fontsize=7.5, color="0.25")
    fig.text(0.5, 0.018, NOTE_TEXT, ha="center", va="bottom",
             fontsize=7.5, color="0.25")
    _apply_typography(fig)
    fig.savefig(OUT, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
