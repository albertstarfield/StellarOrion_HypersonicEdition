#!/usr/bin/env python3
"""Build the Pass-2 counterparts of the three Chapter-4 supporting plates.

The reference versions of these figures are produced by make_results_plates.py
from results/00_reference/. This script REUSES the same ``plate`` renderer and
the program's own Pass-2 plots, so the two sets are formatted identically and
nothing is recomputed or invented.

Canonical Pass-2 source: results/seeded_ga_iteration2/
payload_clean_20261209_c6_2200

Run with the validation virtual environment:

    stellarorion_program_proc/venv_validation/bin/python3 \
        figures/make_pass2_support_plates.py
"""
from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

FIG_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(FIG_DIR))
sys.dont_write_bytecode = True

from make_results_plates import plate  # noqa: E402

RES = (FIG_DIR.parent.parent.parent / "stellarorion_program_proc" / "results")
P2 = "seeded_ga_iteration2/payload_clean_20261209_c6_2200"
PV = f"{P2}/plots"


def main() -> int:
    # 1. Surface pressure along the meridian: the program already wrote the
    #    canonical Pass-2 plot; reuse it verbatim.
    src = RES / PV / "surface_pressure_vs_axial.png"
    dst = FIG_DIR / "pass2_surface_pressure_vs_axial.png"
    shutil.copyfile(src, dst)
    print(f"wrote {dst.name}")

    # 2. Heat flux along the meridian at three steps. The reference plate uses
    #    steps 100/1000/2200; the default Pass-2 leg also ends at 2200,
    #    so the final dump is step 2200.
    plate(
        "pass2_heatflux_vs_x_panel.png",
        [[
            (f"{PV}/vtu_heatflux_vs_x_step100.png", "", "(a)"),
            (f"{PV}/vtu_heatflux_vs_x_step1000.png", "", "(b)"),
            (f"{PV}/vtu_heatflux_vs_x_step2200.png", "", "(c)"),
        ]],
        figsize=(6.0, 3.55),
        suptitle="Pass-2 surface heat flux along the meridian",
        #  WHY the footer now states the axis policy explicitly: the source
        #  panels autoscale independently, so "no curve is rescaled" alone
        #  wrongly implied the three peaks could be compared by eye. The raw
        #  results path is dropped; provenance is the named step pattern.
        footer=("Steps 100, 1000 and 2200 (the default Pass-2 final step). "
                "Each panel uses its own y-axis limits; the drawn peaks are about "
                "480, 225 and 158 W/cm2 respectively, so panel heights are not "
                "comparable and the decay is not shown to scale. No curve is "
                "rescaled within a panel. The shoulder carries the maximum and "
                "the aft face the minimum. Qualitative single-point DSMC "
                "diagnostics; the payload cavity is not meshed. The red dotted "
                "'SC limit (2073 K)' line is the Sutton-Graves radiative-equilibrium "
                "limit at wall temperature T_w = 273 K and reads on the "
                "right-hand temperature axis."),
        bottom=0.275, hspace=0.05,
    )

    # 3. Development strip. The reference strip shows the volume cell/mesh
    #    sampling at steps 0/500/1500/2200; the Pass-2 tree archives only the
    #    final volume grid dump, so the honest counterpart tracks the SURFACE
    #    heat-flux field at four archived steps instead of inventing volume
    #    snapshots that were never written.
    plate(
        "pass2_field_development_strip.png",
        [
            [
                (f"{PV}/vtu_heatflux_vs_x_step100.png", "", "(a)"),
                (f"{PV}/vtu_heatflux_vs_x_step1000.png", "", "(b)"),
            ],
            [
                (f"{PV}/vtu_heatflux_vs_x_step2000.png", "", "(c)"),
                (f"{PV}/vtu_heatflux_vs_x_step2200.png", "", "(d)"),
            ],
        ],
        figsize=(6.0, 3.60),
        suptitle="Pass-2 surface heat-flux field development (steps 100-2200)",
        #  The source plots are embedded verbatim, so the top-clipping visible
        #  in panels (c)/(d) can only be removed where those PNGs are generated;
        #  the raw results path is dropped from this footnote.
        footer=("Steps 100, 1000, 2000 and 2200, read left to right, top to bottom. "
                "The Pass-2 tree archives only the final volume grid dump, so this "
                "strip shows the evolution of the SURFACE heat-flux field rather "
                "than a volume cell-count series. Qualitative single-point "
                "diagnostics; not a converged or trajectory-integrated result."),
        bottom=0.235, hspace=0.16,
    )
    print("Pass-2 support plates complete")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
