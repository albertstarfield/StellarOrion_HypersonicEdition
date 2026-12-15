#!/usr/bin/env python3
"""Render the non-thermal SPARTA field panels for the FR elite (seed 42).

The reference field panels in Chapter 4 come from ``results/00_reference``.
This script uses the *same* local renderer and colour-scale rules on the
elite's own step-2200 dump (``results/seeded_ga_campaign/elite1_seed42/
grid_final.out``) and assembles pressure, Mach and velocity into one
comparison plate.  The panel is a qualitative single-point diagnostic, not a
validation verdict.

AXIOMS / THEORIES / APPLICATIONS
  The renderer, its readability fixes and its citations live in
  ``make_reference_field_panels`` (same directory, imported below).  No value
  is recomputed here; only the dump provenance and the comparison note differ.

APPLICATIONS
    stellarorion_program_proc/venv_validation/bin/python3 \
        figures/make_optimized_field_panels.py

CITATIONS
  [Citation: matplotlib 3.x - https://matplotlib.org/stable/api/index.html]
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
    cell_mask,
    load_grid_dump,
)
from make_reference_field_panels import (  # noqa: E402
    plate_footer,
    render_grid_panels_fixed,
)

TREE = os.environ.get("SO_SPEC_TREE") or os.path.join(
    ROOT, "stellarorion_program_proc", "results", "seeded_ga_campaign", "elite1_seed42")
DUMP = os.path.join(TREE, "grid_final.out")
OUT = os.path.join(ROOT, "ProgressReport", "CurrentThesisFinalReport",
                   "figures", "optimized_field_panels.png")
if os.environ.get("SO_FIG_DIR"):
    OUT = os.path.join(os.environ["SO_FIG_DIR"], os.path.basename(OUT))
STEP = 2200
TEMP_ROOT = "/private/var/folders/vj/2td27x090rqc1ln_jr_6v83m0000gn/T/opencode"

COMPARISON_NOTE = (
    "Pale = unsampled (n<10 or T outside 50-6000 K); Mach colour limits "
    "differ from reference - compare ticks, not colours."
)


def main() -> int:
    d = load_grid_dump(DUMP)
    if d is None:
        raise SystemExit(f"no cells parsed from {DUMP}")

    outdir = tempfile.mkdtemp(prefix="fr_elite_fields_", dir=TEMP_ROOT)
    written = render_grid_panels_fixed(STEP, d, outdir,
                                       tree="elite1_seed42")
    by_name = {os.path.basename(p): p for p in written}
    # Operator instruction 2026-12-03: drop the local Knudsen panel. Keep the
    # 2x2 canvas so each remaining panel prints at its original size; the
    # unused fourth axis is switched off below.
    wanted = [
        ("pressure_map_smooth_step_2200.png", "(a)  Static pressure [Pa]"),
        ("mach_map_smooth_M0_A0_step_2200.png", "(b)  Mach number"),
        ("velocity_vectors_smooth_step_2200.png",
         "(c)  Velocity vectors coloured by gas temperature"),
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
        ax.set_title(title, fontsize=10.0)
        ax.set_axis_off()
    for ax in axes.flat[len(wanted):]:
        ax.set_axis_off()
    fig.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.09,
                        wspace=0.04, hspace=0.22)
    # Explicit note that the two plates are not colour-locked.  Adding the
    # note (rather than forcing shared limits) preserves both data appearances.
    plate_footer(fig, d, cell_mask(d), STEP, COMPARISON_NOTE)
    fig.savefig(OUT, dpi=DPI, facecolor="white")
    plt.close(fig)
    print(f"wrote {OUT}")
    print("source: " + DUMP)
    for fname, _ in wanted:
        print("  panel: " + fname)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
