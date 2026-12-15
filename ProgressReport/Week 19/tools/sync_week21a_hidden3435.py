#!/usr/bin/env python3
"""Rewrite the hidden double-pass slides 34/35 to the thesis's Loop 10x content.

Slide 34: the correction-factor equation slide. The equations are unchanged;
the old "first pass / second pass" wording and the old baked glossary image
are replaced with the thesis-accurate reworded plate.

Slide 35: the optimization-flowchart slide. The old three-band plate (with its
"reject and resample" feedback loop) is replaced by the thesis's single linear
Loop 10x chain, and the narrative is retitled around ten seeded runs + one
DSMC verification.

Text is replaced INSIDE existing runs only, so fonts/colours/structure stay.
"""

from __future__ import annotations

import hashlib
import shutil
from collections import Counter
from pathlib import Path

from pptx import Presentation

REPO = Path(
    "/Users/albertstarfield/Documents/NeoSchool14/for_someone"
    "/StellarOrion_HypersonicEdition"
)
WEEK = REPO / "ProgressReport" / "Week 21 A"
DECK = WEEK / "ProgressReport.pptx"
BACKUP = WEEK / "ProgressReport.pptx.pre_hidden34_35"
EQ_PNG = WEEK / "figures" / "thesis_equation_double_pass.png"
FLOW_PNG = WEEK / "figures" / "thesis_loop10x_plate.png"

# (slide, shape, para, run, old, new)
BODY = [
    # ---- slide 34: correction-factor equation ---------------------------
    (34, "frame_title", 0, 0,
     "CONCEPT + GOVERNING EQUATION: THE DOUBLE PASS",
     "CONCEPT + GOVERNING EQUATION: THE CORRECTION FACTOR"),
    (34, "figure_caption", 0, 0,
     "The correction factor of the second pass and the corrected cost it produces.",
     "The bounded fidelity ratio and the corrected cost it produces after selection."),
    (34, "slot:recall-methodology-equation-pipeline-gate", 0, 0,
     "Pass 1 searches in closed form and re-simulates only its own winner",
     "Ten seeded analytic GA runs choose one lowest-cost design"),
    (34, "card:recall-methodology-equation-pipeline-gate#3", 0, 0,
     "Pass 2 re-runs the same algorithm with the heat load weighted by c",
     "The corrected cost re-weights the heat load; no second search runs"),

    # ---- slide 35: thesis Loop 10x flowchart ----------------------------
    (35, "frame_title", 0, 0,
     "METHODOLOGY: THE OPTIMIZATION FLOWCHART",
     "METHODOLOGY: THE LOOP 10x PIPELINE"),
    (35, "figure_caption", 0, 0,
     "The validation pipeline of the engine, with the geometry optimization loop that feeds the next geometry back.",
     "The chapter 3 pipeline as one linear chain: literature, reference DSMC, validation, ten seeded runs, one verification and comparison."),
    (35, "figure_caption", 1, 0,
     "The double pass band of the source plate is dropped here: its second line was clipped in the source, so the text carries it.",
     "Every stage has exactly one successor: no decision diamond, no branch and no feedback loop."),
    (35, "slot:recall-methodology-optimization", 1, 0,
     "twelve stages, with the geometry loop under it.",
     "one linear chain of ten stages, no branch or feedback."),
    (35, "card:recall-methodology-optimization#1", 0, 0,
     "Loop:", "Loop 10x:"),
    (35, "card:recall-methodology-optimization#1", 1, 0,
     "design space, cost function, DSMC re-simulation, accept test.",
     "ten seeded analytic runs, closed form, no solver call."),
    (35, "card:recall-methodology-optimization#2", 0, 0,
     "Rejection:", "Selection:"),
    (35, "card:recall-methodology-optimization#2", 1, 0,
     "a resampling of the design space; an accepted geometry is kept.",
     "one lowest-cost design re-scored across the ten seeds."),
    (35, "card:recall-methodology-optimization#3", 0, 0,
     "Range:", "Verification:"),
    (35, "card:recall-methodology-optimization#3", 1, 0,
     "flight parameters through the export of fields and plots.",
     "one DSMC run on the selected design, 2200 steps."),
    (35, "card:recall-methodology-optimization#4", 0, 0,
     "Same pipeline:", "Order:"),
    (35, "card:recall-methodology-optimization#4", 1, 0,
     "these twelve steps are the five stages of slide 5 at build detail.",
     "literature, reference DSMC, validation, search, one run, comparison."),
    (35, "figure_source", 0, 0,
     "Source: fignew_pipeline.png from CurrentThesisFinalReport/figures, cropped above the double pass band whose second line the source clipped.",
     "Source: fignew_pipeline.png from CurrentThesisFinalReport/figures, redrawn as one horizontal chain."),
    (35, "slot_footer", 0, 0,
     "The pipeline and the optimization loop. The narration stays editable in PowerPoint.",
     "The thesis pipeline and its Loop 10x search. The narration stays editable in PowerPoint."),
]

# (slide, notes para, old, new)
NOTES = [
    (34, 0, "Frame: GOVERNING EQUATION: THE DOUBLE PASS",
     "Frame: GOVERNING EQUATION: THE CORRECTION FACTOR"),
    (34, 4,
     "Note: The correction factor that ties the second pass back to the solver, and the cost it corrects.",
     "Note: The bounded fidelity ratio taken within the selected run, and the cost it corrects after selection."),
    (34, 6,
     "- Pass 1 searches in closed form and re-simulates only its own winner",
     "- Ten seeded analytic GA runs choose one lowest-cost design"),
    (34, 9,
     "- Pass 2 re-runs the same algorithm with the heat load weighted by c",
     "- The corrected cost re-weights the heat load; no second search runs"),
    (34, 13,
     "caption: The correction factor of the second pass and the corrected cost it produces.",
     "caption: The bounded fidelity ratio and the corrected cost it produces after selection."),
    (34, 12,
     "path: /Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition/ProgressReport/Week 21/figures/thesis_equation_double_pass.png",
     "path: /Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition/ProgressReport/Week 21 A/figures/thesis_equation_double_pass.png"),
    (35, 0, "Frame: METHODOLOGY: THE OPTIMIZATION FLOWCHART",
     "Frame: METHODOLOGY: THE LOOP 10x PIPELINE"),
    (35, 4,
     "Note: The twelve stage validation pipeline of the engine and the geometry optimization loop that closes it, taken from the thesis figure without modification.",
     "Note: The thesis chapter 3 pipeline as one linear chain, with the ten-seed analytic search and the single DSMC verification on the selected design."),
    (35, 6, "- Pipeline: twelve stages, with the geometry loop under it.",
     "- Pipeline: one linear chain of ten stages, no branch or feedback."),
    (35, 7, "- Loop: design space, cost function, DSMC re-simulation, accept test.",
     "- Loop 10x: ten seeded analytic runs, closed form, no solver call."),
    (35, 8, "- Rejection: a resampling of the design space; an accepted geometry is kept.",
     "- Selection: one lowest-cost design re-scored across the ten seeds."),
    (35, 9, "- Range: flight parameters through the export of fields and plots.",
     "- Verification: one DSMC run on the selected design, 2200 steps."),
    (35, 10, "- Same pipeline: these twelve steps are the five stages of slide 5 at build detail.",
     "- Order: literature, reference DSMC, validation, search, one run, comparison."),
    (35, 13,
     "path: /Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition/ProgressReport/Week 21/figures/thesis_optimization_flowchart_deck.png",
     "path: /Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition/ProgressReport/Week 21 A/figures/thesis_loop10x_plate.png"),
    (35, 14,
     "caption: The validation pipeline of the engine, with the geometry optimization loop that feeds the next geometry back.",
     "caption: The chapter 3 pipeline as one linear chain: literature, reference DSMC, validation, ten seeded runs, one verification and comparison."),
    (35, 15,
     "The double pass band of the source plate is dropped here: its second line was clipped in the source, so the text carries it.",
     "Every stage has exactly one successor: no decision diamond, no branch and no feedback loop."),
    (35, 16,
     "source: Source: fignew_pipeline.png from CurrentThesisFinalReport/figures, cropped above the double pass band whose second line the source clipped.",
     "source: Source: fignew_pipeline.png from CurrentThesisFinalReport/figures, redrawn as one horizontal chain."),
]


def md5(path):
    return hashlib.md5(path.read_bytes()).hexdigest()


def embedded_md5(prs, slide_no, shape_name):
    shp = [s for s in prs.slides[slide_no - 1].shapes if s.name == shape_name]
    if len(shp) != 1:
        return None
    rid = shp[0]._element.blip_rId
    part = shp[0].part.related_part(rid)
    return hashlib.md5(part.blob).hexdigest()


def replace_image(prs, slide_no, shape_name, png):
    shp = [s for s in prs.slides[slide_no - 1].shapes if s.name == shape_name]
    if len(shp) != 1:
        raise SystemExit(f"slide {slide_no}: expected one {shape_name}")
    rid = shp[0]._element.blip_rId
    part = shp[0].part.related_part(rid)
    part._blob = png.read_bytes()
    return len(part.blob)


def effective_fonts(prs):
    ns = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    out = {}
    for si, slide in enumerate(prs.slides, 1):
        for shp in slide.shapes:
            if not shp.has_text_frame:
                continue
            for pi, par in enumerate(shp.text_frame.paragraphs):
                pl = par._p.find(f"{ns}pPr/{ns}defRPr/{ns}latin")
                pf = pl.get("typeface") if pl is not None else None
                for ri, run in enumerate(par.runs):
                    rl = run._r.find(f"{ns}rPr/{ns}latin")
                    out[(si, shp.name, pi, ri)] = rl.get("typeface") if rl is not None else pf
        if slide.has_notes_slide:
            for pi, par in enumerate(slide.notes_slide.notes_text_frame.paragraphs):
                pl = par._p.find(f"{ns}pPr/{ns}defRPr/{ns}latin")
                pf = pl.get("typeface") if pl is not None else None
                for ri, run in enumerate(par.runs):
                    rl = run._r.find(f"{ns}rPr/{ns}latin")
                    out[(si, "NOTES", pi, ri)] = rl.get("typeface") if rl is not None else pf
    return out


def main():
    print("before md5:", md5(DECK))
    before = Presentation(str(DECK))
    fonts_before = effective_fonts(before)
    print("eq image before:", embedded_md5(before, 34, "figure:recall-methodology-equation-pipeline-gate_image"))
    print("flow image before:", embedded_md5(before, 35, "figure:recall-methodology-optimization_image"))

    if not BACKUP.exists():
        shutil.copy2(DECK, BACKUP)
        print("backup:", BACKUP.name)

    prs = Presentation(str(DECK))
    edits = 0
    for sn, shape, pi, ri, old, new in BODY:
        shapes = [s for s in prs.slides[sn - 1].shapes if s.name == shape]
        if len(shapes) != 1:
            raise SystemExit(f"slide {sn}: expected one {shape}, got {len(shapes)}")
        runs = shapes[0].text_frame.paragraphs[pi].runs
        if ri >= len(runs):
            raise SystemExit(f"slide {sn} {shape} P{pi} has no run {ri}")
        if runs[ri].text != old:
            raise SystemExit(f"slide {sn} {shape} P{pi}R{ri} mismatch: {runs[ri].text!r} != {old!r}")
        runs[ri].text = new
        edits += 1

    for sn, ni, old, new in NOTES:
        slide = prs.slides[sn - 1]
        runs = slide.notes_slide.notes_text_frame.paragraphs[ni].runs
        if len(runs) != 1:
            raise SystemExit(f"slide {sn} notes P{ni} has {len(runs)} runs")
        if runs[0].text != old:
            raise SystemExit(f"slide {sn} notes P{ni} mismatch: {runs[0].text[:100]!r} != {old[:100]!r}")
        runs[0].text = new
        edits += 1

    n_eq = replace_image(prs, 34, "figure:recall-methodology-equation-pipeline-gate_image", EQ_PNG)
    n_flow = replace_image(prs, 35, "figure:recall-methodology-optimization_image", FLOW_PNG)
    print("image bytes:", n_eq, n_flow)
    prs.save(str(DECK))
    print("edits applied:", edits)

    after = Presentation(str(DECK))
    fonts_after = effective_fonts(after)
    changed = {k: (fonts_before[k], fonts_after[k]) for k in fonts_before.keys() & fonts_after.keys()
               if fonts_before[k] != fonts_after[k]}
    print("effective-font changes:", len(changed))
    print("eq image after:", embedded_md5(after, 34, "figure:recall-methodology-equation-pipeline-gate_image"))
    print("flow image after:", embedded_md5(after, 35, "figure:recall-methodology-optimization_image"))
    print("slides:", len(before.slides), "->", len(after.slides))
    print("after md5:", md5(DECK))


if __name__ == "__main__":
    main()
