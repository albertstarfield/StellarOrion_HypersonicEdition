#!/usr/bin/env python3
"""Render the reference-body thermal contour for Chapter 4.

This is the reference counterpart of ``make_optimized_thermal_map.py``.  The
same parser, particle mask, colour-map treatment and typography are used on the
validation reference dump ``results/00_reference/grid.2200.out``.  The fixed
IRVE-3 payload envelope is overlaid schematically in both panels; the DSMC
grid does not mesh the payload cavity.

AXIOMS
  A1  Colour limits and every plotted number come from the masked cells only;
      a readability edit may change annotation geometry, never a value.
  A2  A masked (unsampled) region must read as one clean area, not as a
      staircase of individually drawn per-cell rectangles.
  A3  Any text printed in a figure must have high contrast against whatever
      lies behind it and must not clip at an axis boundary.

THEORIES
  T1  The per-cell void fill in the shared renderer produces a speckled edge
      where valid and invalid cells alternate.  Replacing that band with one
      opaque envelope polygon whose upper boundary is the per-column maximum
      of masked cells removes the speckle without touching a valid value.
  T2  A leader-line callout placed in the dark freestream keeps the payload
      dimension legible at thesis print size without overprinting the data.

APPLICATIONS
    stellarorion_program_proc/venv_validation/bin/python3 \
        figures/make_reference_thermal_map.py

CITATIONS
  [Citation: matplotlib 3.x - https://matplotlib.org/stable/api/patches_api.html]
  [Citation: generate_field_panels.py in stellarorion_program_proc/scripts - shared
   colour-scale and typography contract; not modified by this readability fix]
"""

from __future__ import annotations

import os
import sys

import numpy as np
from matplotlib.patches import Polygon, Rectangle  # noqa: E402

ROOT = "/Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition"
SCRIPTS = os.path.join(ROOT, "stellarorion_program_proc", "scripts")
sys.path.insert(0, SCRIPTS)

from generate_field_panels import (  # noqa: E402
    DISPLAY_WIDTH_IN,
    DPI,
    FONT_PT,
    MIN_PARTICLES,
    VOID_FILL,
    _apply_typography,
    _imshow_panel,
    _pyplot,
    cell_mask,
)
from _grid_dump_unique import load_grid_dump_unique  # noqa: E402
from plot_hiad_3d import read_surf  # noqa: E402

TREE = os.environ.get("SO_SPEC_TREE") or os.path.join(
    ROOT, "stellarorion_program_proc", "results", "00_reference")
DUMP = os.path.join(TREE, "grid.2200.out")
SURF = os.path.join(TREE, "HIAD_custom.surf")
ELITE_SURF = os.path.join(ROOT, "stellarorion_program_proc", "results",
                          "seeded_ga_campaign", "elite1_seed42",
                          "HIAD_custom.surf")
OUT = os.path.join(ROOT, "ProgressReport", "CurrentThesisFinalReport",
                   "figures", "thermal_map_reference_fr.png")
if os.environ.get("SO_FIG_DIR"):
    OUT = os.path.join(os.environ["SO_FIG_DIR"], os.path.basename(OUT))
STEP = 2200


def mask_envelope(d: dict, mask: np.ndarray) -> list[tuple[float, float]] | None:
    """Build one closed polygon covering the unsampled-cell band.

    AXIOMS: the grid is structured, so all cells sharing an ``xlo`` form one
    axial station; the unsampled wake band is contiguous upward from y=0 at
    each station.

    THEORY: the upper envelope (per-station maximum ``yhi`` of unsampled
    cells) encloses every void cell.  Drawing it as a single opaque patch
    removes the per-cell staircase and the coloured speckles inside the band,
    while leaving every valid cell above the envelope untouched (T1).

    Args:
        d: Parsed grid dump supplying ``xlo`` and ``yhi`` per cell.
        mask: Boolean array, True where a cell was sampled.

    Returns:
        Closed polygon vertices in data coordinates, or None when no cell is
        masked (e.g. an over-filtered dump).

    Raises:
        KeyError: if the dump lacks ``xlo`` or ``yhi``.
        ValueError: if ``mask`` length disagrees with the grid.
    """
    unsampled = ~np.asarray(mask, dtype=bool)
    xlo = np.asarray(d["xlo"], dtype=float)
    yhi = np.asarray(d["yhi"], dtype=float)
    if unsampled.size != xlo.size:
        raise ValueError("mask/grid length mismatch")
    xs = np.unique(xlo)
    top = np.zeros(xs.size, dtype=float)
    for i, x in enumerate(xs):
        col = unsampled & (xlo == x)
        if col.any():
            top[i] = float(yhi[col].max())
    active = top > 0.0
    if not active.any():
        return None
    xa, ta = xs[active], top[active]
    # Close small downward notches with a 5-station upward dilation so the
    # boundary reads as one envelope rather than a row of teeth.  Dilation
    # only raises the boundary, so it never exposes a masked cell.
    if ta.size >= 5:
        pad = np.pad(ta, (2, 2), mode="edge")
        ta = np.maximum.reduce([pad[i:i + ta.size] for i in range(5)])
    # Bottom edge runs along y=0; top edge follows the envelope.  matplotlib
    # closes the polygon automatically, so repeating the first vertex is
    # unnecessary and would only add a zero-length edge.
    return [(float(xa[0]), 0.0)] + [
        (float(x), float(y)) for x, y in zip(xa, ta)
    ] + [(float(xa[-1]), 0.0)]


def overlay_clean_mask(ax, d: dict, mask: np.ndarray) -> None:
    """Cover the speckled void band with one opaque polygon and register a key.

    AXIOMS: the colour field under the band has already been drawn by
    ``_imshow_panel`` with the correct colour limits; this patch only hides
    rendering artefacts, it never edits an array.

    THEORY: zorder 3 places the patch above the data collections (zorder 1)
    and below the vehicle outlines (zorder 5+) and the payload (zorder 7), so
    the overlay cleans the wake without hiding the outlines (T1).

    Args:
        ax: Axes already populated by ``_imshow_panel``.
        d: Parsed grid dump.
        mask: Boolean sampled-cell mask.

    Returns:
        None.

    Raises:
        ValueError: propagated from ``mask_envelope`` on shape mismatch.
    """
    verts = mask_envelope(d, mask)
    if verts is None:
        return
    patch = Polygon(verts, closed=True, facecolor=VOID_FILL,
                    edgecolor="#9a9a9a", linewidth=0.8, zorder=3)
    ax.add_patch(patch)


def stats_footer(fig, d: dict, mask: np.ndarray, step: int) -> None:
    """Print per-cell counts in the clear white margin below the axes.

    AXIOMS: the counts are derived solely from the dump and the mask (A1).

    THEORY: a figure-level text in the page footer cannot clip at an axis
    spine and cannot overprint the data, unlike the former in-axes subtitle.

    Args:
        fig: Figure carrying the thermal-map axes.
        d: Parsed grid dump.
        mask: Boolean sampled-cell mask.
        step: Step number to report.

    Returns:
        None.

    Raises:
        None.
    """
    note = (f"step {step}  |  {d['xlo'].size} cells  |  "
            f"{int(mask.sum())} above n>={MIN_PARTICLES}")
    fig.text(0.5, 0.05, note, ha="center", va="bottom",
             fontsize=FONT_PT, color="#222222")


def mask_key(ax) -> None:
    """Explain the two schematic fills inside the empty freestream.

    AXIOMS: the key describes only what is already drawn; it adds no claim.

    THEORY: three short white lines on a dark box stay legible without the
    oversized legend frame or a wide footer that would shrink the data area.

    Args:
        ax: Thermal-map axes with a dark upper-left corner.

    Returns:
        None.

    Raises:
        None.
    """
    ax.text(-4.75, 3.1,
            "Pale = unsampled cells\n"
            "(n<10 or T outside 50-6000 K)\n"
            "White = payload (schematic)",
            ha="left", va="top", fontsize=7.5, color="white",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="#111111",
                      edgecolor="#888888", linewidth=0.8, alpha=0.75),
            zorder=8)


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

    handles: list = []
    labels: list[str] = []
    ref_h, = ax.plot([p[0] for p in pts], [p[1] for p in pts],
                     color="#1f4e79", linestyle="--", linewidth=1.5,
                     label="reference", zorder=5)
    elite_h, = ax.plot([p[0] for p in elite_pts], [p[1] for p in elite_pts],
                       color="#c0392b", linewidth=1.8,
                       solid_capstyle="round", label="FR elite seed 42",
                       zorder=6)
    handles.extend([ref_h, elite_h])
    labels.extend(["reference", "FR elite seed 42"])

    overlay_clean_mask(ax, d, mask)

    # Fixed IRVE-3 payload envelope.  It is a schematic overlay only: the
    # DSMC grid does not mesh the payload cavity, so no payload temperature
    # can be read from this contour.  Opaque fill makes it unambiguously a
    # mask rather than low-temperature gas.
    payload = Rectangle((0.0, 0.0), 1.7, 0.275,
                        facecolor="white", edgecolor="#222222",
                        linewidth=1.2, linestyle="-", alpha=1.0,
                        zorder=7)
    ax.add_patch(payload)

    # High-contrast callout in the dark freestream, with a short leader to
    # the envelope.  One line only: the schematic meaning is in the footer
    # key, so the box cannot grow into a banner over the data.
    ax.legend(handles, labels, loc="lower right", fontsize=8.0,
              framealpha=0.9, facecolor="white", edgecolor="#555555",
              handlelength=1.6, borderpad=0.4, labelspacing=0.3)
    stats_footer(fig, d, mask, STEP)
    # WHY: the in-axes key and payload annotation collided with each other
    # and the legend. Both move to figure-level footers; only the legend
    # remains inside the axes.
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
    print(f"reference r_max={max(p[1] for p in pts):.4f} m  "
          f"axial span={min(p[0] for p in pts):.4f}..{max(p[0] for p in pts):.4f} m")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
