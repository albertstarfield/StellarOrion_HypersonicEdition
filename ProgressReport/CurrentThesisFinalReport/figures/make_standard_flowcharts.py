#!/usr/bin/env python3
"""Regenerate the two thesis flowcharts as single linear chains.

Both figures were revised (2026-12-03) on operator instruction: no decision
diamond, no fork/merge junction, no feedback loop -- every stage has exactly
one successor.

Chapter 1  (``fig_flowchart_fixed.png``, Figure fig:flowchart_ch1)
    The SIMPLE GLOBAL research flow (operator choice 2026-12-03):
    Start -> Literature review -> Assemble computational framework ->
    Reference DSMC and validation -> Ten-seed analytic GA (10x) ->
    Final DSMC run -> Comparison and conclusion -> End

Chapter 3  (``fignew_pipeline.png`` / ``fignew_pipeline_cropped.png``,
            Figure fig:optimization_flowchart)
    The COMPLETE pipeline, same linear discipline, with the literature
    review followed by the search/read/dedupe pass over related work
    (operator choice 2026-12-03):
    Start -> Literature review -> Search, read, and deduplicate related
    work -> Reference parameters (input) -> DSMC of the reference
    configuration -> Validate against IRVE-3 flight ->
    Ten-seed analytic GA (10x) -> One DSMC run on the selected design ->
    Comparison (output) -> End

Standard symbols used:
  oval          - start / end terminals
  parallelogram - input / output
  rectangle     - process

No simulation data or numeric result is invented.

Typography is deliberately enlarged (13-14 pt node labels) so the diagrams
stay legible at thesis figure widths.

USAGE
=====
    stellarorion_program_proc/venv_validation/bin/python3 \\
        figures/make_standard_flowcharts.py
"""
import os
import textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Polygon, FancyBboxPatch

plt.rcParams['font.family'] = 'Times New Roman'
HERE = os.path.dirname(os.path.abspath(__file__))
DPI = 200
INK = "#1d3557"
EDGE = "#264653"
PROC = "#e9f2f3"
IO = "#fff3b0"

NOTE = "Notation: oval = terminal; parallelogram = I/O; rectangle = process."

# node heights in axis units (canvas is ylim 0..YLIM)
H = {"oval": 0.80, "io": 0.90, "proc": 0.95}


def new_canvas(title, w_in, h_in, ylim=13):
    fig, ax = plt.subplots(figsize=(w_in, h_in), dpi=DPI)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, ylim)
    ax.axis("off")
    ax.set_title(title, fontsize=17, fontweight="bold", color=INK, pad=10)
    return fig, ax, ylim


def _wrap(label, width_chars):
    return "\n".join(textwrap.wrap(str(label), width_chars)) if width_chars else str(label)


def oval(ax, x, y, w, h, label, fc="#d8f3dc"):
    ax.add_patch(Ellipse((x, y), w, h, facecolor=fc, edgecolor=EDGE, lw=1.6))
    ax.text(x, y, _wrap(label, max(10, int(w * 4.0))), ha="center", va="center",
            fontsize=14, color=INK, fontweight="bold", linespacing=1.1)


def io(ax, x, y, w, h, label, fc=IO):
    skew = w * 0.16
    pts = [(x - w / 2 + skew, y - h / 2), (x + w / 2, y - h / 2),
           (x + w / 2 - skew, y + h / 2), (x - w / 2, y + h / 2)]
    ax.add_patch(Polygon(pts, closed=True, facecolor=fc, edgecolor=EDGE, lw=1.5))
    ax.text(x, y, _wrap(label, max(12, int(w * 5.0))), ha="center", va="center",
            fontsize=13, color=INK, linespacing=1.1)


def process(ax, x, y, w, h, label, fc=PROC):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                boxstyle="round,pad=0.02,rounding_size=0.04",
                                facecolor=fc, edgecolor=EDGE, lw=1.5))
    ax.text(x, y, _wrap(label, max(12, int(w * 4.4))), ha="center", va="center",
            fontsize=13, color="#222222", linespacing=1.1)


def arrow(ax, x1, y1, x2, y2, color=EDGE):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.5))


def _place(heights, top, bottom):
    """Evenly distribute node centres between top and bottom edges."""
    n = len(heights)
    total = sum(heights)
    gap = (top - bottom - total) / (n - 1)
    ys = []
    edge = top                      # running bottom edge of previous node
    for h in heights:
        ys.append(edge - h / 2)
        edge -= h + gap
    return ys


def finish(fig, ax, name, ylim=13):
    ax.text(6, ylim - 0.30, NOTE, ha="center", va="center", fontsize=10.5,
            color="#555555", style="italic")
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, name), dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", name)


def _draw_chain(ax, cx, nodes, top, bottom):
    heights = [H[k] for k, _ in nodes]
    ys = _place(heights, top, bottom)
    for (kind, label), y, h in zip(nodes, ys, heights):
        if kind == "oval":
            oval(ax, cx, y, 2.0, h, label)
        elif kind == "io":
            io(ax, cx, y, 4.2, h, label)
        else:
            process(ax, cx, y, 5.0, h, label)
    for i in range(len(nodes) - 1):
        arrow(ax, cx, ys[i] - heights[i] / 2, cx, ys[i + 1] + heights[i + 1] / 2)


def ch1_flowchart():
    """Chapter 1: the simple global research flow (no forks)."""
    fig, ax, ylim = new_canvas("Global research flow", 8.5, 9.5)
    nodes = [
        ("oval", "Start"),
        ("proc", "Literature review"),
        ("proc", "Assemble computational framework"),
        ("proc", "Reference DSMC and validation"),
        ("proc", "Ten-seed analytic GA (10x)"),
        ("proc", "Final DSMC run"),
        ("proc", "Comparison and conclusion"),
        ("oval", "End"),
    ]
    _draw_chain(ax, 6, nodes, top=11.6, bottom=1.8)
    finish(fig, ax, "fig_flowchart_fixed.png", ylim)


def ch3_pipeline():
    """Chapter 3: the complete pipeline as a single linear chain.

    Stage order (operator instruction 2026-12-03): literature review first,
    then the search/read/dedupe pass over related work, then the six
    execution stages (reference parameters -> reference DSMC -> IRVE-3
    validation -> ten-seed analytic GA -> one final DSMC -> comparison).
    """
    fig, ax, ylim = new_canvas("Complete methodology pipeline", 9.0, 12.0, ylim=14)
    nodes = [
        ("oval", "Start"),
        ("proc", "Literature review"),
        ("proc", "Search, read, and deduplicate related work"),
        ("io",   "Reference parameters (input)"),
        ("proc", "DSMC of the reference configuration"),
        ("proc", "Validate against IRVE-3 flight"),
        ("proc", "Ten-seed analytic GA (10x)"),
        ("proc", "One DSMC run on the selected design"),
        ("io",   "Comparison (output)"),
        ("oval", "End"),
    ]
    _draw_chain(ax, 6, nodes, top=12.9, bottom=1.7)
    finish(fig, ax, "fignew_pipeline.png", ylim)
    # derive the cropped version used by Chapter 3 (ink bbox + 20 px pad)
    from PIL import Image
    import numpy as np
    im = Image.open(os.path.join(HERE, "fignew_pipeline.png")).convert("RGB")
    arr = np.array(im)
    mask = (arr < 245).any(axis=2)
    ys, xs = mask.nonzero()
    if len(xs):
        pad = 20
        x0 = max(0, int(xs.min()) - pad)
        y0 = max(0, int(ys.min()) - pad)
        x1 = min(im.width, int(xs.max()) + pad + 1)
        y1 = min(im.height, int(ys.max()) + pad + 1)
        im.crop((x0, y0, x1, y1)).save(os.path.join(HERE, "fignew_pipeline_cropped.png"))
        print("wrote fignew_pipeline_cropped.png")


if __name__ == "__main__":
    ch1_flowchart()
    ch3_pipeline()
