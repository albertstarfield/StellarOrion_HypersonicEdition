#!/usr/bin/env python3
"""Render the reference-body thermal contour for Chapter 4.

This is the reference counterpart of ``make_optimized_thermal_map.py``.  The
same parser, particle mask, colour-map treatment and typography are used on the
validation reference dump ``results/00_reference/grid.2200.out``.  The fixed
IRVE-3 payload envelope is overlaid schematically in both panels; the DSMC
grid does not mesh the payload cavity.

Run with the validation virtual environment (system python3 has no matplotlib):

    stellarorion_program_proc/venv_validation/bin/python3 \
        figures/make_reference_thermal_map.py
"""

from __future__ import annotations

import os
import sys

ROOT = "/Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition"
SCRIPTS = os.path.join(ROOT, "stellarorion_program_proc", "scripts")
sys.path.insert(0, SCRIPTS)

from generate_field_panels import (  # noqa: E402
    DISPLAY_WIDTH_IN,
    DPI,
    _apply_typography,
    _imshow_panel,
    _pyplot,
    _stats_note,
    cell_mask,
)
from _grid_dump_unique import load_grid_dump_unique  # noqa: E402
from plot_hiad_3d import read_surf  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

TREE = os.path.join(ROOT, "stellarorion_program_proc", "results",
                    "00_reference")
DUMP = os.path.join(TREE, "grid.2200.out")
SURF = os.path.join(TREE, "HIAD_custom.surf")
ELITE_SURF = os.path.join(ROOT, "stellarorion_program_proc", "results",
                          "seeded_ga_campaign", "elite1_seed42",
                          "HIAD_custom.surf")
OUT = os.path.join(ROOT, "ProgressReport", "CurrentThesisFinalReport",
                   "figures", "thermal_map_reference_fr.png")
STEP = 2200


def main() -> int:
    d = load_grid_dump_unique(DUMP)
    if d is None:
        raise SystemExit(f"no cells parsed from {DUMP}")
    mask = cell_mask(d)
    pts = read_surf(SURF)
    if len(pts) < 2:
        raise SystemExit(f"no surface profile parsed from {SURF}")
    elite_pts = read_surf(ELITE_SURF)
    if len(elite_pts) < 2:
        raise SystemExit(f"no surface profile parsed from {ELITE_SURF}")

    plt = _pyplot()
    fig, ax = plt.subplots()
    _imshow_panel(ax, d, d["temp"], "Thermal map -- reference",
                  "temperature [K]", cmap="inferno", mask=mask)
    _stats_note(ax, d, mask, STEP)
    ax.plot([p[0] for p in pts], [p[1] for p in pts],
            color="#1f4e79", linestyle="--", linewidth=1.5,
            label="reference", zorder=5)
    ax.plot([p[0] for p in elite_pts], [p[1] for p in elite_pts],
            color="#c0392b", linewidth=1.8, solid_capstyle="round",
            label="FR elite seed 42", zorder=6)
    # Fixed IRVE-3 payload envelope.  It is a schematic overlay only: the
    # DSMC grid does not mesh the payload cavity, so no payload temperature
    # can be read from this contour.
    payload = Rectangle((0.0, 0.0), 1.7, 0.275,
                        facecolor="#DDDDDD", edgecolor="#555555",
                        linewidth=1.2, linestyle="--", alpha=0.80,
                        label="payload (schematic, not meshed)", zorder=7)
    ax.add_patch(payload)
    ax.text(0.85, 0.14, "payload height 1.7 m", ha="center", va="center",
            fontsize=4.6, color="#444444", zorder=8)
    _apply_typography(fig)
    fig.set_size_inches(DISPLAY_WIDTH_IN, DISPLAY_WIDTH_IN * 0.6,
                        forward=True)
    fig.savefig(OUT, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)

    good = d["temp"][mask]
    print(f"wrote {OUT}")
    print(f"cells={d['xlo'].size}  sampled={int(mask.sum())}  "
          f"T_min={float(good.min()):.1f} K  T_max={float(good.max()):.1f} K")
    print(f"reference r_max={max(p[1] for p in pts):.4f} m  "
          f"axial span={min(p[0] for p in pts):.4f}..{max(p[0] for p in pts):.4f} m")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
