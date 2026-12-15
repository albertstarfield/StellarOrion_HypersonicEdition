#!/usr/bin/env python3
"""Regenerate Chapter 4 Figure 4.29: the SPARTA Cartesian computational grid.

PURPOSE
    ``grid_mesh_map_smooth.png`` used to be a generic legacy grid picture
    with station callouts and no grid-factor statement, so its content
    disagreed with the thesis caption "Computational grid used in the SPARTA
    DSMC simulation with grid-factor 0.7.".  This generator replaces it with a
    clean render of the *actual* Cartesian cells the production reference run
    wrote at step 2200, overlaid with the three real body outlines that Chapter
    4 compares (reference, Pass-1, Pass-2).

AXIOMS
    A1. Every number drawn comes from a run record.  The cell rectangles, the
        dump row count, the de-duplicated cell count and the box bounds are
        parsed from ``results/00_reference/grid.2200.out``; the body profiles
        are parsed from each design's ``HIAD_custom.surf``.  Nothing is typed
        by hand.  (Parser: make_mesh_panel.read_grid_dump / read_surface.)
    A2. "grid factor 0.7" is the documented label of this Cartesian mesh.  It
        is reproduced verbatim, exactly as ``make_methodology_figures.py``
        annotates the same domain ("Cartesian mesh (grid factor 0.7)"); it is
        a mesh label and carries no statement about particle sampling.
    A3. The three designs are 00_reference (reference),
        seeded_ga_campaign/elite1_seed42 (Pass-1) and
        seeded_ga_iteration2/dsmc_validation (Pass-2).  A failed legacy
        candidate tree is never named in this figure.
    A4. The dump's first spatial column is axial z, the second is radial r,
        as fixed by ``in.hiad`` ``create_box -5 9 0 3.9375 -0.5 0.5``.
    A5. A missing or unparsable run record is a loud failure, never a blank
        panel and never a guessed number.

THEORIES
    G1. Drawing the de-duplicated cell-edge set (make_mesh_panel.cell_edges)
        makes each shared face appear once, so line weight reports the local
        cell density instead of double-counting neighbours.
    G2. With an equal data aspect the on-page cell aspect equals the simulated
        cell aspect, so the mesh is not visually distorted.
    G3. Solid / dashed / dotted strokes with a fixed colour per design let the
        three overlapping profiles stay separable at print size, using the
        same convention as ``field_development_strip.png``.

APPLICATIONS
    Chapter 4, Figure 4.29 (caption: "Computational grid used in the SPARTA
    DSMC simulation with grid-factor 0.7.").  Writes
    ``figures/grid_mesh_map_smooth.png`` at 300 dpi, print width 6.50 in.

CITATIONS
    [1] Bird, G.A. (1994) Molecular Gas Dynamics and the Direct Simulation of
        Gas Flows, Oxford University Press -- the DSMC method whose grid is
        drawn here.
    [2] SPARTA DSMC solver, ``dump 2 grid`` format (ITEM: TIMESTEP / NUMBER OF
        CELLS / BOX BOUNDS / CELLS with id xlo ylo xhi yhi per row) and the
        ``read_surf`` surface-file format.  Both parsers and the house colours
        are imported, not reimplemented, from ``make_mesh_panel.py``; the
        surface reader itself is ``plot_hiad_3d.read_surf``.
    [3] Matplotlib 3.11 -- ``PolyCollection``/``LineCollection`` bulk cell
        rendering, ``Axes.set_aspect('equal')``, ``Line2D`` legend handles.
    [4] ``make_results_plates.py`` OUTLINE_TREES / field_development_strip --
        the reference | Pass-1 | Pass-2 ordering and solid/dashed/dotted
        convention reused here (colours brightened for the dark house style).
"""

from __future__ import annotations

import sys
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.ticker import MultipleLocator  # noqa: E402

# Reuse the PROVEN parsers, cell-edge builder, mesh renderer and house style.
# Running this script from figures/ puts that directory on sys.path, so the
# sibling module resolves without any path guessing.
import make_mesh_panel as mesh  # noqa: E402

FIG_DIR = Path(__file__).resolve().parent
REPO_ROOT = FIG_DIR.parent.parent.parent
RESULTS = REPO_ROOT / "stellarorion_program_proc" / "results"

REFERENCE_TREE = "00_reference"
GRID_STEP = 2200
GRID_DUMP = RESULTS / REFERENCE_TREE / f"grid.{GRID_STEP}.out"

# The three real designs, ordered reference | Pass-1 | Pass-2 (A3).  Stroke
# styles follow field_development_strip.png: solid / dashed / dotted.  The
# hues are the high-contrast bright counterparts of that figure's palette,
# chosen for the dark navy house background (G3).
DESIGNS = (
    (REFERENCE_TREE, "-", "#38BDF8", "reference (00_reference)"),
    ("seeded_ga_campaign/elite1_seed42", "--", "#FBBF24", "Pass-1 (elite1_seed42)"),
    ("seeded_ga_iteration2/dsmc_validation", ":", "#34D399", "Pass-2 (dsmc_validation)"),
)

# House style, imported from make_mesh_panel rather than redefined:
#   mesh.FIG_BG, mesh.CELL_FILL, mesh.CELL_EDGE, mesh.TEXT_COL,
#   mesh.TITLE_COL, mesh.SPINE_COL, mesh.CELL_LW, mesh.BODY_LW
FIG_W = 6.50
MARGIN_L = 0.74
MARGIN_R = 0.22
AX_BOTTOM_IN = 1.05
TITLE_FRAC = 0.972
INFO_FRAC = 0.848
LEGEND_FRAC = 0.140
FOOT_FRAC = 0.020


def wrap(text: str, width: int = 104) -> str:
    """Wrap a prose string so no line overruns the canvas.

    Parameters:
        text: the string to wrap.
        width: maximum characters per line.

    Returns:
        The wrapped string, one paragraph.
    """
    return "\n".join(textwrap.wrap(text, width=width))


def overlay_outlines(ax: plt.Axes, profiles: list[tuple]) -> None:
    """Draw the three closed body profiles on top of the cell grid.

    Parameters:
        ax: the target axes.
        profiles: list of ``(label, style, colour, closed_outline)`` tuples,
            already parsed from the three ``HIAD_custom.surf`` files.

    Returns:
        None.  Outlines are drawn above the cells (G3) so none is buried.
    """
    for _, style, colour, outline in profiles:
        ax.plot(
            outline[:, 0],
            outline[:, 1],
            color=colour,
            linewidth=mesh.BODY_LW + 0.4,
            linestyle=style,
            solid_capstyle="round",
            dash_capstyle="round",
            zorder=6,
        )


def main() -> int:
    """Render Figure 4.29 and return a process exit code.

    Returns:
        0 when the PNG was written, 1 when a run record is unusable.

    Raises:
        None: run-record failures are caught, reported verbosely and turned
            into exit code 1 (A5).
    """
    try:
        cells, meta = mesh.read_grid_dump(GRID_DUMP)
        profiles = []
        for tree, style, colour, label in DESIGNS:
            surf = RESULTS / tree / "HIAD_custom.surf"
            points = mesh.read_surface(surf)
            profiles.append((label, style, colour, mesh.close_profile(points)))
    except (FileNotFoundError, ValueError, ImportError) as exc:
        print(f"[grid_mesh_map] ERROR: {exc}", file=sys.stderr)
        return 1

    zlo, zhi = (float(v) for v in meta["box"][0])
    rlo, rhi = (float(v) for v in meta["box"][1])
    rows_in_dump = int(meta["rows_in_dump"])
    unique_cells = int(meta["unique_cells"])

    # Full-domain mesh: keep every parsed cell, so the figure genuinely shows
    # the computational grid over the whole box (requirement 4).
    keep = np.ones(len(cells), dtype=bool)

    ax_w = FIG_W - MARGIN_L - MARGIN_R
    ax_h = ax_w * (rhi - rlo) / (zhi - zlo)
    fig_h = AX_BOTTOM_IN + ax_h + 0.72

    fig = plt.figure(figsize=(FIG_W, fig_h), dpi=300)
    fig.patch.set_facecolor(mesh.FIG_BG)

    ax = fig.add_axes([MARGIN_L / FIG_W, AX_BOTTOM_IN / fig_h,
                       ax_w / FIG_W, ax_h / fig_h])
    ax.set_facecolor(mesh.FIG_BG)

    mesh.draw_mesh(ax, cells, keep)
    overlay_outlines(ax, profiles)

    ax.set_xlim(zlo, zhi)
    ax.set_ylim(rlo, rhi)
    ax.set_aspect("equal", adjustable="box")
    ax.xaxis.set_major_locator(MultipleLocator(2.0))
    ax.yaxis.set_major_locator(MultipleLocator(1.0))
    ax.set_xlabel("Axial position z (m)", color=mesh.TEXT_COL,
                  fontsize=8.6, labelpad=4)
    ax.set_ylabel("Radial position r (m)", color=mesh.TEXT_COL,
                  fontsize=8.6, labelpad=4)
    for spine in ax.spines.values():
        spine.set_color(mesh.SPINE_COL)
        spine.set_linewidth(0.9)
    ax.tick_params(colors=mesh.TEXT_COL, labelsize=7.6,
                   color=mesh.SPINE_COL, width=0.8, length=3.0)

    title = ("SPARTA Cartesian mesh - validation reference 00_reference, "
             "step 2200\n(grid factor 0.7)")
    fig.text(0.5, TITLE_FRAC, title, ha="center", va="top",
             color=mesh.TITLE_COL, fontsize=9.6, fontweight="bold",
             linespacing=1.12)

    info = (
        f"Cartesian mesh (grid factor 0.7): {unique_cells} unique cells "
        f"({rows_in_dump} rows in dump); box z {zlo:g}..{zhi:g} m, "
        f"r {rlo:g}..{rhi:g} m"
    )
    fig.text(0.5, INFO_FRAC, info, ha="center", va="top",
             color=mesh.TEXT_COL, fontsize=7.4)

    handles = [
        Line2D([0], [0], color=colour, linewidth=mesh.BODY_LW + 0.4,
               linestyle=style, label=label)
        for _, style, colour, label in DESIGNS
    ]
    fig.legend(handles=handles, loc="center",
               bbox_to_anchor=(0.5, LEGEND_FRAC), ncol=3,
               frameon=True, facecolor=mesh.FIG_BG, edgecolor=mesh.SPINE_COL,
               framealpha=1.0, labelcolor=mesh.TEXT_COL, fontsize=7.6,
               handlelength=2.6, columnspacing=1.2, borderpad=0.55,
               labelspacing=0.5)

    footnote = wrap(
        "Grid from 00_reference/grid.2200.out; body outlines from each "
        "design's HIAD_custom.surf; n/a to particle sampling."
    )
    fig.text(0.018, FOOT_FRAC, footnote, ha="left", va="bottom",
             color=mesh.TEXT_COL, fontsize=6.6, linespacing=1.35)

    output = FIG_DIR / "grid_mesh_map_smooth.png"
    fig.savefig(output, dpi=300, facecolor=mesh.FIG_BG, edgecolor="none")
    plt.close(fig)

    print(f"[grid_mesh_map] wrote {output}")
    print(f"[grid_mesh_map] figure size {FIG_W:.2f} x {fig_h:.2f} in at 300 dpi")
    print(f"[grid_mesh_map] grid factor 0.7; unique cells {unique_cells}, "
          f"dump rows {rows_in_dump}")
    print(f"[grid_mesh_map] box z {zlo:g}..{zhi:g} m, r {rlo:g}..{rhi:g} m; "
          f"cells drawn {int(keep.sum())}")
    print("[grid_mesh_map] outlines: " + ", ".join(
        f"{label} [{style}]" for _, style, _, label in DESIGNS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
