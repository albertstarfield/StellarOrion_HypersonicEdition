#!/usr/bin/env python3
"""Render the non-thermal SPARTA field panels for the validation reference tree.

This is the reference counterpart of ``make_optimized_field_panels.py``.  Both
scripts call the same local renderer on their own step-2200 grid dump, so the
reference and optimized plates share the parser, particle filter, colour
scales and typography.  The plate is a qualitative single-point diagnostic,
not a validation verdict.

AXIOMS
  A1  Every plotted scalar and every colour limit is computed from the same
      masked cells as the shared renderer; a readability fix never edits data.
  A2  Arrows are a sampling of the SAME velocity field; reducing their number
      changes legibility only.

THEORIES
  T1  One opaque envelope polygon over the per-cell void band removes its
      speckled edge (shared helper in ``make_reference_thermal_map``).
  T2  A spatial-bin selection gives uniformly spread arrows; using fewer bins
      subsamples them ~3x so they do not merge into a black mass at print size.
  T3  Pinning the quiver colour limits to those of the former selection keeps
      the gas-temperature colours identical while changing arrow density.

APPLICATIONS
    stellarorion_program_proc/venv_validation/bin/python3 \
        figures/make_reference_field_panels.py

CITATIONS
  [Citation: matplotlib 3.x quiver - https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.quiver.html]
  [Citation: generate_field_panels.py in stellarorion_program_proc/scripts - shared
   parser, colour-scale and typography contract; not modified here]
"""

from __future__ import annotations

import os
import sys
import tempfile

import numpy as np

ROOT = "/Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition"
SCRIPTS = os.path.join(ROOT, "stellarorion_program_proc", "scripts")
sys.path.insert(0, SCRIPTS)

from generate_field_panels import (  # noqa: E402
    DPI,
    FONT_PT,
    TITLE_PT,
    _imshow_panel,
    _pyplot,
    _save,
    cell_mask,
    mach_number,
    static_pressure,
)
from _grid_dump_unique import load_grid_dump_unique  # noqa: E402
from make_reference_thermal_map import overlay_clean_mask  # noqa: E402

TREE = os.environ.get("SO_SPEC_TREE") or os.path.join(
    ROOT, "stellarorion_program_proc", "results", "00_reference")
DUMP = os.path.join(TREE, "grid.2200.out")
OUT = os.path.join(ROOT, "ProgressReport", "CurrentThesisFinalReport",
                   "figures", "reference_field_panels.png")
if os.environ.get("SO_FIG_DIR"):
    OUT = os.path.join(os.environ["SO_FIG_DIR"], os.path.basename(OUT))
STEP = 2200
TEMP_ROOT = "/private/var/folders/vj/2td27x090rqc1ln_jr_6v83m0000gn/T/opencode"

# 14 bins was the legacy selection; 7 bins keeps ~one quarter of the arrows
# (T2) while still spanning the whole domain.
LEGACY_BINS = 14
VECTOR_BINS = 7


def plate_footer(fig, d: dict, mask: np.ndarray, step: int,
                 key: str) -> None:
    """Print counts and the mask key once, clear of every panel colourbar.

    AXIOMS: counts come only from the dump and the mask (A1).

    THEORY: a plate-level footer has the full figure width, so the step
    string can be set at 9 pt (up from the former 8 pt in-axes subtitle)
    without clipping against a panel colourbar.

    Args:
        fig: Composite plate figure.
        d: Parsed grid dump.
        mask: Boolean sampled-cell mask.
        step: Step number reported.
        key: Short explanation of the pale masked region.

    Returns:
        None.

    Raises:
        None.
    """
    from generate_field_panels import MIN_PARTICLES
    note = (f"step {step}  |  {d['xlo'].size} cells  |  "
            f"{int(mask.sum())} above n>={MIN_PARTICLES}")
    fig.text(0.5, 0.042, note, ha="center", va="bottom",
             fontsize=FONT_PT, color="#222222")
    fig.text(0.5, 0.010, key, ha="center", va="bottom",
             fontsize=FONT_PT, color="#222222")


def _bin_selection(d: dict, mask: np.ndarray, bins: int) -> np.ndarray:
    """Return one masked-cell index per occupied spatial bin.

    AXIOMS: the cell centres map monotonically into the domain extent.

    THEORY: ``np.unique`` on the packed bin key keeps the first cell in mesh
    order per bin, matching the legacy renderer's deterministic choice.

    Args:
        d: Parsed grid dump.
        mask: Boolean sampled-cell mask.
        bins: Number of bins per axis.

    Returns:
        Index array into the dump arrays.

    Raises:
        ValueError: if ``bins`` is not positive.
    """
    if bins <= 0:
        raise ValueError("bins must be positive")
    x_lo, x_hi = float(d["xlo"].min()), float(d["xhi"].max())
    y_lo, y_hi = float(d["ylo"].min()), float(d["yhi"].max())
    ccx = (d["xlo"][mask] + d["xhi"][mask]) / 2.0
    ccy = (d["ylo"][mask] + d["yhi"][mask]) / 2.0
    bx = np.clip(((ccx - x_lo) / max(x_hi - x_lo, 1e-12) * bins).astype(int),
                 0, bins - 1)
    by = np.clip(((ccy - y_lo) / max(y_hi - y_lo, 1e-12) * bins).astype(int),
                 0, bins - 1)
    _, first = np.unique(bx * bins + by, return_index=True)
    return np.where(mask)[0][first]


def render_grid_panels_fixed(step: int, d: dict, outdir: str,
                             tree: str = "") -> list[str]:
    """Render pressure, Mach andVelocity panels with readability fixes.

    AXIOMS: scalars and colour limits are those of the shared renderer (A1);
    only annotation geometry and arrow density change (A2).

    THEORY: overlaying the clean mask patch after ``_imshow_panel`` and
    pinning the quiver clim to the legacy selection give T1 and T3.

    Args:
        step: DSMC step used in titles and file names.
        d: Parsed grid dump.
        outdir: Destination directory for the three PNGs.
        tree: Results tree name (kept for interface parity).

    Returns:
        Paths of the three PNGs written, in panel order.

    Raises:
        OSError: propagated from ``_save`` when a file cannot be written.
        ValueError: propagated from the shared plot helpers on bad data.
    """
    plt = _pyplot()
    written: list[str] = []
    mask = cell_mask(d)
    press = static_pressure(d["nrho"], d["temp"])
    mach = mach_number(d["u"], d["v"], d["temp"])
    short = f"step {step}"

    # (a) static pressure -----------------------------------------------------
    fig, ax = plt.subplots()
    _imshow_panel(ax, d, press, f"Pressure map -- {short}",
                  "static pressure [Pa]", cmap="magma", log_scale=True,
                  mask=mask)
    overlay_clean_mask(ax, d, mask)
    written.append(_save(fig, "pressure_map_smooth", step, outdir))
    plt.close(fig)

    # (b) Mach number ---------------------------------------------------------
    fig, ax = plt.subplots()
    _imshow_panel(ax, d, mach, f"Mach number -- {short}",
                  "Mach [-]", cmap="plasma", mask=mask)
    overlay_clean_mask(ax, d, mask)
    written.append(_save(fig, "mach_map_smooth_M0_A0", step, outdir))
    plt.close(fig)

    # (c) velocity vectors coloured by gas temperature -----------------------
    fig, ax = plt.subplots()
    if int(mask.sum()) >= 4:
        legacy_sel = _bin_selection(d, mask, LEGACY_BINS)
        sel = _bin_selection(d, mask, VECTOR_BINS)
        cx = (d["xlo"][sel] + d["xhi"][sel]) / 2.0
        cy = (d["ylo"][sel] + d["yhi"][sel]) / 2.0
        quiver = ax.quiver(cx, cy, d["u"][sel], d["v"][sel],
                           d["temp"][sel], cmap="inferno", scale=None,
                           width=0.0035)
        # T3: colours stay tied to the legacy sample's range even though
        # fewer arrows are drawn.
        quiver.set_clim(float(d["temp"][legacy_sel].min()),
                        float(d["temp"][legacy_sel].max()))
        cb = ax.figure.colorbar(quiver, ax=ax, pad=0.02)
        cb.set_label("gas temperature [K]", fontsize=FONT_PT)
        cb.ax.tick_params(labelsize=FONT_PT)
        ax.set_xlim(d["xlo"].min(), d["xhi"].max())
        ax.set_ylim(d["ylo"].min(), d["yhi"].max())
        ax.set_aspect("equal")
        ax.set_xlabel("axial  x [m]", fontsize=FONT_PT)
        ax.set_ylabel("radial  y [m]", fontsize=FONT_PT)
        ax.set_title(f"Velocity vectors -- {short}",
                     fontsize=TITLE_PT, pad=20)
    else:
        from generate_field_panels import MIN_PARTICLES
        ax.text(0.5, 0.5, "velocity vectors unavailable:\n"
                f"only {int(mask.sum())} cells reach n>={MIN_PARTICLES}",
                ha="center", va="center", transform=ax.transAxes,
                fontsize=FONT_PT, color="crimson", wrap=True)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(f"Velocity vectors -- {short}",
                     fontsize=TITLE_PT, pad=20)
    written.append(_save(fig, "velocity_vectors_smooth", step, outdir))
    plt.close(fig)

    return written


def main() -> int:
    d = load_grid_dump_unique(DUMP)
    if d is None:
        raise SystemExit(f"no cells parsed from {DUMP}")

    outdir = tempfile.mkdtemp(prefix="reference_fields_", dir=TEMP_ROOT)
    written = render_grid_panels_fixed(STEP, d, outdir, tree="00_reference")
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
    plate_footer(fig, d, cell_mask(d), STEP,
                 "Pale region = unsampled cells (n<10 or T outside 50-6000 K).")
    fig.savefig(OUT, dpi=DPI, facecolor="white")
    plt.close(fig)
    print(f"wrote {OUT}")
    print("source: " + DUMP)
    for fname, _ in wanted:
        print("  panel: " + fname)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
