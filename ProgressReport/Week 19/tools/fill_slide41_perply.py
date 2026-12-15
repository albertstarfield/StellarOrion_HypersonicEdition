#!/usr/bin/env python3
"""Fill the user's blank slide 41 with per-ply heating, reference vs optimized.

The user left slide 41 empty (only chrome) for this exact content. The figure
is the thesis fig:tps_reuse plate, which shows reference (left) against the
optimised topology (right): through-thickness temperature strips, per-ply
heat-flux box plots over all elements, and the surface energy balance.

Only slide 41 is touched. Existing runs are edited in place (fonts/colours
preserved); new shapes are cloned from neighbours whose XML already carries
the deck's styling.
"""

from __future__ import annotations

import copy
import hashlib
import shutil
from collections import Counter
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.util import Emu
from pptx.enum.shapes import MSO_SHAPE_TYPE

REPO = Path(
    "/Users/albertstarfield/Documents/NeoSchool14/for_someone"
    "/StellarOrion_HypersonicEdition"
)
WEEK = REPO / "ProgressReport" / "Week 21 A"
DECK = WEEK / "ProgressReport.pptx"
BACKUP = WEEK / "ProgressReport.pptx.pre_slide41"
FIG = REPO / "ProgressReport" / "CurrentThesisFinalReport" / "figures" / "tps_reference_vs_optimized_reused.png"
NS_A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"


def md5(path: Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()


def latin_counts(prs: Presentation) -> Counter:
    out: Counter = Counter()
    for slide in prs.slides:
        for el in slide.element.iter():
            if el.tag == NS_A + "latin":
                out[el.get("typeface")] += 1
    return out


def shape_by_name(slide, name):
    found = [s for s in slide.shapes if s.name == name]
    if len(found) != 1:
        raise SystemExit(f"expected one {name}, got {len(found)}")
    return found[0]


def clone_shape(slide, src_shape):
    """Deep-copy a shape's XML into slide, remapping image rIds."""
    el = copy.deepcopy(src_shape.element)
    # remap any r:id / r:embed / r:link attributes to new ids on this slide
    rid_map = {}
    for node in el.iter():
        for attr in list(node.attrib):
            if not attr.startswith("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"):
                continue
            old = node.get(attr)
            if old in rid_map:
                continue
            rel = src_shape.part.rels[old]
            if rel.is_external:
                new = slide.part.rels.get_or_add_ext_rel(rel.reltype, rel.target_ref)
            else:
                new = slide.part.rels.get_or_add(rel.reltype, rel.target_part)
            rid_map[old] = new
        for old, new in rid_map.items():
            if node.get(attr) == old:  # noqa: F821 - attr from loop above not in scope here
                pass
    # second pass: apply remap to every relationship attribute
    for node in el.iter():
        for attr in list(node.attrib):
            if not attr.startswith("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"):
                continue
            old = node.get(attr)
            if old in rid_map:
                node.set(attr, rid_map[old])
    slide.shapes._spTree.insert_element_before(el, "p:extLst")
    return el


def set_runs(shape, paras):
    """Set text of existing runs; paras = list of list-of-str (one per run)."""
    tf = shape.text_frame
    if len(tf.paragraphs) != len(paras):
        raise SystemExit(f"{shape.name}: {len(tf.paragraphs)} paras vs {len(paras)}")
    for pi, par in enumerate(tf.paragraphs):
        runs = par.runs
        if len(runs) != len(paras[pi]):
            raise SystemExit(f"{shape.name} P{pi}: {len(runs)} runs vs {len(paras[pi])}")
        for ri, text in enumerate(paras[pi]):
            runs[ri].text = text


def main() -> int:
    print("before md5:", md5(DECK))
    before = Presentation(str(DECK))
    latin_before = latin_counts(before)
    n_slides_before = len(before.slides)
    if n_slides_before != 50:
        raise SystemExit(f"expected 50 slides, got {n_slides_before}")
    if not FIG.is_file():
        raise SystemExit(f"missing figure {FIG}")
    print("figure:", FIG.stat().st_size, "bytes", Image.open(FIG).size)

    if not BACKUP.exists():
        shutil.copy2(DECK, BACKUP)
        print("backup:", BACKUP.name)

    prs = Presentation(str(DECK))
    s41 = prs.slides[40]
    s05 = prs.slides[4]
    s38 = prs.slides[37]

    # ---------- figure, contain-fit into the blank plate ------------------
    plate = shape_by_name(s41, "figure:recall-methodology-topologies")
    px, py, pw, ph = plate.left, plate.top, plate.width, plate.height
    with Image.open(FIG) as im:
        fw, fh = im.size
    scale = min(pw / fw, ph / fh)
    w = int(fw * scale)
    h = int(fh * scale)
    x = px + (pw - w) // 2
    y = py + (ph - h) // 2
    pic = s41.shapes.add_picture(str(FIG), Emu(x), Emu(y), Emu(w), Emu(h))
    pic.name = "figure:results-per-ply-heating_image"
    print("picture fitted:", w, h, "in box", pw, ph)

    # ---------- 5 cards cloned from S05, moved to right column ------------
    src_names = [
        "slot:recall-literature-themes",
        "card:recall-literature-themes#1",
        "card:recall-literature-themes#2",
        "card:recall-literature-themes#3",
        "card:recall-literature-themes#4",
    ]
    new_names = [
        "slot:results-per-ply-heating",
        "card:results-per-ply-heating#1",
        "card:results-per-ply-heating#2",
        "card:results-per-ply-heating#3",
        "card:results-per-ply-heating#4",
    ]
    card_text = [
        ["Reference vs optimised:", "same 52.07 km, 3101 m/s step-2200 TPS trees, directly comparable"],
        ["Per-ply heat flux:", "box plots over 3648 elements, five plies surface to back face"],
        ["Hot face temperature:", "mean 801.35 K ref vs 830.03 K opt; peak 1430.25 K both"],
        ["Re-radiation:", "mean fraction 0.8660 ref vs 0.8693 opt; conducted 13.4/13.1 %"],
        ["Within margin:", "q_peak 19.315 W/cm² vs 30 W/cm² Nextel BF20 limit; back face pinned 300 K"],
    ]
    # right-column geometry: x 5.35in, width 7.1in, five rows of ~0.92in
    LEFT = Emu(int(5.35 * 914400))
    WIDTH = Emu(int(7.10 * 914400))
    TOP0 = Emu(int(2.00 * 914400))
    STEP = Emu(int(0.94 * 914400))
    HEIGHT = Emu(int(0.88 * 914400))
    for i, (src_name, new_name) in enumerate(zip(src_names, new_names)):
        src = shape_by_name(s05, src_name)
        el = clone_shape(s41, src)
        # reposition the new shape (last shape added)
        new_shape = s41.shapes[-1]
        new_shape.name = new_name
        new_shape.left, new_shape.top = LEFT, TOP0 + i * STEP
        new_shape.width, new_shape.height = WIDTH, HEIGHT
        set_runs(new_shape, [[card_text[i][0]], [card_text[i][1]]])

    # ---------- caption + source cloned from S38 --------------------------
    src_cap = shape_by_name(s38, "figure_caption")
    el = clone_shape(s41, src_cap)
    cap = s41.shapes[-1]
    cap.left, cap.top = Emu(int(0.77 * 914400)), Emu(int(6.30 * 914400))
    cap.width, cap.height = Emu(int(4.5 * 914400)), Emu(int(0.55 * 914400))
    set_runs(cap, [
        ["Two step-2200 TPS trees at the same 52.07 km, 3101 m/s condition: reference on the left, optimised on the right."],
        ["Top: through-thickness temperature strips; middle: per-ply heat-flux box plots over all elements; bottom: surface energy balance."],
    ])

    src_src = shape_by_name(s38, "figure_source")
    el = clone_shape(s41, src_src)
    src = s41.shapes[-1]
    src.left, src.top = Emu(int(5.35 * 914400)), Emu(int(6.30 * 914400))
    src.width, src.height = Emu(int(7.10 * 914400)), Emu(int(0.55 * 914400))
    set_runs(src, [["Source: tps_reference_vs_optimized_reused.png from CurrentThesisFinalReport/figures, the fig:tps_reuse plate."]])

    # ---------- retitle / subtitle / footer -------------------------------
    set_runs(shape_by_name(s41, "frame_title"), [["RESULTS: PER-PLY HEATING", " Reference vs Optimized"]])
    set_runs(shape_by_name(s41, "subtitle:recall-methodology-topologies"), [["Results: Thermal Consequence"]])
    set_runs(shape_by_name(s41, "slot_footer"), [["Per-ply heating, reference against optimised. The narration stays editable in PowerPoint."]])

    # ---------- speaker notes ---------------------------------------------
    notes = s41.notes_slide.notes_text_frame
    paras = notes.paragraphs
    # template paragraphs from a neighbour with full notes
    src_notes = s38.notes_slide.notes_text_frame.paragraphs
    if len(paras) < len(src_notes):
        for p in src_notes[len(paras):]:
            el = copy.deepcopy(p._p)
            notes._txBody.append(el)
    paras = notes.paragraphs
    note_lines = [
        "Frame: RESULTS: PER-PLY HEATING Reference vs Optimized",
        "Owner block: RESULTS",
        "Frame id: results-topologies-comparison",
        "Target position: the topologies block, beside the reference-versus-optimised comparisons.",
        "Note: The per-ply heating evidence: the reference and the selected design at the same 52.07 km, 3101 m/s step-2200 condition.",
        "<<<SLOT_BODY id=results-topologies-comparison>>>",
        "- Reference vs optimised: same 52.07 km, 3101 m/s step-2200 TPS trees, directly comparable",
        "- Per-ply heat flux: box plots over 3648 elements, five plies surface to back face",
        "- Hot face temperature: mean 801.35 K ref vs 830.03 K opt; peak 1430.25 K both",
        "- Re-radiation: mean fraction 0.8660 ref vs 0.8693 opt; conducted 13.4/13.1 %",
        "- Within margin: q_peak 19.315 W/cm² vs 30 W/cm² Nextel BF20 limit; back face pinned 300 K",
        "<<<END_SLOT_BODY>>>",
        "<<<FIGURE id=results-topologies-comparison>>>",
        "path: " + str(FIG),
        "caption: Through-thickness temperature and per-ply heat-flux box plots, reference against optimised.",
        "source: Source: tps_reference_vs_optimized_reused.png from CurrentThesisFinalReport/figures, the fig:tps_reuse plate.",
        "<<<END_FIGURE>>>",
    ]
    for i, line in enumerate(note_lines):
        par = paras[i]
        runs = par.runs
        if not runs:
            par.add_run()
            runs = par.runs
        runs[0].text = line
        for r in runs[1:]:
            r.text = ""
    print("notes paragraphs set:", len(note_lines))

    prs.save(str(DECK))
    print("after md5:", md5(DECK))

    after = Presentation(str(DECK))
    print("slides:", n_slides_before, "->", len(after.slides))
    print("a:latin before:", dict(latin_before))
    print("a:latin after :", dict(latin_counts(after)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
