#!/usr/bin/env python3
"""Render the optimized-body thermal contour for Chapter 4.

Source: the completed Fay--Riddell elite (seed 42) DSMC leg at step 2200,
``results/seeded_ga_campaign/elite1_seed42/grid_final.out``.  Parsing, particle
masking, colour limits and typography are reused verbatim from the reference
generator so the two panels are directly comparable.  The elite surface
profile is overlaid from the same tree's ``HIAD_custom.surf`` so the shrunken
body is visible against the surrounding gas-temperature field.

AXIOMS / THEORIES / APPLICATIONS
  Shared readability contract, helper implementations and citations live in
  ``make_reference_thermal_map`` (same directory, imported below).  No value
  is recomputed here; only the outline provenance differs from the reference.

APPLICATIONS
    stellarorion_program_proc/venv_validation/bin/python3 \
        figures/make_optimized_thermal_map.py

CITATIONS
  [Citation: matplotlib 3.x - https://matplotlib.org/stable/api/patches_api.html]
"""

from __future__ import annotations

import os
import sys

from matplotlib.patches import Rectangle  # noqa: E402

ROOT = "/Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition"
SCRIPTS = os.path.join(ROOT, "stellarorion_program_proc", "scripts")
sys.path.insert(0, SCRIPTS)

from generate_field_panels import (  # noqa: E402
    DISPLAY_WIDTH_IN,
    DPI,
    _apply_typography,
    _imshow_panel,
    _pyplot,
    cell_mask,
    load_grid_dump,
)
from plot_hiad_3d import read_surf  # noqa: E402
from make_reference_thermal_map import (  # noqa: E402
    mask_key,
    overlay_clean_mask,
    stats_footer,
)

TREE = os.environ.get("SO_SPEC_TREE") or os.path.join(
    ROOT, "stellarorion_program_proc", "results", "seeded_ga_campaign", "elite1_seed42")
DUMP = os.path.join(TREE, "grid_final.out")
SURF = os.path.join(TREE, "HIAD_custom.surf")
REF_SURF = os.path.join(ROOT, "stellarorion_program_proc", "results",
                        "00_reference", "HIAD_custom.surf")
OUT = os.path.join(ROOT, "ProgressReport", "CurrentThesisFinalReport",
                   "figures", "thermal_map_optimized_fr.png")
if os.environ.get("SO_FIG_DIR"):
    OUT = os.path.join(os.environ["SO_FIG_DIR"], os.path.basename(OUT))
STEP = 2200


def main() -> int:
    d = load_grid_dump(DUMP)
    if d is None:
        raise SystemExit(f"no cells parsed from {DUMP}")
    mask = cell_mask(d)
    pts = read_surf(SURF)
    if len(pts) < 2:
        raise SystemExit(f"no surface profile parsed from {SURF}")
    ref_pts = read_surf(REF_SURF)
    if len(ref_pts) < 2:
        raise SystemExit(f"no surface profile parsed from {REF_SURF}")

    plt = _pyplot()
    fig, ax = plt.subplots()
    _imshow_panel(ax, d, d["temp"], "Thermal map -- optimized seed 42",
                  "temperature [K]", cmap="inferno", mask=mask)

    handles: list = []
    labels: list[str] = []
    ref_h, = ax.plot([p[0] for p in ref_pts], [p[1] for p in ref_pts],
                     color="#1f4e79", linestyle="--", linewidth=1.5,
                     label="reference", zorder=5)
    opt_h, = ax.plot([p[0] for p in pts], [p[1] for p in pts],
                     color="#c0392b", linewidth=1.8,
                     solid_capstyle="round", label="FR elite seed 42",
                     zorder=6)
    handles.extend([ref_h, opt_h])
    labels.extend(["reference", "FR elite seed 42"])

    overlay_clean_mask(ax, d, mask)

    # Opaque schematic payload mask: the DSMC grid never meshes this cavity.
    payload = Rectangle((0.0, 0.0), 1.7, 0.275,
                        facecolor="white", edgecolor="#222222",
                        linewidth=1.2, linestyle="-", alpha=1.0,
                        zorder=7)
    ax.add_patch(payload)

    ax.legend(handles, labels, loc="lower right", fontsize=8.0,
              framealpha=0.9, facecolor="white", edgecolor="#555555",
              handlelength=1.6, borderpad=0.4, labelspacing=0.3)
    stats_footer(fig, d, mask, STEP)
    # WHY: the former in-axes key and payload annotation collided with each
    # other and with the legend. Both are figure-level footer lines now, so
    # the only box inside the axes is the legend.
    fig.text(0.5, 0.115,
             "Key: pale grey = unsampled cells; white = schematic payload "
             "(h=1.7 m, not meshed).",
             ha="center", va="bottom", fontsize=8, color="#222222")
    _apply_typography(fig)
    fig.subplots_adjust(bottom=0.20)
    fig.set_size_inches(DISPLAY_WIDTH_IN, DISPLAY_WIDTH_IN * 0.6,
                        forward=True)
    fig.savefig(OUT, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)

    good = d["temp"][mask]
    print(f"wrote {OUT}")
    print(f"cells={d['xlo'].size}  sampled={int(mask.sum())}  "
          f"T_min={float(good.min()):.1f} K  T_max={float(good.max()):.1f} K")
    print(f"surface r_max={max(p[1] for p in pts):.4f} m  "
          f"axial span={min(p[0] for p in pts):.4f}..{max(p[0] for p in pts):.4f} m")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
