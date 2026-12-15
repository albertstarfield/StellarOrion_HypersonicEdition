#!/usr/bin/env python3
"""Render the Loop 10x pipeline plate and the corrected correction-factor plate.

WHY: two slides of the Week 21 A deck still carried the old two-pass story --
the equation slide (``thesis_equation_double_pass.png``) and the flowchart
slide (``thesis_optimization_flowchart_deck.png``). On 2026-12-03 the
operator replaced that concept with the Loop 10x protocol of chapter 3:
ten closed-form seeds, one selected design, one DSMC run, and the
correction applied after selection with no second search.

This script writes exactly two files into the figures folder of the deck:

``thesis_equation_double_pass.png``
    The same two equations as before -- they are still correct -- with the
    glossary reworded so it no longer says "first pass" / "second pass".

``thesis_loop10x_plate.png``
    The chapter 3 pipeline as a single linear chain, laid out horizontally
    to fill the landscape picture slot of the flowchart slide
    (7.700 x 3.319 in). No decision diamond, no fork, no feedback loop:
    every stage has exactly one successor.

USAGE
=====
    ProgressReport/CurrentThesisFinalReport/.venv-pdf/bin/python3 \\
        ProgressReport/Week\\ 19/tools/make_loop10x_plate.py
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

REPO = Path(
    "/Users/albertstarfield/Documents/NeoSchool14/for_someone"
    "/StellarOrion_HypersonicEdition"
)
WEEK = REPO / "ProgressReport" / "Week 21 A"
FIGURES = WEEK / "figures"
VENV_PYTHON = (
    REPO / "ProgressReport" / "CurrentThesisFinalReport" / ".venv-pdf" / "bin" / "python"
)
EQ_SCRIPT = REPO / "ProgressReport" / "Week 19" / "tools" / "make_equation_pictures.py"

#: The picture slot of the flowchart slide: 7.700 x 3.319 in.
FLOW_W_IN, FLOW_H_IN = 7.700, 3.319
#: Chosen so that width * dpi is an integer for a crisp, undistorted plate.
FLOW_DPI = 300

#: The deck palette, so the plate sits with the rest of the slide.
INK = "#062A31"
EDGE = "#0E6B6E"
PROC = "#E9F2F3"
IO = "#FFF3B0"
OVAL = "#D8F3DC"
HILITE = "#FFE8A3"
HILITE_EDGE = "#B8860B"

#: Node geometry, in axis units on a 24 x 10 canvas.
XS = [3.0, 7.5, 12.0, 16.5, 21.0]
ROWS = [7.0, 2.9]
HEIGHTS = {"oval": 1.15, "io": 1.35, "proc": 1.45}
WIDTHS = {"oval": 2.6, "io": 4.0, "proc": 4.0}
FONT_PT = 6.8
WRAP = 22


def _load_eq_module():
    """Import make_equation_pictures.py without running its main."""
    spec = importlib.util.spec_from_file_location("eqmod", EQ_SCRIPT)
    if spec is None or spec.loader is None:
        raise SystemExit(f"cannot load {EQ_SCRIPT}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def render_equation() -> None:
    """Re-render the correction-factor plate with Loop 10x glossary wording."""
    eq = _load_eq_module()
    name = "thesis_equation_double_pass.png"
    maths = [
        r"$c = \mathrm{clamp}\!\left(\frac{q^{DSMC}_{flux}}"
        r"{q^{SG}_{flux}},\ 0.5,\ 2.0\right)$",
        r"$J^{(2)}(\mathbf{x}) = J(\mathbf{x})"
        r" + (c - 1)\,\frac{Q(\mathbf{x})}{Q_{target}}$",
    ]
    label = "chapter 3, the correction factor and the corrected cost"
    glossary = [
        "c = fidelity ratio of solver over correlation",
        "q_DSMC = peak surface flux measured by the solver",
        "q_SG = Sutton-Graves prediction of the same run",
        "0.5 and 2.0 = the clamp limits of the factor",
        "J = cost before the correction is applied",
        "J(2) = cost after the correction is applied",
        "Q/Q_target = normalised heat load term",
    ]
    assumption = (
        "the fidelity ratio is taken within one run, so only the thermal"
        " term carries the bias"
    )
    target = FIGURES / name
    completed = subprocess.run(
        [
            str(VENV_PYTHON),
            "-c",
            eq.DRIVER,
            str(target),
            eq.SEP.join(maths),
            label,
            eq.SEP.join(glossary),
            str(eq.MAX_GLOSSARY_LINES),
            str(eq.MIN_GLOSSARY_PT),
            assumption,
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if completed.returncode != 0:
        raise SystemExit(f"equation render failed: {completed.stderr.strip()[-1500:]}")
    if not target.is_file() or target.stat().st_size < eq.MIN_PICTURE_BYTES:
        raise SystemExit("equation picture was not written")
    from PIL import Image

    with Image.open(target) as im:
        size = im.size
    print(f"equation  {target.stat().st_size} bytes  {size[0]}x{size[1]}")


def _wrap(label: str, width: int) -> str:
    import textwrap

    return "\n".join(textwrap.wrap(str(label), width)) if width else str(label)


def render_flowchart() -> None:
    """Draw the chapter 3 pipeline as one chain across two rows."""
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.patches import Ellipse, FancyBboxPatch, Polygon

    plt.rcParams["font.family"] = "DejaVu Sans"

    fig, ax = plt.subplots(figsize=(FLOW_W_IN, FLOW_H_IN), dpi=FLOW_DPI)
    ax.set_xlim(0, 24)
    ax.set_ylim(0, 10)
    ax.axis("off")

    # (kind, label, is_loop10x_stage)
    nodes = [
        ("oval", "Start", False),
        ("proc", "Literature review", False),
        ("proc", "Search and deduplicate related work", False),
        ("io", "Reference parameters", False),
        ("proc", "Reference DSMC configuration", False),
        ("proc", "Validate against IRVE-3 flight", False),
        ("proc", "Ten-seed analytic GA (10x)", True),
        ("proc", "One DSMC run on the selected design", True),
        ("io", "Comparison", False),
        ("oval", "End", False),
    ]

    def draw(kind: str, x: float, y: float, text: str, hot: bool) -> float:
        h, w = HEIGHTS[kind], WIDTHS[kind]
        face = HILITE if hot else {"oval": OVAL, "io": IO, "proc": PROC}[kind]
        edge = HILITE_EDGE if hot else EDGE
        lw = 2.2 if hot else 1.5
        if kind == "oval":
            ax.add_patch(Ellipse((x, y), w, h, facecolor=face, edgecolor=edge, lw=lw))
        elif kind == "io":
            skew = w * 0.10
            pts = [
                (x - w / 2 + skew, y - h / 2),
                (x + w / 2, y - h / 2),
                (x + w / 2 - skew, y + h / 2),
                (x - w / 2, y + h / 2),
            ]
            ax.add_patch(Polygon(pts, closed=True, facecolor=face, edgecolor=edge, lw=lw))
        else:
            ax.add_patch(
                FancyBboxPatch(
                    (x - w / 2, y - h / 2),
                    w,
                    h,
                    boxstyle="round,pad=0.02,rounding_size=0.08",
                    facecolor=face,
                    edgecolor=edge,
                    lw=lw,
                )
            )
        ax.text(
            x,
            y,
            _wrap(text, WRAP),
            ha="center",
            va="center",
            fontsize=FONT_PT,
            color=INK,
            linespacing=1.15,
            fontweight="bold" if hot else "normal",
        )
        return h

    centres: list[tuple[float, float]] = []
    for index, (kind, text, hot) in enumerate(nodes):
        row, col = divmod(index, 5)
        x, y = XS[col], ROWS[row]
        draw(kind, x, y, text, hot)
        centres.append((x, y))

    def arrow(x1, y1, x2, y2, color=EDGE, lw=1.6):
        ax.annotate(
            "",
            xy=(x2, y2),
            xytext=(x1, y1),
            arrowprops=dict(arrowstyle="-|>", color=color, lw=lw),
        )

    def right_edge(index: int) -> float:
        return centres[index][0] + WIDTHS[nodes[index][0]] / 2

    def left_edge(index: int) -> float:
        return centres[index][0] - WIDTHS[nodes[index][0]] / 2

    # Row 1, left to right.
    for col in range(4):
        arrow(right_edge(col) + 0.10, centres[col][1],
              left_edge(col + 1) - 0.10, centres[col + 1][1])

    # The single connector between the rows: out of the right end of row 1,
    # across the gutter, into the left end of row 2. One arrowhead, forward
    # only -- there is no edge back to an earlier stage.
    gutter = ROWS[0] - HEIGHTS["proc"] / 2 - 0.35
    out_x = right_edge(4) + 0.9
    in_x = 0.4
    ax.plot([right_edge(4), out_x], [centres[4][1], centres[4][1]], color=EDGE, lw=1.6)
    ax.plot([out_x, out_x], [centres[4][1], gutter], color=EDGE, lw=1.6)
    ax.plot([out_x, in_x], [gutter, gutter], color=EDGE, lw=1.6)
    ax.plot([in_x, in_x], [gutter, centres[5][1]], color=EDGE, lw=1.6)
    arrow(in_x, centres[5][1], left_edge(5), centres[5][1])

    # Row 2, left to right.
    for col in range(4):
        i1, i2 = 5 + col, 6 + col
        arrow(right_edge(i1) + 0.10, centres[i1][1],
              left_edge(i2) - 0.10, centres[i2][1])

    ax.text(12, 9.55, "Complete methodology pipeline", ha="center", va="center",
            fontsize=11, fontweight="bold", color=INK)
    ax.text(12, 9.05,
            "One chain, every stage a single successor: no branch, no feedback loop.",
            ha="center", va="center", fontsize=7.6, color="#4A6B70", style="italic")
    ax.text(12, 0.45,
            "Notation: oval = terminal; parallelogram = I/O; rectangle = process."
            "   Gold = the Loop 10x stage.",
            ha="center", va="center", fontsize=7.0, color="#555555", style="italic")

    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    target = FIGURES / "thesis_loop10x_plate.png"
    fig.savefig(target, dpi=FLOW_DPI, facecolor="white")
    plt.close(fig)
    from PIL import Image

    with Image.open(target) as im:
        size = im.size
    print(f"flowchart {target.stat().st_size} bytes  {size[0]}x{size[1]}")


def main() -> int:
    if not VENV_PYTHON.is_file():
        print(f"missing interpreter: {VENV_PYTHON}", file=sys.stderr)
        return 1
    FIGURES.mkdir(parents=True, exist_ok=True)
    render_equation()
    render_flowchart()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
