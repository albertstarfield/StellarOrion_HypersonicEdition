#!/usr/bin/env python3
"""Render the non-thermal SPARTA field panels for the validation reference tree.

This is the reference counterpart of ``make_optimized_field_panels.py``.  Both
scripts call the same renderer on their own step-2200 grid dump, so the
reference and optimized plates share the parser, particle filter, colour
scales and typography.  The plate is a qualitative single-point diagnostic,
not a validation verdict.

Run with the validation virtual environment (system python3 has no matplotlib):

    stellarorion_program_proc/venv_validation/bin/python3 \
        figures/make_reference_field_panels.py
"""

from __future__ import annotations

import os
import sys
import tempfile

ROOT = "/Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition"
SCRIPTS = os.path.join(ROOT, "stellarorion_program_proc", "scripts")
sys.path.insert(0, SCRIPTS)

from generate_field_panels import (  # noqa: E402
    DPI,
    _pyplot,
    render_grid_panels,
)
from _grid_dump_unique import load_grid_dump_unique  # noqa: E402

TREE = os.path.join(ROOT, "stellarorion_program_proc", "results",
                    "00_reference")
DUMP = os.path.join(TREE, "grid.2200.out")
OUT = os.path.join(ROOT, "ProgressReport", "CurrentThesisFinalReport",
                   "figures", "reference_field_panels.png")
STEP = 2200
TEMP_ROOT = "/private/var/folders/vj/2td27x090rqc1ln_jr_6v83m0000gn/T/opencode"


def main() -> int:
    d = load_grid_dump_unique(DUMP)
    if d is None:
        raise SystemExit(f"no cells parsed from {DUMP}")

    outdir = tempfile.mkdtemp(prefix="reference_fields_", dir=TEMP_ROOT)
    written = render_grid_panels(STEP, d, outdir, tree="00_reference")
    by_name = {os.path.basename(p): p for p in written}
    # Operator instruction 2026-12-03: drop the local Knudsen panel. Keep the
    # 2x2 canvas so each remaining panel prints at its original size; the
    # unused fourth axis is switched off below.
    wanted = [
        ("pressure_map_smooth_step_2200.png", "(a)  Static pressure [Pa]"),
        ("mach_map_smooth_M0_A0_step_2200.png", "(b)  Mach number"),
        ("velocity_vectors_smooth_step_2200.png", "(c)  Velocity vectors"),
    ]
    for fname, _ in wanted:
        if fname not in by_name:
            raise SystemExit(f"renderer did not produce {fname}: "
                             f"{sorted(by_name)}")

    plt = _pyplot()
    from matplotlib.image import imread

    fig, axes = plt.subplots(2, 2, figsize=(8.6, 5.2))
    for ax, (fname, title) in zip(axes.flat, wanted):
        ax.imshow(imread(by_name[fname]))
        ax.set_title(title, fontsize=8)
        ax.set_axis_off()
    for ax in axes.flat[len(wanted):]:
        ax.set_axis_off()
    fig.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.02,
                        wspace=0.04, hspace=0.22)
    fig.savefig(OUT, dpi=DPI, facecolor="white")
    plt.close(fig)
    print(f"wrote {OUT}")
    print("source: " + DUMP)
    for fname, _ in wanted:
        print("  panel: " + fname)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
