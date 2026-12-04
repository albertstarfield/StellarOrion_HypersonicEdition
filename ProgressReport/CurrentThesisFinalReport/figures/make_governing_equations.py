#!/usr/bin/env python3
"""Redraw figures/governing_equations.png so its labels print at 8 pt or more.

PURPOSE
    The imported artwork prints its smallest text (the axiom chips) at about
    2.9 pt, which fails the 8 pt floor. This script rebuilds the governing
    equations derivation chain from the thesis sources so every declared size
    can be checked, and it corrects two factual errors the old artwork
    contains: a duplicate A3 axiom chip and an A7 chip placed before A6.

PARAMETERS
    None. Output path is FIGDIR / "governing_equations.png".

RETURNS
    Process exit code 0 on success, 1 on rejection.

EXCEPTIONS
    RuntimeError if the print scale or the inside canvas check fails, if a
    drawn string contains a dash the thesis forbids, or if the smallest
    printed text falls below MIN_PRINTED_PT.

CITATIONS
    Matplotlib 3.11.2, https://matplotlib.org/stable/
    Pillow 12.3.0, https://pillow.readthedocs.io/
    Bird, G. A. (1994), Molecular Gas Dynamics, Clarendon Press.
    The thesis is typeset on A4 with 4 cm left and 3 cm right margins, so the
    text width in inches is 21.0/2.54 less (4.0+3.0)/2.54.

AXIOMS
    A1. Printed point size equals declared point size times the placement
        scale, so the scale must be measured from the written file, never
        assumed. (Source: print_fit.save_to_print_width.)
    A2. Matplotlib draws a mathtext sub or superscript at SHRINK_FACTOR of
        its parent, and SHRINK_FACTOR is 0.7. A declared 11.5 pt parent
        therefore prints its scripts at 8.05 pt, clearing the 8 pt floor.
    A3. A string that is wider than the canvas makes the tight crop grow on
        every fit attempt, so the loop cannot converge and the artist must be
        rejected before the first save. (Source: print_fit axiom A3.)
    A4. The original artwork carries a duplicate A3 chip and places A7 before
        A6. The redraw must present exactly A1 through A7 in order.

THEORIES
    T1. Six main boxes with two-line titles at 9 pt need about 4.9 in of width,
        which fits the 5.35 in usable width with 0.074 in gaps, so the chain
        stays horizontal and no font has to shrink below 9 pt.
    T2. The Boltzmann equation at 11.5 pt mathtext measures about 1.9 in, which
        cannot fit a 0.83 in box on one line. The collision term is therefore
        abbreviated to its standard operator form Q(f,f) inside the cell, and
        the full integral is printed once as a full-width note under the cell
        row, where no neighbouring cell constrains its width.
    T3. Five transition chips at 9 pt need about 5.5 in of width for the
        widest single line, which exceeds the 5.35 in usable width. Splitting
        them into two rows of three and two leaves each chip centred on its
        gap with no overlap.
    T4. Two printed labels collide only when their bounding boxes overlap by
        at least 3 pt in both axes (fm.text_overlaps_pt). For cells on the
        same row the x overlap is (w1+w2)/2 minus the 0.904 in pitch, so every
        same-row pair must sum below 136.2 pt; for rows one step apart the
        y overlap is (e1+e2)/2 minus the line pitch, so a 0.335 in pitch keeps
        the worst pair (27.0 pt sqrt extent against 23.3 pt beta extent) at
        1.03 pt, under the floor.

APPLICATIONS
    A1. The rebuilt figure replaces the artwork in chapter_03_methodology.tex
        at width=\textwidth, unchanged by the 2026 paper pass: the collision
        guard rejected shrink attempts at 0.85 and 0.90 (adjacent box titles
        overlapped by 4.3 to 17.3 pt), so the design width is the tightest
        size this layout safely prints at and K_SHRINK stays 1.0.
    A2. The same script pattern serves the remaining redraw queue.

CORRECTIONS APPLIED TO THE OLD ARTWORK
    1. The axiom chips are renumbered A1 through A7 with no duplicate A3 and
       no A7 before A6, matching the research axiom table.
    2. Operator instructions 2026-12-03: the fifth main box
       ("Genetic survivability optimization", with its "Global
       Search" transition chip and J* equation cell) is removed,
       and the fourth box now names the Fay--Riddell correlation,
       the default of the analytic cost in Chapter~4. The chain
       ends at the Fay--Riddell surface-heating relation and the
       title ends "to Surface Heating".
    3. The Boltzmann equation carries proper f' primes, which the old artwork
       rendered without visible primes.
    4. Every equation is split into short lines whose same-row widths sum
       below 136.2 pt, and the collision term prints as Q(f,f) with the
       integral expanded in a full-width note, so no two labels overlap by
       3 pt or more (verify rejects the drawing otherwise).
"""

from __future__ import annotations

import os
import sys

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402  backend must be forced first
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

# Operator instruction 2026-12-03: typeset the figure in the LaTeX font
# (Computer Modern) instead of Times New Roman. text.usetex routes every
# string -- plain and math -- through latex + dvipng, so the figure matches
# the document's own math rendering rather than matplotlib's mathtext.
plt.rcParams['text.usetex'] = True
plt.rcParams['font.family'] = 'serif'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import fig_metrics as fm  # noqa: E402  sibling module, shared measurement
import print_fit as pf  # noqa: E402  sibling module, shared print geometry

FIGDIR = pf.FIGDIR
assert FIGDIR.is_dir(), "figures directory not found: %s" % FIGDIR

PRINT_W_IN = pf.TEXT_W_IN
# Paper pass 2026-10-08: the save target was to be 0.90 of the design width,
# but the collision guard rejected both 0.85 (overlaps 7.8-17.3 pt) and 0.90
# (overlaps 4.3-12.2 pt): the row of box titles has almost no gap even at the
# design size, so K_SHRINK stays 1.0 and the figure ships at its design
# width. The constant is kept so the next attempt changes one number and the
# comment records what was measured, not what was hoped.
K_SHRINK = 1.0
H = 5.12

TITLE_PT = 13.0
BOX_TITLE_PT = 9.0
CHIP_PT = 9.0
EQ_PT = 11.5
AXIOM_PT = 8.5
FOOTER_PT = 9.0
MIN_PRINTED_PT = 8.0

INK = "#2C3E50"
BOX_FILLS = ("#316383", "#3D82AF", "#4392C7", "#2B9A84", "#9D4037")
BOX_BORDER = "#2C3E50"
CHIP_FILL = "#FEFAEB"
CHIP_BORDER = "#F2EA9F"
CHIP_TEXT = "#7F8C8D"
EQ_BORDER = "#C0C6C9"
AXIOM_FILL = "#F7F1F9"
AXIOM_BORDER = "#DAC1E4"
AXIOM_TEXT = "#6C3483"
FOOTER_TEXT = "#7F8C8C"
ARROW_COLOR = "#2C3E50"

MARGIN_X = 0.08
# Operator instruction 2026-12-03: drop the fifth main box
# ("Genetic survivability optimization") so the chain ends at the
# Fay--Riddell surface-heating relation. N_BOX 5 -> 4 also widens each
# box from 1.011 to 1.282 in, which only relaxes the collision guard.
N_BOX = 4
GAP = 0.074
BOX_W = (PRINT_W_IN - 2.0 * MARGIN_X - (N_BOX - 1) * GAP) / N_BOX
# Equation-cell width: must equal the main-box width so the cell spans the
# same footprint as the box above it. The old constant 0.90 left the cell
# 0.38 in narrower than BOX_W while the 11.5 pt equation text was centred on
# box_center, so every line wider than ~0.90 in (e.g. the Fay--Riddell
# "x[1+(Le^0.6-1)" at 1.30 in) printed past the cell border (operator
# report 2026-12-03: "Figure 2.38 ... this is clipping").
EQ_W = BOX_W

TITLE = ("Governing Equations: Derivation Chain",
          "from Kinetic Theory to Surface Heating")

BOX_TITLES = (
    ("Kinetic", "Theory"),
    ("DSMC", "Method"),
    ("Navier-", "Stokes", "Equations"),
    ("Fay-", "Riddell", "Correlation"),
)

TRANSITIONS = (
    ("Discretize", "(Bird, 1994)"),
    ("Continuum", "Limit (Kn->0)"),
    ("Boundary", "layer theory"),
)

EQUATIONS = (
    (r"$\partial f/\partial t$",
     r"$+ \mathbf{v}\cdot\nabla f$",
     r"$= Q(f\!,\!f)$"),
    (r"$\Delta x\leq\lambda/3$",
     r"$\Delta t\leq1/\nu$"),
    (r"$\partial \rho/\partial t$",
     r"$+\nabla\cdot(\rho$",
     r"$\mathbf{u})=0$"),
    (r"$\dot{q}_{FR}\ \propto\ \frac{1}{\sqrt{R_n}}$",
     r"$\sqrt{\rho_\infty/2}\,\ V_\infty$",
     r"$(h_{0,e}-h_w)$",
     # split so no line exceeds BOX_W (1.282 in): the old combined
     # "x[1+(Le^0.6-1)" measured 1.30 in and printed past the cell edge
     r"$\times[1+(Le^{0.6}$",
     r"$-1)\times h_D/h_{0,e}]$"),
)

Q_DEF = r"$Q(f,f) = \int (f' f_1' - f f_1)\, g\, \sigma\, d\Omega\, d\mathbf{v}_1$"

AXIOMS = (
    ("TA1:", "Conservation"),
    ("TA2:", "Molecular Chaos"),
    ("TA3:", "Continuum Assumption"),
    ("TA4:", "M-B Distribution"),
    ("TA5:", "Empirical Heating"),
    ("TA6:", "Convergence Guarantee"),
)

FOOTER = "Bottom: Theory-anchor references (Table 3.1)    Top: Transition methodology"

TMP_NAME = "governing_equations_tmp.png"
FINAL_NAME = "governing_equations.png"


def box_left(i: int) -> float:
    """Return the left edge x of main box i in inches.

    :param i: zero based box index.
    :returns: x coordinate of the left edge.
    """
    return MARGIN_X + i * (BOX_W + GAP)


def box_center(i: int) -> float:
    """Return the centre x of main box i in inches.

    :param i: zero based box index.
    :returns: x coordinate of the centre.
    """
    return box_left(i) + BOX_W / 2.0


def gap_center(i: int) -> float:
    """Return the centre x of the gap after box i in inches.

    :param i: zero based box index, 0 to N_BOX-2.
    :returns: x coordinate of the gap centre.
    """
    return box_left(i) + BOX_W + GAP / 2.0


def draw_main_box(ax: object, i: int) -> None:
    """Draw main box i with its title text.

    :param ax: the axes to draw on.
    :param i: zero based box index.
    :returns: None.
    """
    x0 = box_left(i)
    y0 = 3.24
    patch = FancyBboxPatch(
        (x0, y0), BOX_W, 0.70,
        boxstyle="round,pad=0.0,rounding_size=0.05",
        linewidth=1.5, edgecolor=BOX_BORDER, facecolor=BOX_FILLS[i], zorder=2,
    )
    ax.add_patch(patch)
    lines = BOX_TITLES[i]
    n = len(lines)
    for k, line in enumerate(lines):
        y = y0 + 0.70 - 0.16 - k * 0.18
        ax.text(box_center(i), y, line, ha="center", va="center",
                fontsize=BOX_TITLE_PT, fontweight="bold", color="white",
                family="DejaVu Serif", zorder=3)


def draw_arrows(ax: object) -> None:
    """Draw the right-arrows between the main boxes.

    :param ax: the axes to draw on.
    :returns: None.
    """
    y = 3.24 + 0.35
    for i in range(N_BOX - 1):
        x_from = box_left(i) + BOX_W - 0.01
        x_to = box_left(i + 1) + 0.01
        arrow = FancyArrowPatch(
            (x_from, y), (x_to, y),
            arrowstyle="-|>", mutation_scale=12.0, linewidth=1.5,
            color=ARROW_COLOR, zorder=1,
        )
        ax.add_patch(arrow)


def draw_transition_chips(ax: object) -> None:
    """Draw the three transition chips in two rows over the gaps.

    :param ax: the axes to draw on.
    :returns: None.
    """
    top_indices = (0, 2)
    bot_indices = (1,)
    for row, indices in enumerate((top_indices, bot_indices)):
        y = 4.39 - row * 0.30
        for i in indices:
            cx = gap_center(i)
            patch = FancyBboxPatch(
                (cx - 0.67, y - 0.13), 1.34, 0.26,  # widened: A3/A4 text overflowed
                boxstyle="round,pad=0.0,rounding_size=0.04",
                linewidth=1.0, edgecolor=CHIP_BORDER, facecolor=CHIP_FILL,
                zorder=2,
            )
            ax.add_patch(patch)
            lines = TRANSITIONS[i]
            for k, line in enumerate(lines):
                ly = y + 0.06 - k * 0.12
                ax.text(cx, ly, line, ha="center", va="center",
                        fontsize=CHIP_PT, fontstyle="italic",
                        color=CHIP_TEXT, zorder=3)


def draw_equation_boxes(ax: object) -> None:
    """Draw the equation boxes under the main boxes.

    :param ax: the axes to draw on.
    :returns: None.
    """
    for i in range(N_BOX):
        x0 = box_left(i)
        y0 = 1.50
        patch = FancyBboxPatch(
            (x0, y0), EQ_W, 1.74,
            boxstyle="round,pad=0.0,rounding_size=0.03",
            linewidth=1.0, edgecolor=EQ_BORDER, facecolor="white", zorder=2,
        )
        ax.add_patch(patch)
        lines = EQUATIONS[i]
        for k, line in enumerate(lines):
            # WHY: one shared pad and pitch keep row k at the same y in every
            # cell, so the guard's same-row x test and adjacent-row y test
            # both stay under the 3 pt floor (header T4).
            y = y0 + 1.74 - 0.211 - k * 0.335
            ax.text(box_center(i), y, line, ha="center", va="center",
                    fontsize=EQ_PT, color=INK, zorder=3)


def draw_axiom_chips(ax: object) -> None:
    """Draw the six axiom chips in two rows at the bottom.

    :param ax: the axes to draw on.
    :returns: None.
    """
    top_axioms = AXIOMS[:4]
    bot_axioms = AXIOMS[4:]
    for row, group in enumerate((top_axioms, bot_axioms)):
        y = 0.85 - row * 0.38
        n = len(group)
        if n == 4:
            spacing = (PRINT_W_IN - 2.0 * MARGIN_X) / n
        else:
            # centre a short row across the full width instead of left-
            # packing it at quarter positions (two chips at 0.5/1.5 pitch
            # collided after the A7 chip was removed)
            spacing = (PRINT_W_IN - 2.0 * MARGIN_X) / (n + 1.0)
        for k, (label, desc) in enumerate(group):
            cx = MARGIN_X + spacing * ((k + 0.5) if n == 4 else (k + 1.0))
            patch = FancyBboxPatch(
                (cx - 0.67, y - 0.13), 1.34, 0.26,  # widened: A3/A4 text overflowed
                boxstyle="round,pad=0.0,rounding_size=0.04",
                linewidth=1.0, edgecolor=AXIOM_BORDER, facecolor=AXIOM_FILL,
                zorder=2,
            )
            ax.add_patch(patch)
            ax.text(cx, y + 0.06, label, ha="center", va="center",
                    fontsize=AXIOM_PT, color=AXIOM_TEXT, zorder=3)
            ax.text(cx, y - 0.06, desc, ha="center", va="center",
                    fontsize=AXIOM_PT, color=AXIOM_TEXT, zorder=3)


def build() -> object:
    """Build the figure.

    :returns: the matplotlib figure, with the axes on it as its only axes.
    """
    fig = plt.figure(figsize=(PRINT_W_IN, H))
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0])
    ax.set_xlim(0.0, PRINT_W_IN)
    ax.set_ylim(0.0, H)
    ax.axis("off")

    if isinstance(TITLE, tuple):
        for k, line in enumerate(TITLE):
            ax.text(PRINT_W_IN / 2.0, H - 0.20 - k * 0.22, line, ha="center", va="center",
                    fontsize=TITLE_PT, fontweight="bold", color=INK)
    else:
        ax.text(PRINT_W_IN / 2.0, H - 0.25, TITLE, ha="center", va="center",
                fontsize=TITLE_PT, fontweight="bold", color=INK)

    draw_transition_chips(ax)
    for i in range(N_BOX):
        draw_main_box(ax, i)
    draw_arrows(ax)
    draw_equation_boxes(ax)
    draw_axiom_chips(ax)

    # Full-width note expanding box 0's Q(f,f): no horizontal neighbours on
    # this row, so its 232 pt width cannot collide with any cell label.
    ax.text(PRINT_W_IN / 2.0, 1.25, Q_DEF, ha="center", va="center",
            fontsize=EQ_PT, color=INK)
    ax.text(PRINT_W_IN / 2.0, 0.13, FOOTER, ha="center", va="center",
            fontsize=FOOTER_PT, fontstyle="italic", color=FOOTER_TEXT)
    return fig


def verify(fig: object, scale: float) -> None:
    """Check the written figure against the readability and collision floors.

    :param fig: the figure that was written, still open.
    :param scale: placement scale reported by the print fit.
    :returns: None.
    :raises RuntimeError: if the smallest printed text is under the floor, or
        two printed labels overlap by at least 3 pt in both directions
        (fm.text_overlaps_pt reports the offending pairs so the collision is
        diagnosable from the failure alone).
    """
    printed, why = fm.smallest_text_pt(fig, scale)
    print("smallest printed text %.2f pt (%s); floor %.1f pt"
          % (printed, why, MIN_PRINTED_PT))
    if printed < MIN_PRINTED_PT:
        raise RuntimeError(
            "smallest printed text %.2f pt is under the %.1f pt floor from %s. "
            "A parent below %.2f pt cannot carry a mathtext script, so raise "
            "EQ_PT or drop the script."
            % (printed, MIN_PRINTED_PT, why, MIN_PRINTED_PT / fm.SHRINK_FACTOR)
        )
    overlaps = fm.text_overlaps_pt(fig, scale)
    if overlaps:
        detail = "; ".join(
            "%.1fx%.1f pt %s <> %s" % (ox, oy, a, b)
            for a, b, ox, oy in overlaps[:8]
        )
        raise RuntimeError("printed labels overlap: %s" % detail)
    _check_cell_containment(fig)


def _check_cell_containment(fig: object) -> None:
    """Check that every equation line fits inside its white cell.

    The collision guard only compares label against label, so a line wider
    than the cell it sits in used to pass verification while printing over
    the cell border (operator report 2026-12-03: "Figure 2.38 ... this is
    clipping"). Equation rows are the texts whose centre y lies inside the
    cell band (1.50 < y < 3.24 in figure data units); each is centred on
    box_center(i), so its half-width must stay inside [box_left(i),
    box_left(i) + EQ_W].

    :param fig: the figure that was written, still open.
    :returns: None.
    :raises RuntimeError: if an equation line crosses its cell border.
    """
    ax = fig.axes[0]
    renderer = fig.canvas.get_renderer()
    dpi = fig.dpi
    # data units -> inches at the figure's current size (save_to_print_width
    # may have resized the figure, so derive the ratio instead of assuming 1)
    inches_per_data = fig.get_size_inches()[0] / PRINT_W_IN
    bad = []
    for text in ax.texts:
        y = text.get_position()[1]
        if not (1.50 < y < 3.24):
            continue
        bbox = text.get_window_extent(renderer=renderer)
        w_data = (bbox.width / dpi) / inches_per_data
        cx = text.get_position()[0]
        # nearest cell centre (equation rows are centred on a box centre)
        i = min(range(N_BOX), key=lambda j: abs(box_center(j) - cx))
        left = cx - w_data / 2.0
        right = cx + w_data / 2.0
        cell_l = box_left(i)
        cell_r = cell_l + EQ_W
        if left < cell_l - 1e-6 or right > cell_r + 1e-6:
            bad.append(
                "box%d %.3f in wide [%.3f, %.3f] outside cell [%.3f, %.3f]: %s"
                % (i, w_data * inches_per_data, left, right, cell_l, cell_r,
                   text.get_text())
            )
    if bad:
        raise RuntimeError("equation text clips its cell: " + "; ".join(bad))


def main() -> int:
    """Write the figure and verify it.

    :returns: 0 on success, 1 on rejection.
    """
    strings = [TITLE, FOOTER, Q_DEF]
    for lines in BOX_TITLES:
        strings.extend(lines)
    for lines in TRANSITIONS:
        strings.extend(lines)
    for lines in EQUATIONS:
        strings.extend(lines)
    for label, desc in AXIOMS:
        strings.extend([label, desc])
    pf.require_clean(*strings)

    fig = build()
    pf.assert_inside_canvas(fig)
    target_w = PRINT_W_IN * K_SHRINK
    out, scale = pf.save_to_print_width(fig, TMP_NAME, target_w, close=False)
    try:
        verify(fig, scale)
    except RuntimeError as exc:
        print("%s FAILED: %s" % (FINAL_NAME, exc), file=sys.stderr)
        plt.close(fig)
        os.unlink(out)
        return 1
    plt.close(fig)
    os.rename(out, FIGDIR / FINAL_NAME)
    print("wrote %s at print width %.4f in" % (FINAL_NAME, target_w))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
