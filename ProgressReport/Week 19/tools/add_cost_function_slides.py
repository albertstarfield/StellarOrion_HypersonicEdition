#!/usr/bin/env python3
"""Add the two cost-function slides to the Week 21 A deck.

User @316 "add cost function slide", clarified: BOTH new slides.
  1. METHODOLOGY: THE COST FUNCTION TERMS  -> right after slide 31
  2. RESULTS: THE VERIFIED COST            -> in the results block, before OVERALL PROGRESS

Both are cloned from slide 5 (no-figure, five text cards), so all chrome,
fonts and colours match the rest of the deck exactly. Only run text is changed.
"""

from __future__ import annotations

import copy
import hashlib
import shutil
from collections import Counter
from pathlib import Path

from pptx import Presentation
from pptx.opc.constants import RELATIONSHIP_TYPE as RT

REPO = Path(
    "/Users/albertstarfield/Documents/NeoSchool14/for_someone"
    "/StellarOrion_HypersonicEdition"
)
DECK = REPO / "ProgressReport" / "Week 21 A" / "ProgressReport.pptx"
BACKUP = DECK.with_name("ProgressReport.pptx.pre_cost_slides")
NS = "{http://schemas.openxmlformats.org/drawingml/2006/main}"

# (shape name, paragraph index, run index, new text)
TERMS_BODY = [
    ("frame_title", 0, 0, "METHODOLOGY: THE COST FUNCTION TERMS"),
    ("subtitle:recall-literature-themes", 0, 0, "Methodology: Cost Function"),
    ("section_chip", 0, 0, "RECALL"),
    ("slot:recall-literature-themes", 0, 0, "• HEAT LOAD (W_HL = 1.0):"),
    ("slot:recall-literature-themes", 1, 0,
     "normalised integrated load Q/Q_target; the gate target is 165.716 J/cm2."),
    ("card:recall-literature-themes#1", 0, 0, "• STAGNATION FLUX (W_q = 0.5):"),
    ("card:recall-literature-themes#1", 1, 0,
     "Fay-Riddell at the physical nose radius, normalised by the reference flux."),
    ("card:recall-literature-themes#2", 0, 0, "• BALLISTIC COEFFICIENT (W_beta = 0.5):"),
    ("card:recall-literature-themes#2", 1, 0,
     "beta = m/(C_d A) with A = pi R_max^2; mass moves beta, not the geometry."),
    ("card:recall-literature-themes#3", 0, 0, "• DRAG (W_Cd = 30):"),
    ("card:recall-literature-themes#3", 1, 0,
     "drag gain is rewarded; C_d,goal = 1.70 sits above the attainable maximum."),
    ("card:recall-literature-themes#4", 0, 0, "• CONSTRAINTS (Lambda_pen = 100):"),
    ("card:recall-literature-themes#4", 1, 0,
     "quadratic penalties for R_max > 3.0 m, body radius < 1.0 m and the payload cap."),
    ("slot_footer", 0, 0,
     "Four closed-form terms and one constraint penalty. The narration stays editable in PowerPoint."),
]

VERIFIED_BODY = [
    ("frame_title", 0, 0, "RESULTS: THE VERIFIED COST"),
    ("subtitle:recall-literature-themes", 0, 0, "Results: Cost of the Selected Design"),
    ("section_chip", 0, 0, "RESULTS"),
    ("slot:recall-literature-themes", 0, 0, "• ACCEPTED DESIGN:"),
    ("slot:recall-literature-themes", 1, 0,
     "seed 42, x = [3.000 m, 0.050 m, 40.0 deg]; J = 4.9614, six scalloped toroids."),
    ("card:recall-literature-themes#1", 0, 0, "• SCREENING LOAD:"),
    ("card:recall-literature-themes#1", 1, 0,
     "Fay-Riddell predicted Q = 212.02 J/cm2, above the 165.716 J/cm2 gate target."),
    ("card:recall-literature-themes#2", 0, 0, "• DRAG:"),
    ("card:recall-literature-themes#2", 1, 0,
     "C_d = 1.5313; the drag-reward term dominates the accepted trade."),
    ("card:recall-literature-themes#3", 0, 0, "• MEASURED GATE:"),
    ("card:recall-literature-themes#3", 1, 0,
     "one 2200-step DSMC run measured 117.526 J/cm2: 29.08 % below target, accepted."),
    ("card:recall-literature-themes#4", 0, 0, "• WHY THE MEASURED LOAD DECIDES:"),
    ("card:recall-literature-themes#4", 1, 0,
     "the analytic scalar over-predicts by 44.57 %, so the verdict rests on DSMC."),
    ("slot_footer", 0, 0,
     "The cost of the selected design and its gate. The narration stays editable in PowerPoint."),
]

TERMS_NOTES = {
    0: "Frame: METHODOLOGY: THE COST FUNCTION TERMS",
    1: "Owner block: RECALL",
    2: "Frame id: recall-methodology-cost-terms",
    5: "<<<SLOT_BODY id=recall-methodology-cost-terms>>>",
    3: "Target position: right after the cost function methodology slide, carrying its terms and weights.",
    4: "Note: The four normalised terms of the closed-form cost and the constraint penalty, with their weights.",
    6: "- HEAT LOAD (W_HL = 1.0): normalised integrated load Q/Q_target; the gate target is 165.716 J/cm2 "
       "- STAGNATION FLUX (W_q = 0.5): Fay-Riddell at the physical nose radius, normalised by the reference flux "
       "- BALLISTIC COEFFICIENT (W_beta = 0.5): beta = m/(C_d A) with A = pi R_max^2; mass moves beta, not the geometry "
       "- DRAG (W_Cd = 30): drag gain is rewarded; C_d,goal = 1.70 sits above the attainable maximum "
       "- CONSTRAINTS (Lambda_pen = 100): quadratic penalties for R_max > 3.0 m, body radius < 1.0 m and the payload cap",
}

VERIFIED_NOTES = {
    0: "Frame: RESULTS: THE VERIFIED COST",
    1: "Owner block: RESULTS",
    2: "Frame id: results-verified-cost",
    5: "<<<SLOT_BODY id=results-verified-cost>>>",
    3: "Target position: closing the results block, after the topologies and before overall progress.",
    4: "Note: The cost of the selected design, its screening prediction and its measured DSMC gate verdict.",
    6: "- ACCEPTED DESIGN: seed 42, x = [3.000 m, 0.050 m, 40.0 deg]; J = 4.9614, six scalloped toroids "
       "- SCREENING LOAD: Fay-Riddell predicted Q = 212.02 J/cm2, above the 165.716 J/cm2 gate target "
       "- DRAG: C_d = 1.5313; the drag-reward term dominates the accepted trade "
       "- MEASURED GATE: one 2200-step DSMC run measured 117.526 J/cm2: 29.08 % below target, accepted "
       "- WHY THE MEASURED LOAD DECIDES: the analytic scalar over-predicts by 44.57 %, so the verdict rests on DSMC",
}


def md5(path: Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()


def latin_counts(prs: Presentation) -> Counter:
    out: Counter = Counter()
    for slide in prs.slides:
        for elem in slide.element.iter():
            if elem.tag == NS + "latin":
                out[elem.get("typeface")] += 1
    return out


def effective_fonts(prs: Presentation) -> dict:
    out = {}
    for si, slide in enumerate(prs.slides, 1):
        for prefix, tf in [("B", None), ("N", None)]:
            if prefix == "B":
                frames = [(sh.name, sh.text_frame) for sh in slide.shapes if sh.has_text_frame]
            else:
                frames = ([("NOTES", slide.notes_slide.notes_text_frame)]
                          if slide.has_notes_slide else [])
            for shape_name, tf in frames:
                for pi, par in enumerate(tf.paragraphs):
                    par_lat = par._p.find(f"{NS}pPr/{NS}defRPr/{NS}latin")
                    par_font = par_lat.get("typeface") if par_lat is not None else None
                    for ri, run in enumerate(par.runs):
                        r_lat = run._r.find(f"{NS}rPr/{NS}latin")
                        out[(si, prefix, shape_name, pi, ri)] = (
                            r_lat.get("typeface") if r_lat is not None else par_font
                        )
    return out


R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def clone_slide(prs: Presentation, source_index: int):
    source = prs.slides[source_index]
    dest = prs.slides.add_slide(source.slide_layout)
    # remove any placeholders the layout created
    for shape in list(dest.shapes):
        el = shape.element
        el.getparent().remove(el)

    # Recreate the template's non-layout/non-notes relationships on the new
    # slide and build an rId remap, because the copied shape XML references
    # those rIds (the background PICTURE uses rId3 on the template).
    rid_map = {}
    for rel in source.part.rels.values():
        if rel.reltype in (RT.SLIDE_LAYOUT, RT.NOTES_SLIDE):
            continue
        if rel.is_external:
            new_rid = dest.part.rels.get_or_add_ext_rel(rel.reltype, rel.target_ref)
        else:
            new_rid = dest.part.rels.get_or_add(rel.reltype, rel.target_part)
        rid_map[rel.rId] = new_rid

    # copy every shape element, remapping relationship ids
    for shape in source.shapes:
        el = copy.deepcopy(shape.element)
        for node in el.iter():
            for attr in list(node.attrib):
                if attr.startswith("{" + R_NS + "}") and node.attrib[attr] in rid_map:
                    node.attrib[attr] = rid_map[node.attrib[attr]]
        dest.shapes._spTree.insert_element_before(el, "p:extLst")
    return dest


def clone_notes(source, dest) -> None:
    """Copy the template's notes paragraphs into the fresh notes slide."""
    if not source.has_notes_slide:
        return
    src_body = source.notes_slide.notes_text_frame._txBody
    dst_body = dest.notes_slide.notes_text_frame._txBody
    for p in list(dst_body.findall(f"{NS}p")):
        dst_body.remove(p)
    for p in src_body.findall(f"{NS}p"):
        dst_body.append(copy.deepcopy(p))


def set_runs(slide, edits) -> int:
    count = 0
    for shape_name, pi, ri, new in edits:
        shapes = [sh for sh in slide.shapes if sh.name == shape_name]
        if len(shapes) != 1:
            raise SystemExit(f"expected one {shape_name}, got {len(shapes)}")
        runs = shapes[0].text_frame.paragraphs[pi].runs
        if ri >= len(runs):
            raise SystemExit(f"{shape_name} P{pi} has no run {ri}")
        runs[ri].text = new
        count += 1
    return count


def set_notes(slide, mapping) -> int:
    tf = slide.notes_slide.notes_text_frame
    count = 0
    for pi, new in mapping.items():
        runs = tf.paragraphs[pi].runs
        if not runs:
            raise SystemExit(f"notes P{pi} has no runs")
        runs[0].text = new
        count += 1
    return count


def move_slide(prs, slide, before_title: str) -> None:
    lst = prs.slides._sldIdLst
    target = None
    for i, sld_id in enumerate(lst):
        s = prs.slides[i]
        title = next((sh.text for sh in s.shapes
                      if sh.name == "frame_title" and sh.has_text_frame), "")
        if title == before_title:
            target = sld_id
            break
    if target is None:
        raise SystemExit(f"cannot find slide titled {before_title}")
    sld_id = next(sid for sid in lst
                  if sid.rId == slide.part.partname and False) if False else None
    # find the sldId whose rId maps to our new slide's part
    for sid in lst:
        if prs.part.related_part(sid.rId).partname == slide.part.partname:
            sld_id = sid
            break
    if sld_id is None:
        raise SystemExit("new slide not in sldIdLst")
    lst.remove(sld_id)
    idx = list(lst).index(target)
    lst.insert(idx, sld_id)


def main() -> int:
    print("before md5:", md5(DECK))
    before = Presentation(str(DECK))
    fonts_before = effective_fonts(before)
    latin_before = latin_counts(before)
    print("slides before:", len(before.slides))

    if not BACKUP.exists():
        shutil.copy2(DECK, BACKUP)
        print("backup:", BACKUP.name)

    prs = Presentation(str(DECK))
    template = prs.slides[4]      # slide 5 (0-based 4)
    terms = clone_slide(prs, 4)
    verified = clone_slide(prs, 4)
    clone_notes(template, terms)
    clone_notes(template, verified)
    e1 = set_runs(terms, TERMS_BODY) + set_notes(terms, TERMS_NOTES)
    e2 = set_runs(verified, VERIFIED_BODY) + set_notes(verified, VERIFIED_NOTES)
    print("edits:", e1, e2)

    # place terms immediately after the methodology cost-function slide (S31)
    terms_title = "METHODOLOGY: THE COST FUNCTION"
    move_slide(prs, terms, "CONCEPT + GOVERNING EQUATION: THE GENETIC ALGORITHM")

    # place verified cost just before OVERALL PROGRESS (end of results block)
    move_slide(prs, verified, "OVERALL PROGRESS")

    prs.save(str(DECK))
    print("slides after:", len(Presentation(str(DECK)).slides))
    after = Presentation(str(DECK))
    fonts_after = effective_fonts(after)
    changed = {
        k: (fonts_before[k], fonts_after[k])
        for k in fonts_before.keys() & fonts_after.keys()
        if fonts_before[k] != fonts_after[k]
    }
    print("effective-font changes on existing runs:", len(changed))
    for k, v in list(changed.items())[:8]:
        print("  ", k, v)
    print("a:latin before:", dict(latin_before))
    print("a:latin after :", dict(latin_counts(after)))
    print("after md5:", md5(DECK))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
