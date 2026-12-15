"""Build the supporting-evidence plates for Chapter 4 from the results tree.

PURPOSE
    Chapter 4 described the flight-dynamics, surface-heat-flux, geometry and
    uncertainty evidence in prose while showing only single-snapshot figures.
    These plates put that evidence in front of the reader by REUSING the plots
    the program already wrote under
    ``stellarorion_program_proc/results/`` instead of recomputing anything.
    Where a plot genuinely does not exist in the tree, an explicit placeholder
    is produced rather than a silent omission.

AXIOMS
    A1. A plot file under ``results/`` is the program's own record of the run
        it names; reusing it verbatim cannot disagree with the thesis numbers.
    A2. The tree HAS a grid-independence figure (results/grid_independence/
    grid_independence_qoi.png) and a surface-pressure figure
    (results/grid_independence/level_3/plots/surface_pressure_vs_axial.png);
    both are reused directly in the thesis, so no placeholder is produced
    for either.
    A3. A missing source file raises, so a plate can never silently contain an
        empty cell where a result should be.
    A4. ``grid_mesh_map_smooth_00_reference_step_<n>.png`` uses an underscore
        before the step number; ``vtu_heatflux_vs_x_step<n>.png`` does not.
    A5. The three compared designs are 00_reference (reference),
        seeded_ga_campaign/elite1_seed42 (Pass-1) and
        seeded_ga_iteration2/dsmc_validation (Pass-2). A legacy candidate tree
        must never be named in a redrawn figure caption.
    A6. validation_timeseries.csv, SPARTA grid.<step>.out dumps and
        HIAD_custom.surf are the only numeric sources of the two redrawn
        plates; no cell count, coordinate or curve value is hard-coded.

THEORIES
    T1. One plate per evidence type, with the reference and the two passed
        designs in separate columns, lets the reader compare across a row.
    T2. Provenance lives in one full-width footer under the grid. Per-cell
        filename captions were removed: at thesis print size they collided
        with the panel borders, with the footer, and with each other.
    T3. A placeholder that states what is missing and which command would
        produce it is honest; an empty gap or a fabricated plot is not.
    T4. A flight-history row shares one y-axis across its three columns, so a
        level difference between the designs is visible rather than hidden by
        per-panel autoscaling.

APPLICATIONS
    Writes ten PNGs into ``figures/`` for the new Chapter 4 section.

CITATIONS
    [1] stellarorion_program_proc/results/README.md - tree conventions.
    [2] stellarorion_program_proc/results/RUNS.md - run provenance.
    [3] Matplotlib Axes.imshow documentation, aspect='auto'.
    [4] stellarorion_program_proc/results/<tree>/validation_timeseries.csv -
        flight-history columns (cd, drag_sum_N, heat_load_jcm2, g_load).
    [5] stellarorion_program_proc/scripts/generate_field_panels.py,
        load_grid_dump() and render_grid_panels() panel 6 - CELLS row format
        and the reference-case mesh rendering that is reproduced here.
    [6] stellarorion_program_proc/scripts/plot_hiad_3d.py:67, read_surf() -
        authoritative reader for SPARTA HIAD_custom.surf profiles.
    [7] Matplotlib collections.PolyCollection documentation - cell edges.
"""

from __future__ import annotations

import csv
import sys
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import image as mpimg  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

FIG_DIR = Path(__file__).resolve().parent
REPO_ROOT = FIG_DIR.parent.parent.parent  # repo root (StellarOrion_HypersonicEdition)
RES = REPO_ROOT / "stellarorion_program_proc" / "results"
SCRIPTS_DIR = REPO_ROOT / "stellarorion_program_proc" / "scripts"

#  A6: the surf parser is the one in the results generator, not a local copy.
sys.dont_write_bytecode = True
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
from plot_hiad_3d import read_surf  # noqa: E402

#  Three real designs, in the order reference | Pass-1 | Pass-2 (A5).
FLIGHT_TREES = (
    ("00_reference/validation_timeseries.csv", "reference", "#1f4e79"),
    ("seeded_ga_campaign/elite1_seed42/validation_timeseries.csv",
     "Pass-1", "#c0392b"),
    ("seeded_ga_iteration2/dsmc_validation/validation_timeseries.csv",
     "Pass-2", "#228833"),
)
#  Curve columns of validation_timeseries.csv, one plate row each.
FLIGHT_ROWS = (
    ("cd", "(a) drag coefficient C_d"),
    ("drag_sum_N", "(b) total drag force [N]"),
    ("heat_load_jcm2", "(c) total heat load [J/cm2]"),
    ("g_load", "(d) deceleration load [g]"),
)

#  Reference-case field panels: only the overlaid body outlines change (A5).
FIELD_STEPS = (0, 500, 1500, 2200)
FIELD_TREE = "00_reference"
OUTLINE_TREES = (
    ("00_reference", "-", "reference", "#1f4e79"),
    ("seeded_ga_campaign/elite1_seed42", "--", "Pass-1", "#c0392b"),
    ("seeded_ga_iteration2/dsmc_validation", ":", "Pass-2", "#228833"),
)
#  Mask constants from generate_field_panels.py (MIN_PARTICLES, T_FLOOR,
#  T_CEIL). They define "sampled cell", not a numeric result, so A6 holds.
MIN_PARTICLES = 10
T_FLOOR = 50.0
T_CEIL = 6000.0

def _wrap(txt: str, width: int = 110) -> str:
    """Wrap each paragraph of ``txt`` so that no line overruns the canvas.

    WHY: at 6.2 pt on a 6.0 in plate only about 127 characters fit on one
    line, so a long provenance sentence used to be clipped at the right edge.
    """
    return "\n".join(line for para in txt.split("\n")
                     for line in textwrap.wrap(para, width=width))

INK = "#222222"
GREY = "#555555"


def load(rel: str):
    """Return the RGB array of ``results/<rel>``.

    AXIOM A3: a missing source raises FileNotFoundError.
    """
    path = RES / rel
    if not path.is_file():
        raise FileNotFoundError(f"source plot missing: {path}")
    return mpimg.imread(path)


def read_timeseries(rel: str) -> list[dict[str, str]]:
    """Read one validation_timeseries.csv into a list of string-keyed rows.

    Parameters:
        rel: path relative to ``results/``.

    Returns:
        Parsed CSV rows, in file order.

    Raises:
        FileNotFoundError: A3, the source CSV does not exist.
        RuntimeError: the file is a Git-LFS pointer or carries no data rows,
            so a blank curve can never be mistaken for a real result.

    WHY: the Git-LFS guard follows make_results_figs.py. A pointer file has a
    CSV-looking .csv name but no header row, and would silently plot nothing.
    """
    path = RES / rel
    if not path.is_file():
        raise FileNotFoundError(f"source timeseries missing: {path}")
    with path.open("r", encoding="utf-8") as fh:
        if fh.read(64).startswith("version https://git-lfs"):
            raise RuntimeError(f"Git-LFS pointer, not CSV data: {path}")
    with path.open("r", newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        raise RuntimeError(f"timeseries has no data rows: {path}")
    return rows


def load_grid_dump(rel: str) -> dict[str, list[float]]:
    """Parse one SPARTA ``grid.<step>.out`` into per-cell coordinate arrays.

    Parameters:
        rel: path relative to ``results/``.

    Returns:
        Dict with xlo/ylo/xhi/yhi (cell rectangles), n (particles per cell)
        and temp (cell temperature), all as parallel lists.

    Raises:
        FileNotFoundError: A3, the source dump does not exist.
        RuntimeError: no 11-token CELLS row was found (CITATION [5]).

    WHY: the CELLS token order is the dump declaration in in.hiad,
    ``id xlo ylo xhi yhi f_2[*] f_3[*] f_4[*]``, so parts[5] is n and
    parts[9] is T. A row of any other length is a header and is skipped.
    """
    path = RES / rel
    if not path.is_file():
        raise FileNotFoundError(f"source grid dump missing: {path}")
    cols: dict[str, list[float]] = {
        "xlo": [], "ylo": [], "xhi": [], "yhi": [], "n": [], "temp": [],
    }
    in_cells = False
    with path.open("r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if line.startswith("ITEM:"):
                in_cells = "ITEM: CELLS" in line
                continue
            if not in_cells:
                continue
            parts = line.split()
            if len(parts) != 11:
                continue
            try:
                vals = [float(p) for p in parts]
            except ValueError:
                continue
            cols["xlo"].append(vals[1])
            cols["ylo"].append(vals[2])
            cols["xhi"].append(vals[3])
            cols["yhi"].append(vals[4])
            cols["n"].append(vals[5])
            cols["temp"].append(vals[9])
    if not cols["n"]:
        raise RuntimeError(f"grid dump has no CELLS rows: {path}")
    return cols


def sampled_count(grid: dict[str, list[float]]) -> int:
    """Count cells that pass the particle/temperature sampling mask.

    Parameters:
        grid: parsed grid dump from ``load_grid_dump``.

    Returns:
        Number of cells with n >= MIN_PARTICLES and T_FLOOR < T < T_CEIL.

    Raises:
        None -- empty input yields 0 rather than an exception.

    WHY: the count printed in each field panel is recomputed from the dump
    (A6); the previous plate hard-coded "18879 / 18036 / 16585 / 16349".
    """
    return sum(
        1 for n, t in zip(grid["n"], grid["temp"])
        if n >= MIN_PARTICLES and T_FLOOR < t < T_CEIL
    )


def surf_profile(tree: str) -> tuple[list[float], list[float]]:
    """Read one tree's SPARTA surface profile as axial/radial point lists.

    Parameters:
        tree: results sub-directory holding ``HIAD_custom.surf``.

    Returns:
        (x_axial, r_radial) point lists.

    Raises:
        FileNotFoundError: A3, the surface file does not exist.
        RuntimeError: fewer than two usable points, i.e. no outline to draw.

    WHY: read_surf (CITATION [6]) is the authoritative reader; re-parsing the
    Points block locally would risk drifting from the SPARTA format contract.
    """
    path = RES / tree / "HIAD_custom.surf"
    pts = read_surf(str(path))
    if len(pts) < 2:
        raise RuntimeError(f"surface profile has fewer than 2 points: {path}")
    return [p[0] for p in pts], [p[1] for p in pts]


def flight_history_panel() -> None:
    """Render the 4-row x 3-column flight history from the three CSV trees.

    Parameters:
        None.

    Returns:
        None; writes ``figures/flight_history_panel.png``.

    Raises:
        FileNotFoundError / RuntimeError: propagated from read_timeseries when
            any of the three source CSVs is missing or unusable (A3).

    AXIOMS A5/A6: every curve comes from a tree's CSV; no value is hard-coded.
    THEORY T4: each row shares one y-axis across the three columns.
    """
    series = [(label, colour, read_timeseries(rel))
              for rel, label, colour in FLIGHT_TREES]
    steps = [float(r["step"]) for _, _, rows in series for r in rows]
    x_lo, x_hi = min(steps), max(steps)

    fig = plt.figure(figsize=(6.0, 8.1))
    gs = fig.add_gridspec(4, 3, left=0.115, right=0.990, top=0.900,
                          bottom=0.145, wspace=0.20, hspace=0.38)

    for r, (key, ylabel) in enumerate(FLIGHT_ROWS):
        values = [[float(row[key]) for row in rows] for _, _, rows in series]
        y_lo = min(min(v) for v in values)
        y_hi = max(max(v) for v in values)
        #  Defensive: a constant series would otherwise give an empty axis.
        if y_hi <= y_lo:
            y_hi = y_lo + 1.0
        #  A 5% pad keeps a flat clamped series (Pass-2 Cd = 3.0) from being
        #  drawn on top of the top spine, which reads as a clipped curve.
        pad = 0.05 * (y_hi - y_lo)
        y_lo -= pad
        y_hi += pad
        for c, ((_, colour, rows), ys) in enumerate(zip(series, values)):
            ax = fig.add_subplot(gs[r, c])
            ax.plot([float(row["step"]) for row in rows], ys, color=colour,
                    linewidth=1.0, marker="o", markersize=2.6)
            ax.set_xlim(x_lo, x_hi)
            ax.set_ylim(y_lo, y_hi)
            ax.grid(True, color="#E4E4E4", linewidth=0.6)
            ax.tick_params(labelsize=7.0, colors="#333333")
            ax.yaxis.set_major_locator(MaxNLocator(nbins=4))
            ax.xaxis.set_major_locator(MaxNLocator(nbins=4))
            if c == 0:
                ax.set_ylabel(ylabel, fontsize=7.4, color=INK)
            if r == 3:
                ax.set_xlabel("step", fontsize=7.4, color=INK)
            tag = f"({chr(97 + r)}{c + 1})"
            ax.text(0.012, 0.975, tag, transform=ax.transAxes, ha="left",
                    va="top", fontsize=7.2, fontweight="bold", color=INK,
                    bbox=dict(facecolor="white", edgecolor="none", pad=1.0,
                              alpha=0.9))

    for c, (_, label, _) in enumerate(FLIGHT_TREES):
        x = 0.115 + (c + 0.5) * (0.875 / 3)
        fig.text(x, 0.925, label, ha="center", va="bottom", fontsize=8.6,
                 color=INK)
    fig.text(0.5, 0.978, "Integrated flight history: reference, Pass-1 and "
             "Pass-2", ha="center", va="top", fontsize=9.4, color=INK)
    footer = (
        "Plotted from results/00_reference/validation_timeseries.csv "
        "(reference), results/seeded_ga_campaign/elite1_seed42/"
        "validation_timeseries.csv (Pass-1) and results/"
        "seeded_ga_iteration2/dsmc_validation/validation_timeseries.csv "
        "(Pass-2); no simulation was re-run. Rows: (a) drag coefficient, "
        "(b) total drag force, (c) total heat load, (d) deceleration load. "
        "Each row shares one y-axis across the three columns."
    )
    fig.text(0.015, 0.008, _wrap(footer), ha="left", va="bottom",
             fontsize=6.2, color="#333333", linespacing=1.4)
    fig.savefig(FIG_DIR / "flight_history_panel.png", dpi=300,
                facecolor="white")
    plt.close(fig)
    print("wrote flight_history_panel.png")


def field_development_strip() -> None:
    """Render the 2x2 reference-case mesh strip with three body outlines.

    Parameters:
        None.

    Returns:
        None; writes ``figures/field_development_strip.png``.

    Raises:
        FileNotFoundError / RuntimeError: propagated from load_grid_dump or
            surf_profile when a reference dump or any GA surface is missing.

    AXIOMS A5/A6: the cells stay reference-case; only the overlaid outlines
    are the three real designs, and every count comes from a grid dump.
    """
    profiles = [(tree, style, label, colour, surf_profile(tree))
                for tree, style, label, colour in OUTLINE_TREES]

    fig = plt.figure(figsize=(6.0, 3.60))
    #  Unlike the reused PNGs (whose y-labels were baked into the image), a
    #  matplotlib-drawn axes needs a real left margin for its tick labels and
    #  its ylabel: 0.015 clipped both at print size.
    gs = fig.add_gridspec(2, 2, left=0.090, right=0.995, top=0.880,
                          bottom=0.225, wspace=0.06, hspace=0.20)
    counts: list[int] = []
    for idx, step in enumerate(FIELD_STEPS):
        grid = load_grid_dump(f"{FIELD_TREE}/grid.{step}.out")
        counts.append(sampled_count(grid))
        ax = fig.add_subplot(gs[idx // 2, idx % 2])
        verts = [
            [(xo, yo), (xh, yo), (xh, yh), (xo, yh)]
            for xo, yo, xh, yh in zip(grid["xlo"], grid["ylo"],
                                     grid["xhi"], grid["yhi"])
        ]
        ax.add_collection(PolyCollection(verts, facecolors="none",
                                         edgecolors="0.25", linewidths=0.15))
        ax.set_xlim(min(grid["xlo"]), max(grid["xhi"]))
        ax.set_ylim(min(grid["ylo"]), max(grid["yhi"]))
        ax.set_aspect("equal")
        #  Equal-aspect box adjustment must not push the y-axis label to the
        #  right of the shrunken axes; the house layout keeps it on the left.
        ax.yaxis.set_label_position("left")
        ax.yaxis.tick_left()
        ax.tick_params(axis="y", left=True, right=False,
                       labelleft=True, labelright=False)
        for _, style, label, colour, (xs, rs) in profiles:
            ax.plot(xs, rs, color=colour, linestyle=style, linewidth=1.8,
                    solid_capstyle="round", dash_capstyle="round",
                    label=label, zorder=5)
        if idx == 0:
            #  Upper-left is empty flow domain; upper-right used to spill into
            #  the next panel's ylabel at this figure width.
            ax.legend(loc="upper left", fontsize=6.0, framealpha=0.92,
                      edgecolor="#555555", handlelength=1.8, borderpad=0.35,
                      labelspacing=0.30)
        ax.set_xlabel("axial x [m]", fontsize=7.0)
        ax.set_ylabel("radial y [m]", fontsize=7.0)
        ax.set_title(f"Computational mesh -- {FIELD_TREE}, step {step}",
                     fontsize=8.0, pad=5)
        #  WHY no per-panel stats line above the axes: at 6 in wide it
        #  collided with the panel title and with the suptitle. The cell and
        #  n>=10 counts are all carried once by the full-width footer below.
        ax.tick_params(labelsize=6.6)

    fig.text(0.5, 0.960,
             "Sampling of the reference case: cells holding at least ten "
             "particles", ha="center", va="top", fontsize=9.4, color=INK)
    footer = (
        "Steps 0/500/1500/2200; the cells are the reference case in all four "
        "panels, while the overlaid outlines are the three real designs: "
        "reference (00_reference), Pass-1 (seeded_ga_campaign/elite1_seed42) "
        "and Pass-2 (seeded_ga_iteration2/dsmc_validation); n>=10 counts "
        + " / ".join(str(c) for c in counts)
        + " (n = DSMC particles per cell)."
    )
    fig.text(0.015, 0.008, _wrap(footer), ha="left", va="bottom",
             fontsize=6.2, color="#333333", linespacing=1.4)
    fig.savefig(FIG_DIR / "field_development_strip.png", dpi=300,
                facecolor="white")
    plt.close(fig)
    print("wrote field_development_strip.png")


def plate(out_name: str, rows: list[list[tuple[str, str, str]]], *,
          figsize: tuple[float, float], suptitle: str, footer: str,
          col_titles: list[str] | None = None,
          row_titles: list[str] | None = None,
          top: float = 0.945, bottom: float = 0.115,
          wspace: float = 0.035, hspace: float = 0.16) -> None:
    """Render a grid of reused panels with provenance captions.

    Parameters:
        out_name: file name written into ``figures/``.
        rows: one list per row of ``(relative_path, cell_caption, panel_tag)``.
        figsize: figure size in inches.
        suptitle: figure title.
        footer: provenance and numbers, printed under the grid.
        col_titles: optional captions above each column.
        row_titles: optional captions left of each row.

    Raises:
        FileNotFoundError when any listed panel is absent (AXIOM A3).
    """
    n_rows = len(rows)
    n_cols = max(len(r) for r in rows)
    fig = plt.figure(figsize=figsize)
    gs = fig.add_gridspec(n_rows, n_cols, left=0.015, right=0.995, top=top,
                          bottom=bottom, wspace=wspace, hspace=hspace)

    for r, row in enumerate(rows):
        for c, (rel, caption, tag) in enumerate(row):
            ax = fig.add_subplot(gs[r, c])
            ax.imshow(load(rel), aspect="auto", interpolation="lanczos")
            ax.set_xticks([])
            ax.set_yticks([])
            for spine in ax.spines.values():
                spine.set_color("#BBBBBB")
                spine.set_linewidth(0.6)
            #  WHY the tag is drawn inside the panel corner: the cell caption
            #  alone does not tell the reader which tree a column belongs to
            #  when a row mixes both, and (a)/(b) tags are what the prose cites.
            if tag:
                ax.text(0.008, 0.985, tag, transform=ax.transAxes, ha="left",
                        va="top", fontsize=7.2, fontweight="bold", color=INK,
                        bbox=dict(facecolor="white", edgecolor="none", pad=1.2,
                                  alpha=0.9))
        if caption:
                ax.text(0.5, -0.055, caption, transform=ax.transAxes, ha="center",
                        va="top", fontsize=6.6, color=GREY)

    if col_titles:
        for c, title in enumerate(col_titles):
            x = 0.015 + (c + 0.5) * (0.980 / n_cols)
            fig.text(x, top + 0.026, title, ha="center", va="bottom",
                     fontsize=8.4, color=INK)
    if row_titles:
        for r, title in enumerate(row_titles):
            y = top - (r + 0.5) * ((top - bottom) / n_rows)
            fig.text(0.004, y, title, ha="center", va="center", rotation=90,
                     fontsize=6.8, color=INK)

    fig.text(0.5, 0.994, suptitle, ha="center", va="top", fontsize=9.4,
             color=INK)
    fig.text(0.015, 0.008, _wrap(footer), ha="left", va="bottom", fontsize=6.2,
             color="#333333", linespacing=1.4)
    fig.savefig(FIG_DIR / out_name, dpi=300, facecolor="white")
    plt.close(fig)
    print(f"wrote {out_name}")


def placeholder(out_name: str, title: str, lines: list[str], *,
                figsize: tuple[float, float] = (6.0, 2.6)) -> None:
    """Render an explicit missing-data placeholder.

    AXIOM A2: this is drawn ONLY for evidence the tree does not contain, and
    it says so in the figure itself.
    """
    fig = plt.figure(figsize=figsize)
    ax = fig.add_axes([0.03, 0.06, 0.94, 0.80])
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_facecolor("#F4F4F4")
    for spine in ax.spines.values():
        spine.set_color("#888888")
        spine.set_linewidth(1.0)
        spine.set_linestyle((0, (4, 3)))
    ax.text(0.5, 0.78, "FIGURE NOT AVAILABLE IN results/", ha="center",
            va="center", fontsize=10.0, fontweight="bold", color="#8A2B2B")
    ax.text(0.5, 0.60, title, ha="center", va="center", fontsize=8.6,
            color=INK)
    ax.text(0.5, 0.30, "\n".join(lines), ha="center", va="center",
            fontsize=7.2, color="#333333", linespacing=1.6)
    fig.savefig(FIG_DIR / out_name, dpi=300, facecolor="white")
    plt.close(fig)
    print(f"wrote {out_name}")


def main() -> int:
    """Build all plates and return a process status."""
    ref = "00_reference/plots/"

    flight_history_panel()

    plate(
        "heatflux_vs_x_panel.png",
        [[
            (ref + "vtu_heatflux_vs_x_step100.png", "", "(a)"),
            (ref + "vtu_heatflux_vs_x_step1000.png", "", "(b)"),
            (ref + "vtu_heatflux_vs_x_step2200.png", "", "(c)"),
        ]],
        #  WHY no per-panel file captions: at three panels across a 6 in canvas
        #  the filenames collided with the footer and with each other, and the
        #  footer already names the source pattern and the three steps.
        figsize=(6.0, 3.55),
        suptitle="Surface heat flux along the meridian",
        footer=("Reference-tree plots reused verbatim at steps 100, 1000 and 2200. "
                "Each panel uses its own y-axis limits, so panel heights are not "
                "directly comparable; no curve is rescaled within a panel. The "
                "shoulder carries the maximum and the aft face the minimum. The "
                "red dotted 'SC limit (2073 K)' line is the Sutton-Graves "
                "radiative-equilibrium limit evaluated at wall temperature "
                "T_w = 273 K and reads on the right-hand temperature axis."),
        bottom=0.255, hspace=0.05,
    )

    field_development_strip()

    plate(
        "geometry_3d_plate.png",
        [[
            ("99_shared/geometry/irve3_validation_3d_4views.png", "", ""),
            ("99_shared/geometry/optimized_topology_3d_4views.png", "", ""),
        ]],
        figsize=(6.0, 3.55),
        suptitle="Three-dimensional geometry, four views",
        footer=("Reused verbatim from results/99_shared/geometry/. This is the only three-dimensional view of "
                "the bodies in the thesis; Figure 4.14 gives the\nmeridional section and the envelope difference, "
                "and this plate shows the same geometry in the round."),
        bottom=0.145, hspace=0.05,
    )

    plate(
        "survivability_panel.png",
        [[
            (ref + "survivability_assessment.png", "", "(a)"),
            (ref + "T_surface_vs_step.png", "", "(b)"),
        ]],
        figsize=(6.0, 2.55),
        suptitle="Thermal survivability assessment of the reference TPS",
        #  WHY one short footnote: per-cell filename captions used to sit on the
        #  panel borders and collide with this footer at thesis print size.
        footer=("(a) computed surface temperature vs material limits; (b) surface-temperature history. "
                "Both exist only for the validated reference tree; the Pass-1 and Pass-2 designs carry "
                "no temperature time series, so their thermal evidence is the three-way per-ply "
                "comparison of Figure 4.27."),
        bottom=0.175, hspace=0.05,
    )

    plate(
        "ccd_sensitivity_panel.png",
        [[
            ("99_shared/bo_figures/ga_ccd_design.png", "", "(a)"),
            ("99_shared/bo_figures/ga_ccd_sensitivity.png", "", "(b)"),
        ]],
        figsize=(6.0, 2.55),
        suptitle="Central-composite design and parameter sensitivity of the GA objective",
        footer=("Reused verbatim from results/99_shared/bo_figures/. (a) is the CCD sample layout in the three "
                "design variables; (b) is the sensitivity of the\ncomposite cost to each variable, which is why "
                "the torus radius moved 33 % while the half-cone angle moved 2.3 %."),
        bottom=0.175, hspace=0.05,
    )

    plate(
        "kriging_denoise_panel.png",
        [[
            ("99_shared/kriging/kriging_denoise_step100.png", "", "(a)"),
            ("99_shared/kriging/kriging_noise_reduction_step100.png", "", "(b)"),
        ]],
        figsize=(6.0, 2.55),
        suptitle="DSMC stochastic noise and its kriging reduction",
        footer=("Reused verbatim from results/99_shared/kriging/ (step 100 shown; steps 0, 200 and 1000 are also "
                "archived). This is the evidence behind the\nclaim that the surface fields are noisy at the "
                "sampled state and that the optimisation used a smoothed surrogate."),
        bottom=0.175, hspace=0.05,
    )

    plate(
        "morphing_geometry_panel.png",
        [
            [("validation_optimized_round2/plots/geom_diameter_m_vs_step.png",
              "", "(a)"),
             ("validation_optimized_round2/plots/geom_nose_radius_m_vs_step.png",
              "", "(b)")],
            [("validation_optimized_round2/plots/geom_toroid_radius_m_vs_step.png",
              "", "(c)"),
             ("validation_optimized_round2/plots/geom_angle_deg_vs_step.png",
              "", "(d)")],
        ],
        figsize=(6.0, 4.2),
        suptitle="Shape morphing along the round-2 trajectory",
        footer=("Reused verbatim from results/validation_optimized_round2/plots/. The four design variables are "
                "logged at every step, so the geometric change reported in Section 4.14 is traceable step by "
                "step rather than quoted at two endpoints."),
        bottom=0.170, hspace=0.12,
    )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
