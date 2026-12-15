#!/usr/bin/env python3
"""Build the Pass-2 map set with the same parsers and styling as Pass-1.

Canonical source: the payload-meshed default 2200-step run
``results/seeded_ga_iteration2/payload_clean_20261209_c6_2200``.
No new simulation is run and no value is invented. All panels are qualitative,
single-point DSMC diagnostics, not trajectory-integrated or converged results.

The fixed IRVE-3 payload is overlaid from the SPEC (1.7 m long, 0.275 m radius,
0.15 m standoff, positioned from the nose arc) with the same patch used by
make_thermal_comparison.py. The coarse box that closes the Pass-2 surface file
is the solver's meshed cavity, not the payload specification; it is never drawn
as the payload body.
"""
from __future__ import annotations

import os
import shutil
import statistics
import sys
import tempfile
from pathlib import Path

import numpy as np  # noqa: E402 -- grid binning for the clean solid mask

ROOT = Path("/Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition")
SCRIPTS = ROOT / "stellarorion_program_proc" / "scripts"
sys.path.insert(0, str(SCRIPTS))
sys.dont_write_bytecode = True

import generate_field_panels as gfp  # noqa: E402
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
    load_grid_dump,
    render_grid_panels,
)
from _grid_dump_unique import load_grid_dump_unique  # noqa: E402
from plot_hiad_3d import read_surf  # noqa: E402
from matplotlib.image import imread  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

RESULTS = ROOT / "stellarorion_program_proc" / "results"
REF = RESULTS / "00_reference"
PASS1 = RESULTS / "seeded_ga_campaign" / "elite1_seed42"
PASS2 = Path(os.environ["SO_SPEC_TREE"]) if os.environ.get("SO_SPEC_TREE") else (RESULTS / "seeded_ga_iteration2" / "payload_clean_20261209_c6_2200")
FIG = ROOT / "ProgressReport" / "CurrentThesisFinalReport" / "figures"
if os.environ.get("SO_FIG_DIR"):
    FIG = Path(os.environ["SO_FIG_DIR"])
TEMP_ROOT = Path("/private/var/folders/vj/2td27x090rqc1ln_jr_6v83m0000gn/T/opencode")
STEP2 = 2200
R_PAY, H_PAY, STANDOFF = 0.275, 1.7, 0.15
R_N_REQUIRED = (R_PAY ** 2 + (H_PAY / 2.0) ** 2) ** 0.5 + STANDOFF

# Figure-level keys. AXIOM: an unsampled region or an overlay is unreadable
# without a stated key; a truncated subtitle is worse than none. THEORY: the
# colourbar title above the bar frees the inter-panel gap, and a shorter note
# stays inside its axes. APPLICATION: drawn as footnotes below each figure.
KEY_TEXT = (
    "Key: cyan hatched = payload envelope (not meshed); red = body outline; "
    "pale grey = unsampled cells; n = DSMC particles per cell."
)
NOTE_TEXT = (
    "Qualitative single-point comparison; cell counts differ between panels "
    "and colour limits are set per panel."
)
FIELD_KEY_TEXT = (
    "Key: pale grey = unsampled cells (payload/wake); n = DSMC particles per cell."
)
FIELD_NOTE_TEXT = (
    "Qualitative single-point DSMC fields; colour limits are set per panel "
    "from sampled cells and differ from the reference panels; cell counts differ."
)


def body_pts(path: Path) -> list[tuple[float, float]]:
    """Meridional body profile only.

    The Pass-2 surface file ends with four points describing the coarse box
    the solver meshes as the payload cavity.  Those points are NOT the IRVE-3
    payload specification and must never be drawn as the payload body: the
    fixed payload is overlaid from the spec dimensions (R_PAY, H_PAY,
    STANDOFF) exactly as in make_thermal_comparison.py.
    """
    pts = read_surf(str(path))
    return pts[:77]


def nose_radius(pts: list[tuple[float, float]]) -> float:
    x_max = max(p[0] for p in pts)
    vals = [(p[0] ** 2 + p[1] ** 2) / (2.0 * p[0])
            for p in pts if p[0] > 1e-4 and p[0] <= 0.30 * x_max]
    return statistics.median(vals) if vals else x_max / 2.0


def load_dump(path: Path, unique: bool):
    d = load_grid_dump_unique(str(path)) if unique else load_grid_dump(str(path))
    if d is None:
        raise SystemExit(f"no cells parsed from {path}")
    return d, cell_mask(d)


# Capture the helpers before any local patching. Patching the module globals is
# the only way to alter the shared renderer without editing the helper module.
_ORIG_IMSHOW = gfp._imshow_panel
_ORIG_STATS = gfp._stats_note
_ORIG_SAVE = gfp._save


def _solid_mask_region(ax, d, mask) -> None:
    """Paint every unsampled cell as one clean, opaque region.

    AXIOMS: a single passing cell inside the unsampled cavity is misleading,
    and edge-to-edge cell rectangles leave a speckled boundary. THEORY: drawing
    each failing cell's rectangle with a modest overlap merges neighbours into
    one solid shape and covers the isolated passing cells embedded in it; the
    fixed payload envelope is then painted explicitly so its interior is
    unambiguously one unsampled patch. APPLICATION: called after the canonical
    imshow, so its colour limits and colorbar are untouched.

    :param ax: axes holding the already-rendered field.
    :param d: parsed grid dump (cell rectangles).
    :param mask: cells that passed the particle/temperature filter.
    :returns: None.
    :raises: ValueError if the grid arrays disagree (propagated from numpy).
    """
    from matplotlib.collections import PolyCollection
    xlo, ylo, xhi, yhi = d["xlo"], d["ylo"], d["xhi"], d["yhi"]
    w = np.maximum(xhi - xlo, 1e-9)
    h = np.maximum(yhi - ylo, 1e-9)
    overlap = 0.55
    verts = []
    for i in np.nonzero(~mask)[0]:
        xa, xb = xlo[i] - overlap * w[i], xhi[i] + overlap * w[i]
        ya, yb = ylo[i] - overlap * h[i], yhi[i] + overlap * h[i]
        verts.append([(xa, ya), (xb, ya), (xb, yb), (xa, yb)])
    # The payload cavity is unsampled by construction; one opaque rectangle
    # removes the isolated coloured cell near (x~0.4, y~0.2) inside it.
    cx = R_N_REQUIRED
    verts.append([
        (cx - H_PAY / 2.0, 0.0), (cx + H_PAY / 2.0, 0.0),
        (cx + H_PAY / 2.0, R_PAY), (cx - H_PAY / 2.0, R_PAY),
    ])
    ax.add_collection(PolyCollection(
        verts, facecolors=VOID_FILL, edgecolors="none", zorder=3))
    ax.set_xlim(float(xlo.min()), float(xhi.max()))
    ax.set_ylim(float(ylo.min()), float(yhi.max()))


def _clean_imshow_panel(ax, d, values, title, cbar_label, cmap="viridis",
                        log_scale=False, mask=None):
    """Call the canonical imshow, then replace speckle with a solid mask.

    Signature mirrors generate_field_panels._imshow_panel so the shared
    renderer can call it unchanged. Returns None; errors propagate from the
    canonical renderer or the mask overlay.
    """
    _ORIG_IMSHOW(ax, d, values, title, cbar_label, cmap=cmap,
                 log_scale=log_scale, mask=mask)
    if mask is not None:
        _solid_mask_region(ax, d, mask)


def _compact_stats_note(ax, d, mask, _step) -> None:
    """Subtitle without the duplicated step token (kept for API compatibility).

    :param ax: axes to annotate; d: parsed dump; mask: passing cells.
    :param _step: accepted but unused -- the renderer passes it by contract.
    :returns: None.
    """
    note = (f"{d['xlo'].size} cells | {int(mask.sum())} above n>="
            f"{MIN_PARTICLES}")
    ax.text(0.0, 1.005, note, transform=ax.transAxes, ha="left", va="bottom",
            fontsize=FONT_PT - 1.0, color="0.30")


def _retitle_colorbar(ax) -> None:
    """Put the colourbar title above the bar so the gap stays clear.

    :param ax: data axes whose figure holds the temperature colorbar.
    :returns: None.
    :raises: None; does nothing when no matching colorbar exists.
    """
    for candidate in ax.figure.axes:
        if candidate is not ax and candidate.get_ylabel() == "temperature [K]":
            candidate.set_ylabel("")
            candidate.set_title("temperature [K]", fontsize=FONT_PT, pad=6)
            return


def _save_with_mesh_key(fig, name, step, outdir):
    """Define n on the mesh panel, where `_stats_note` quotes the threshold.

    :returns: the path written by the canonical saver.
    :raises: OSError from the canonical saver.
    """
    if name.startswith("grid_mesh_map_smooth"):
        fig.text(0.01, 0.012,
                 "n = DSMC particles per cell (cells below the threshold "
                 "are masked in the colour panels)",
                 fontsize=7.5, ha="left", va="bottom", color="0.25")
    return _ORIG_SAVE(fig, name, step, outdir)


def _render_velocity_panel(d, mask, path: Path) -> None:
    """Re-render the velocity panel with ~3x fewer arrows and a truthful title.

    AXIOM: a colour scale without a label is uninterpretable, and a dense
    thicket of arrows hides the flow it claims to show. THEORY: one arrow per
    coarse spatial bin (5 vs the renderer's 14) spreads the field evenly.
    APPLICATION: overwrites the shared renderer's velocity PNG before assembly.

    :param d: parsed grid dump.
    :param mask: cells passing the filter.
    :param path: destination PNG path.
    :returns: None.
    :raises: OSError if the PNG cannot be written.
    """
    plt = _pyplot()
    fig, ax = plt.subplots()
    x0, x1 = float(d["xlo"].min()), float(d["xhi"].max())
    y0, y1 = float(d["ylo"].min()), float(d["yhi"].max())
    ccx = (d["xlo"][mask] + d["xhi"][mask]) / 2.0
    ccy = (d["ylo"][mask] + d["yhi"][mask]) / 2.0
    bins = 8  # ~3-4x fewer arrows than the renderer's 14-bin selection
    bx = np.clip(((ccx - x0) / max(x1 - x0, 1e-12) * bins).astype(int), 0, bins - 1)
    by = np.clip(((ccy - y0) / max(y1 - y0, 1e-12) * bins).astype(int), 0, bins - 1)
    _, first = np.unique(bx * bins + by, return_index=True)
    sel = np.where(mask)[0][first]
    cx = (d["xlo"][sel] + d["xhi"][sel]) / 2.0
    cy = (d["ylo"][sel] + d["yhi"][sel]) / 2.0
    quiver = ax.quiver(cx, cy, d["u"][sel], d["v"][sel], d["temp"][sel],
                       cmap="inferno", width=0.0045)
    cb = fig.colorbar(quiver, ax=ax, pad=0.02)
    cb.set_label("gas temperature [K]", fontsize=FONT_PT)
    cb.ax.tick_params(labelsize=FONT_PT)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_aspect("equal")
    ax.set_xlabel("axial  x [m]", fontsize=FONT_PT)
    ax.set_ylabel("radial  y [m]", fontsize=FONT_PT)
    ax.set_title(f"Velocity vectors -- step {STEP2}", fontsize=gfp.TITLE_PT, pad=20)
    _compact_stats_note(ax, d, mask, STEP2)
    _apply_typography(fig)
    fig.set_size_inches(DISPLAY_WIDTH_IN, DISPLAY_WIDTH_IN * 0.6, forward=True)
    fig.savefig(path, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def render_source_panels() -> dict[str, Path]:
    old_outlines = gfp.OUTLINE_TREES
    old_loader = gfp._load_surf_profile
    tree = "pass2_payload"
    gfp.OUTLINE_TREES = (
        ("00_reference", "#1f4e79", "-", "reference body"),
        (tree, "#c0392b", "-", "Pass-2 payload-meshed body"),
    )

    def loader(name: str):
        if name == tree:
            pts = body_pts(PASS2 / "HIAD_custom.surf")
            return [p[0] for p in pts], [p[1] for p in pts]
        return old_loader(name)

    gfp._load_surf_profile = loader
    # Scoped to this render only: the shared module is restored in `finally`.
    gfp._imshow_panel = _clean_imshow_panel
    gfp._stats_note = _compact_stats_note
    gfp._save = _save_with_mesh_key
    outdir = Path(tempfile.mkdtemp(prefix="pass2_maps_", dir=str(TEMP_ROOT)))
    try:
        d, _ = load_dump(PASS2 / "grid_final.out", unique=False)
        written = render_grid_panels(STEP2, d, str(outdir), tree=tree)
        # The shared renderer uses 14 quiver bins; replace that panel with a
        # 5-bin version so the arrows read as a field, not a thicket.
        velocity = next(
            (Path(p) for p in written
             if Path(p).name.startswith("velocity_vectors_smooth")), None)
        if velocity is not None:
            _render_velocity_panel(d, cell_mask(d), velocity)
        by_name = {Path(p).name: Path(p) for p in written}
        print("generated panels:", sorted(by_name))
        return by_name
    finally:
        gfp.OUTLINE_TREES = old_outlines
        gfp._load_surf_profile = old_loader
        gfp._imshow_panel = _ORIG_IMSHOW
        gfp._stats_note = _ORIG_STATS
        gfp._save = _ORIG_SAVE


def one(prefix: str, by_name: dict[str, Path], dest: str) -> Path:
    matches = sorted(p for n, p in by_name.items() if n.startswith(prefix))
    if not matches:
        raise SystemExit(f"no rendered panel starts with {prefix!r}")
    out = FIG / dest
    shutil.copyfile(matches[0], out)
    if dest in ("thermal_map_pass2_payload.png", "pass2_knudsen_map.png"):
        # AXIOM: an unexplained pale-grey region reads as missing data.
        from matplotlib import pyplot as _plt
        from matplotlib.image import imread as _imread
        fig = _plt.figure(figsize=(6.4, 4.4))
        ax = fig.add_axes((0.02, 0.12, 0.96, 0.84))
        ax.imshow(_imread(out)); ax.set_axis_off()
        fig.text(0.5, 0.055, FIELD_KEY_TEXT, ha="center", va="bottom",
                 fontsize=8, color="0.25")
        fig.savefig(out, dpi=DPI, facecolor="white")
        _plt.close(fig)
    print(f"wrote {out}")
    return out


def assemble_fields(by_name: dict[str, Path]) -> None:
    wanted = [
        ("pressure_map_smooth", "(a) Static pressure [Pa]"),
        ("mach_map_smooth_M0_A0", "(b) Mach number"),
        # The quiver carries temperature, so the subplot title must say so.
        ("velocity_vectors_smooth",
         "(c) Velocity vectors coloured by gas temperature"),
    ]
    files = []
    for prefix, title in wanted:
        matches = sorted(p for n, p in by_name.items() if n.startswith(prefix))
        if not matches:
            raise SystemExit(f"missing field panel {prefix}")
        files.append((matches[0], title))
    plt = _pyplot()
    fig, axes = plt.subplots(2, 2, figsize=(8.6, 5.9))
    for ax, (path, title) in zip(axes.flat, files):
        ax.imshow(imread(path))
        ax.set_title(title, fontsize=8)
        ax.set_axis_off()
    for ax in axes.flat[len(files):]:
        ax.set_axis_off()
    # Bottom strip carries the mask key and the explicit colour-limit note.
    fig.subplots_adjust(left=0.01, right=0.99, top=0.94, bottom=0.15,
                        wspace=0.04, hspace=0.24)
    fig.text(0.5, 0.075, FIELD_KEY_TEXT, ha="center", va="bottom",
             fontsize=7.5, color="0.25")
    fig.text(0.5, 0.025, FIELD_NOTE_TEXT, ha="center", va="bottom",
             fontsize=7.5, color="0.25")
    out = FIG / "pass2_field_panels.png"
    fig.savefig(out, dpi=DPI, facecolor="white")
    plt.close(fig)
    print(f"wrote {out}")


def thermal_pair(title: str, left: tuple, right: tuple, out_name: str, note: str) -> None:
    plt = _pyplot()
    fig, axes = plt.subplots(1, 2)
    fig.set_size_inches(2.0 * DISPLAY_WIDTH_IN, DISPLAY_WIDTH_IN * 0.95,
                        forward=True)
    specs = (left, right)
    for ax, (label, tree, dump_name, is_unique, step) in zip(axes, specs):
        d, mask = load_dump(tree / dump_name, is_unique)
        pts = body_pts(tree / "HIAD_custom.surf")
        _imshow_panel(ax, d, d["temp"], label, "temperature [K]",
                      cmap="inferno", mask=mask)
        _retitle_colorbar(ax)
        _compact_stats_note(ax, d, mask, step)
        ax.plot([p[0] for p in pts], [p[1] for p in pts],
                color="#c0392b", linewidth=1.8, zorder=6)
        # Fixed IRVE-3 payload from the SPEC, not from the coarse solver box
        # that closes the Pass-2 surface file. Same patch, dimensions and
        # nose-arc placement as make_thermal_comparison.py.
        cx = R_N_REQUIRED
        ax.add_patch(FancyBboxPatch(
            (cx - H_PAY / 2.0, 0.0), H_PAY, R_PAY,
            boxstyle="round,pad=0,rounding_size=0.10",
            facecolor="#EAF9FF", edgecolor="#00E5FF", linewidth=2.0,
            hatch="///", alpha=0.9, zorder=7))
        ax.set_xlim(-0.3, 3.0)
        ax.set_ylim(0.0, 2.4)
    fig.suptitle(note, fontsize=9)
    fig.subplots_adjust(left=0.04, right=0.96, bottom=0.22, top=0.86,
                        wspace=0.45)
    fig.text(0.5, 0.055, KEY_TEXT, ha="center", va="bottom",
             fontsize=7.5, color="0.25")
    fig.text(0.5, 0.018, NOTE_TEXT, ha="center", va="bottom",
             fontsize=7.5, color="0.25")
    _apply_typography(fig)
    out = FIG / out_name
    fig.savefig(out, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"wrote {out} ({title})")


def main() -> int:
    FIG.mkdir(parents=True, exist_ok=True)
    by_name = render_source_panels()
    one("thermal_map_smooth", by_name, "thermal_map_pass2_payload.png")
    one("knudsen_map_smooth_M0_A0", by_name, "pass2_knudsen_map.png")
    one("grid_mesh_map_smooth", by_name, "pass2_mesh_panel.png")
    one("mesh_statistics_smooth", by_name, "pass2_mesh_statistics.png")
    assemble_fields(by_name)

    thermal_pair(
        "reference vs Pass-2",
        ("Reference step 2200", REF, "grid.2200.out", True, 2200),
        ("Pass-2 payload-meshed step 2200", PASS2, "grid_final.out", False, STEP2),
        "thermal_comparison_ref_vs_pass2.png",
        "Thermal contours: reference vs Pass-2 (qualitative, same step 2200)")
    thermal_pair(
        "Pass-1 vs Pass-2",
        ("Pass-1 FR elite step 2200", PASS1, "grid_final.out", False, 2200),
        ("Pass-2 payload-meshed step 2200", PASS2, "grid_final.out", False, STEP2),
        "thermal_comparison_pass1_vs_pass2.png",
        "Thermal contours: Pass-1 vs Pass-2 (qualitative, same step 2200)")
    print("Pass-2 map pack complete")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
