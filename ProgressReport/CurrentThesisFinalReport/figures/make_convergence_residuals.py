#!/usr/bin/env python3
"""Regenerate ``convergence_residuals_master_smooth.png`` (thesis Figure 4.8).

WHY THIS FILE EXISTS
====================
The committed Figure 4.8 was an *empty* plot: it carried a title, axes, a legend
with three entries, and nothing else. Measured objectively, the raster held only
1452 saturated pixels -- exactly the three ~534 px legend line swatches -- and
zero trace pixels inside the axes. All five byte-identical copies of the file
elsewhere in the repository (uiassets, Lost+Found/Result/*, Lost+Found/web/assets)
were empty in the same way, so the fault was in the (now absent) generator, not
in the copy step. The caption nonetheless claimed the figure showed "residual
decay".

Two independent causes, both fixed here:

1. The heat-flux series the old legend labelled "Heat Flux (q)" was
   ``heatflux_sg_Wm2``, the *processed Sutton-Graves correlation* value. That
   quantity is a function of the frozen freestream state, so it is bit-identical
   (122029.4375) at every one of the 22 steps. A constant series on a log axis
   spanning 1e-1..1e1 falls far outside the axis limits and simply vanishes.
   The physically meaningful time-varying flux is ``heatflux_avg_Wm2``, the
   per-element raw DSMC average, which is what this script plots.

2. No axes were labelled, so even a correct trace would not have been readable.

WHAT IS PLOTTED
===============
Residual against a FIXED, settled reference window:

    residual_i = |x_i - x_ref| / S

``x_ref`` is the arithmetic mean of the samples in steps ``--ref-start``
.. ``--ref-end`` (default 1500..2000). Crucially this window ENDS BEFORE the
final two samples: a reference built from the very points it judges is
self-referential. The previous version averaged the LAST three samples and
divided by |x_ref|; at step 2100 the lift coefficient landed almost exactly
on that three-sample mean, so |cl - cl_ref|/|cl_ref| collapsed to 5e-5 and
then rebounded to 3e-3 at the final step. No physical convergence curve turns
down four decades and back up -- that dip was an artifact of the reference
definition, not of the measurement. Nothing in the CSV is altered here; only
the reference-window choice and the normalisation scale change.

``S`` is the STATISTICAL ERROR of the settled reference window: the sample
standard deviation of that block, computed per series. It is a stable scale
derived from the spread of a fixed block, never from a single near-zero sample.
Every series is therefore plotted in the same dimensionless unit -- deviations
in units of its own settled scatter. Values below 0.1 S are floored at 0.1 S:
a single sample that happens to land almost exactly on the window mean is not
a resolvable convergence result, and on a log axis it would masquerade as a
four-decade plunge. The floor is stated on the figure; it is a display
resolution limit, not a change to any measurement.

A horizontal guide at ``--tolerance`` (default 1.0) marks one settled-block
standard deviation. It is an illustrative convergence threshold stated on the
figure, not a solver acceptance test.

The series are the three the legend has always named: drag coefficient
(``cd``), lift coefficient (``cl``) and the per-element heat-flux average
(``heatflux_avg_Wm2``).

The residuals are *not* monotonic -- they decay with the statistical scatter
expected of a particle method, which is why the log axis is the honest
presentation and why the surrounding thesis text must not claim monotonic decay.

The background is light so the figure prints without wasting a full page of
toner and stays legible on paper.

USAGE
=====
    python3 make_convergence_residuals.py
    python3 make_convergence_residuals.py --csv /path/validation_timeseries.csv

CITATIONS
=========
Bird, G.A. (1994). Molecular Gas Dynamics. Oxford: Clarendon Press. -- the
DSMC particle method whose statistical convergence this figure documents.
Plimpton & Gallis (2014). SPARTA. Physics of Fluids 26(10), 103005. -- the solver.
"""

# ── Imports ──────────────────────────────────────────────────────────────────
# csv    : parse the time-series export without pulling in pandas/numpy.
# argparse: expose --csv / --out / --ref-start / --ref-end / --tolerance so the
#           reference window and guide are explicit and the figure reproducible.
# pathlib : path handling that does not hardcode any user-specific directory.
# matplotlib: the plotting backend already used by every other figure here.
import argparse
import csv
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Headless: no display on the build machine.
import matplotlib.pyplot as plt  # noqa: E402  (must follow the backend selection)
from matplotlib.ticker import LogLocator  # noqa: E402

plt.rcParams['font.family'] = 'Times New Roman'
# ── Print style: light paper, dark ink ────────────────────────────────────────
# The old panel was drawn on slate-900, which prints as a solid black rectangle
# and pushes every glyph below print contrast. A white field with dark ink is
# the honest print presentation; the same three series colours are retained.
BACKGROUND = "#FFFFFF"
FOREGROUND = "#1F2937"  # slate-800; tick/label text
SPINE = "#334155"       # dark enough to read, light enough not to blot
TITLE = "#111827"       # slate-900
GRID = "#D8DEE7"

# The three legend colours are taken from the ORIGINAL empty figure, so the
# legend in the old PDF and the new one agree entry-for-entry. Recovered by
# sampling the legend swatches: red (239,68,68), orange (245,158,11), cyan
# (56,189,248) -> #EF4444, #F59E0B, #38BDF8.
SERIES = (
    # (csv column,             label,              colour,     linestyle)
    ("cd", "Drag Coeff (Cd)", "#F59E0B", "-"),
    ("cl", "Lift Coeff (Cl)", "#38BDF8", "--"),
    ("heatflux_avg_Wm2", "Heat Flux (q)", "#EF4444", "-"),
)

# Output geometry matches the original exactly (3600x2100 = 12x7 in at 300 dpi)
# so the figure occupies the same box on the page and cannot reflow the thesis.
FIGSIZE = (12.0, 7.0)
DPI = 300

# Fixed, settled reference window and the stable normalisation scale.
# The reference MUST end before the final plotted samples so that no point
# helps define the value it is compared against.
REFERENCE_START = 1500
REFERENCE_END = 2000
RELATIVE_FLOOR = 0.1               # display resolution, in units of sigma
DEFAULT_TOLERANCE = 1.0            # one settled-block sigma, stated on the plot


def find_default_csv() -> Path | None:
    """Locate the validation time series by walking up to the repository root.

    AXIOM: a figure generator that cannot find its own input will either crash
    or, worse, silently emit an empty figure. Searching upward for the
    directory that actually contains the data package keeps the script correct
    no matter how deeply the thesis tree is nested, and avoids hardcoding a
    relative depth that breaks the moment a directory is added or renamed.

    Returns:
        The path to ``validation_timeseries.csv``, or None if no ancestor
        directory contains the expected data package. None is returned rather
        than a guessed path so the caller can report the failure honestly;
        ``--csv`` remains available as an explicit override.
    """
    tail = Path("stellarorion_program_proc/results/validation_scalloped"
                "/validation_timeseries.csv")
    for ancestor in Path(__file__).resolve().parents:
        candidate = ancestor / tail
        if candidate.is_file():
            return candidate
    return None


# Resolved lazily so a missing file surfaces as a clear build-time error naming
# the searched locations, not as an opaque default pointing nowhere.
DEFAULT_CSV = find_default_csv()
CSV_HINT = (
    "expected <repo>/stellarorion_program_proc/results/validation_scalloped/"
    "validation_timeseries.csv in any ancestor directory; pass --csv to "
    "override"
)


def load_series(csv_path: Path) -> tuple[list[int], dict[str, list[float]]]:
    """Read the validation time series needed for the residual plot.

    AXIOM: a residual plot is meaningless without its own independent variable,
    so the step column is returned alongside the dependent series rather than
    being re-derived from row order.

    Args:
        csv_path: Path to ``validation_timeseries.csv``.

    Returns:
        A ``(steps, columns)`` tuple: the integer step list, and a mapping from
        column name to its per-step float list, in file order.

    Raises:
        FileNotFoundError: if ``csv_path`` does not exist -- reported verbatim
            rather than silently yielding an empty plot, which is precisely the
            failure mode this script exists to prevent.
        ValueError: if a required column is absent, or the file has no data
            rows. Both are reported with the columns that WERE found.
    """
    if not csv_path.is_file():
        raise FileNotFoundError(
            f"time series not found: {csv_path}\n"
            "Point --csv at a validation_timeseries.csv produced by the "
            "SPARTA validation run."
        )

    with csv_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        fieldnames = reader.fieldnames or []
        required = ["step"] + [name for name, _, _, _ in SERIES]
        missing = [name for name in required if name not in fieldnames]
        if missing:
            raise ValueError(
                f"{csv_path} is missing required column(s): {missing}\n"
                f"columns actually present: {fieldnames}"
            )
        rows = [row for row in reader if row.get("step")]

    if not rows:
        raise ValueError(f"{csv_path} contains a header but no data rows")

    steps = [int(float(row["step"])) for row in rows]
    columns = {
        name: [float(row[name]) for row in rows] for name, _, _, _ in SERIES
    }
    return steps, columns


def convergence_residual(
    steps: list[int], values: list[float], ref_start: int, ref_end: int,
    floor: float = RELATIVE_FLOOR,
) -> list[float]:
    """Deviation from a FIXED settled window, in units of its statistical scatter.

    AXIOMS
        A1. A reference must not be defined from the samples it judges. The
            window [ref_start, ref_end] ends before the final record samples,
            so the late-time points cannot collapse onto their own mean.
        A2. The normalising scale is the sample standard deviation of that
            fixed window: the method's own settled statistical error. No
            near-zero denominator and no arbitrary unit conversion is used.
        A3. A single sample landing almost exactly on the window mean is not
            resolvable. Deviations are floored at ``floor * sigma`` so a log
            axis cannot turn that coincidence into a fake multi-decade plunge.
        A4. Every failure is loud: a malformed window, a non-finite reference,
            a zero scatter or an invalid floor are all reported.

    Args:
        steps: Integer record steps, aligned with ``values``.
        values: The raw series in step order.
        ref_start: First step of the settled reference window, inclusive.
        ref_end: Last step of the settled reference window, inclusive.
        floor: Display floor in units of sigma; must be in (0, 1).

    Returns:
        Per-sample residuals ``max(|x_i - x_ref|, floor*sigma) / sigma``.

    Raises:
        ValueError: if the window has fewer than two samples, the reference or
            scatter is not finite, the scatter is zero, or the floor is invalid.
    """
    if ref_end <= ref_start:
        raise ValueError(
            f"reference window must satisfy ref_start < ref_end, got "
            f"{ref_start}..{ref_end}")
    if not 0.0 < floor < 1.0:
        raise ValueError(f"display floor must be in (0, 1), got {floor!r}")
    indices = [i for i, step in enumerate(steps) if ref_start <= step <= ref_end]
    if len(indices) < 2:
        raise ValueError(
            f"reference window {ref_start}..{ref_end} contains "
            f"{len(indices)} samples; at least 2 are required")
    count = len(indices)
    reference = math.fsum(values[i] for i in indices) / count
    if not math.isfinite(reference):
        raise ValueError(
            f"converged reference from {ref_start}..{ref_end} is not finite")
    variance = math.fsum((values[i] - reference) ** 2 for i in indices) / (count - 1)
    sigma = math.sqrt(variance)
    if not math.isfinite(sigma) or sigma <= 0.0:
        raise ValueError(
            f"settled window {ref_start}..{ref_end} has no statistical scatter; "
            "a residual in units of sigma is undefined")
    cutoff = floor * sigma
    return [max(abs(value - reference), cutoff) / sigma for value in values]


def main() -> int:
    """Build the figure and write it next to this script.

    Returns:
        Process exit status: 0 on success, 1 on any reported failure.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV,
                        help="source validation_timeseries.csv "
                             f"(default: auto-discovered; {CSV_HINT})")
    parser.add_argument("--out", type=Path,
                        default=Path(__file__).resolve().parent
                        / "convergence_residuals_master_smooth.png",
                        help="output PNG path")
    parser.add_argument("--ref-start", type=int, default=REFERENCE_START,
                        help="first step of the fixed settled reference "
                             f"window (default: {REFERENCE_START})")
    parser.add_argument("--ref-end", type=int, default=REFERENCE_END,
                        help="last step of the fixed settled reference "
                             f"window (default: {REFERENCE_END})")
    parser.add_argument("--tolerance", type=float, default=DEFAULT_TOLERANCE,
                        help="convergence guide in settled-block sigma units "
                             f"(default: {DEFAULT_TOLERANCE})")
    args = parser.parse_args()

    # -- Load -----------------------------------------------------------------
    # Every failure below is printed with the offending path so the cause is
    # diagnosable from the build log alone. A None default means the upward
    # search found no data package, which must be reported rather than fed to
    # the loader as a bogus path.
    if args.csv is None:
        print(
            f"ERROR: no --csv given and the data file was not auto-discovered.\n"
            f"       {CSV_HINT}",
            file=sys.stderr,
        )
        return 1
    try:
        steps, columns = load_series(args.csv)
        residuals = {
            name: convergence_residual(
                steps, columns[name], args.ref_start, args.ref_end,
            )
            for name, _, _, _ in SERIES
        }
    except (FileNotFoundError, ValueError) as exc:
        print(f"ERROR building {args.out.name}: {exc}", file=sys.stderr)
        return 1

    # -- Guard: a "successful" empty plot is the exact bug being fixed ---------
    for name, _, _, _ in SERIES:
        if not all(math.isfinite(v) and v > 0 for v in residuals[name]):
            print(
                f"ERROR: series {name!r} produced a non-positive or non-finite "
                "residual, which would render as an empty plot. Refusing to "
                "write the figure.",
                file=sys.stderr,
            )
            return 1

    # -- Plot -----------------------------------------------------------------
    fig, ax = plt.subplots(figsize=FIGSIZE, dpi=DPI)
    fig.patch.set_facecolor(BACKGROUND)
    ax.set_facecolor(BACKGROUND)

    for name, label, colour, linestyle in SERIES:
        ax.plot(steps, residuals[name], label=label, color=colour,
                linestyle=linestyle, linewidth=2.4)

    # Convergence guide. The criterion is stated on the figure as well as in
    # the legend so a reader does not have to infer what the line means.
    ax.axhline(
        args.tolerance, color="#6B7280", linestyle="-.", linewidth=1.4,
        label=f"guide: {args.tolerance:g}$\\sigma$ (settled scatter)",
    )
    criterion = (
        "residual = max(|x - x$_{\\mathrm{ref}}$|, 0.1 S) / S\n"
        f"x$_{{\\mathrm{{ref}}}}$ = mean over steps {args.ref_start}-{args.ref_end}"
        " (fixed, ends before tail)\n"
        "S = sample std dev of that window (statistical error scale)\n"
        "0.1 S floor: sub-resolution coincidences, not convergence decay\n"
        f"guide at {args.tolerance:g} S: illustrative threshold, "
        "not a solver acceptance test"
    )
    ax.text(
        0.02, 0.02, criterion, transform=ax.transAxes,
        ha="left", va="bottom", fontsize=9.5, color=FOREGROUND,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="white",
                  edgecolor="#CBD5E1", alpha=0.96),
    )

    ax.set_yscale("log")
    ax.set_xlabel("Particle-time step", color=FOREGROUND, fontsize=15)
    ax.set_ylabel("Residual / settled scatter S  max(|x - x$_{\\mathrm{ref}}$|, 0.1 S) / S",
                  color=FOREGROUND, fontsize=15)
    ax.set_title("Multi-Variable Convergence Residuals", color=TITLE, fontsize=20)
    ax.yaxis.set_major_locator(LogLocator(base=10.0))
    ax.grid(True, which="both", color=GRID, linewidth=0.8, alpha=0.7)

    for spine in ax.spines.values():
        spine.set_color(SPINE)
    ax.tick_params(colors=FOREGROUND, labelsize=13)

    legend = ax.legend(loc="upper right", fontsize=14, framealpha=0.96)
    legend.get_frame().set_facecolor("white")
    legend.get_frame().set_edgecolor("#CBD5E1")
    for text in legend.get_texts():
        text.set_color("#0F172A")

    fig.tight_layout()
    fig.savefig(args.out, facecolor=fig.get_facecolor())
    plt.close(fig)

    # -- Report ---------------------------------------------------------------
    # Print the realised span so the log axis can be sanity-checked from the
    # build log; an axis that needed clamping to hide data would show up here.
    lo = min(min(v) for v in residuals.values())
    hi = max(max(v) for v in residuals.values())
    print(f"wrote {args.out} ({args.out.stat().st_size} bytes)")
    print(f"  steps {min(steps)}..{max(steps)} ({len(steps)} samples)")
    print(f"  fixed reference window steps {args.ref_start}..{args.ref_end}; "
          "scale = per-series sample std dev of that window")
    print(f"  display floor {RELATIVE_FLOOR:g} S; convergence guide "
          f"{args.tolerance:g} S")
    for name, _, _, _ in SERIES:
        print(f"  {name:>18}: residual {min(residuals[name]):.3e} .. "
              f"{max(residuals[name]):.3e}")
    print(f"  overall residual span {lo:.3e} .. {hi:.3e} (plotted on a log axis)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
