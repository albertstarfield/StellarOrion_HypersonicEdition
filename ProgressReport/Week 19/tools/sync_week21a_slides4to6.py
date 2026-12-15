#!/usr/bin/env python3
"""Align the Week 21 A deck's slides 4-6 with the thesis text.

The three opening recall frames were written before the thesis settled on
its final wording. This script replaces text INSIDE the existing runs only,
so the deck's fonts, colours, run structure and shapes are untouched.

Sources (authoritative):
  CurrentThesisFinalReport/chapter_01_introduction.tex
      Research Objective (36-44), Research Gap (46-56),
      Novelty and Contributions (58-69), Scope and Limitations (71-79),
      PINN as future work (53, 66, 116-118).
  CurrentThesisFinalReport/chapter_02_literature_review.tex
      Summary of Literature Review (1307-1324), the five pillars.

Usage:
    .../Week 19/.venv/bin/python3 Week19/tools/sync_week21a_slides4to6.py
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
BACKUP = WEEK / "ProgressReport.pptx.pre_slide4to6"

# (slide, shape name, paragraph index, run index, old exact text, new text)
BODY: list[tuple[int, str, int, int, str, str]] = [
    # ---- slide 4: objective and scope ------------------------------------
    (4, "slot:recall-tujuan-scope", 0, 1,
     "build and validate one framework that predicts a HIAD aerothermal load and ",
     "develop and validate a two-fidelity framework: a closed-form analytic cost drives the search, and "),
    (4, "slot:recall-tujuan-scope", 0, 2,
     "optimises", "one"),
    (4, "slot:recall-tujuan-scope", 0, 3,
     " its geometry for survivability, using SPARTA DSMC and a genetic algorithm.",
     " SPARTA DSMC verification checks the selected geometry and its IRVE-3 flight loads."),

    (4, "card:recall-tujuan-scope#1", 0, 1,
     "rigid, fully inflated 6-toroid HIAD; 5-species air with VSS collisions; 0.01 < ",
     "fully inflated six-toroid, 60-degree scalloped OML; 5-species VSS air; 0.01 < "),
    (4, "card:recall-tujuan-scope#1", 0, 3,
     " < 1 at 50 to 60 km; 2D axisymmetric or 3D; GA on an analytic cost.",
     " < 1 at 50-60 km; 2D axisymmetric at alpha = 0, 3D off-axis; ten-seed analytic GA."),

    (4, "card:recall-tujuan-scope#2", 0, 1,
     "the fully inflated shape is frozen for the run: no pressure-load deflection, no fabric wrinkling, no ablation or recession, and no fluid-structure coupling.",
     "the fully inflated outer mould line is frozen: no pressure-load deflection, fabric wrinkling, ablation or recession, and no fluid-structure coupling."),

    (4, "card:recall-tujuan-scope#3", 0, 0,
     "• HOW IT IS CHECKED: Sutton-Graves and SPARTA surface quantities against IRVE-3 flight data, a five-level grid independence study, and a fixed seed 42 for re-runs.",
     "• HOW IT IS CHECKED: IRVE-3 flight validation, a five-level grid study, one 2200-step verification of the selected design, and ten fixed seeds 42-51."),

    (4, "slot_footer", 0, 0,
     "Out of scope: packing and deployment mechanics, toroid structural sizing and the PINN path; the FTPS itself is flexible, only its shape is frozen.",
     "Out of scope: deployment mechanics, structural sizing, full trajectories and the PINN path (future work); the FTPS is flexible, only its shape is frozen."),

    # ---- slide 5: the five pillars of the literature review --------------
    (5, "slot:recall-literature-themes", 1, 0,
     "continuum breakdown, shock layers and the rarefied regime above 50 km",
     "strong shocks, real-gas effects and scalloping-driven shock-boundary-layer interaction (Ma > 10)"),
    (5, "card:recall-literature-themes#1", 0, 0,
     "Aerothermodynamics:", "Continuum CFD:"),
    (5, "card:recall-literature-themes#1", 1, 0,
     "Sutton-Graves and Fay-Riddell heating, and the IRVE-3 flight record",
     "Navier-Stokes and RANS SST k-omega, valid only where Kn < 0.001"),
    (5, "card:recall-literature-themes#2", 0, 0,
     "TPS technology:", "Kinetic theory and DSMC:"),
    (5, "card:recall-literature-themes#2", 1, 0,
     "inflatable decelerators, HIAD and LOFTID, and their material generations",
     "the Boltzmann equation, VSS collisions and the mean free path at Kn about 0.03 near 52 km"),
    (5, "card:recall-literature-themes#3", 0, 0,
     "Geometry:", "Parametric HIAD geometry:"),
    (5, "card:recall-literature-themes#3", 1, 0,
     "scalloping, shock boundary layer interaction, recirculation and localised peak heating",
     "five design variables and two governing equations on the Rapisarda IRVE-3 baseline"),
    (5, "card:recall-literature-themes#4", 0, 0,
     "Numerics:", "Optimization theory:"),
    (5, "card:recall-literature-themes#4", 1, 0,
     "kinetic theory and the Boltzmann equation, then DSMC with VSS collisions",
     "ten seeded analytic GA runs, best-of-ten selection; DSMC reserved for validation"),
    (5, "slot_footer", 0, 0,
     "The review themes behind the method. The narration stays editable in PowerPoint.",
     "The five pillars named in the thesis review. The narration stays editable in PowerPoint."),

    # ---- slide 6: the thesis's three gaps and its novelty claim ----------
    (6, "slot:recall-literature-gap", 1, 0,
     "HIAD aerothermal work is mostly continuum CFD, invalid above 50 km where Kn exceeds 0.01",
     "continuum CFD cannot represent 0.01 < Kn < 1 above 50 km; particle DSMC is rarely applied to HIAD shape optimization"),
    (6, "card:recall-literature-gap#1", 1, 0,
     "design studies are manual parametric sweeps, with no geometry generation coupled to DSMC",
     "manual parametric sweeps with individual CFD runs; no framework couples automated geometry generation, DSMC and a GA"),
    (6, "card:recall-literature-gap#2", 1, 0,
     "survivability is not optimised jointly on heat load, peak flux, ballistic coefficient and mass",
     "ballistic coefficient, peak heating, heat load and structural mass are not optimised jointly on a closed-form cost"),
    (6, "card:recall-literature-gap#3", 1, 0,
     "one pipeline coupling CadQuery geometry, SPARTA DSMC and a genetic algorithm on an analytic cost",
     "first integrated CadQuery-SPARTA-GA framework: ten seeded analytic runs, one selected design, one DSMC verification"),
    (6, "slot_footer", 0, 0,
     "The gap the thesis claims, stated before the method. The narration stays editable in PowerPoint.",
     "The three gaps the thesis names and the claim it makes against them. The narration stays editable in PowerPoint."),
]

# (slide, notes paragraph index, old exact text, new text)
NOTES: list[tuple[int, int, str, str]] = [
    (4, 6,
     "- • THE OBJECTIVE: build and validate one framework that predicts a HIAD aerothermal load and optimises its geometry for survivability, using SPARTA DSMC and a genetic algorithm.",
     "- • THE OBJECTIVE: develop and validate a two-fidelity framework: a closed-form analytic cost drives the search, and one SPARTA DSMC verification checks the selected geometry and its IRVE-3 flight loads."),
    (4, 7,
     "- • THE SCOPE: rigid, fully inflated 6-toroid HIAD; 5-species air with VSS collisions; 0.01 < Kn < 1 at 50 to 60 km; 2D axisymmetric or 3D; GA on an analytic cost.",
     "- • THE SCOPE: fully inflated six-toroid, 60-degree scalloped OML; 5-species VSS air; 0.01 < Kn < 1 at 50-60 km; 2D axisymmetric at alpha = 0, 3D off-axis; ten-seed analytic GA."),
    (4, 8,
     "- • WHAT RIGID MEANS: the fully inflated shape is frozen for the run: no pressure-load deflection, no fabric wrinkling, no ablation or recession, and no fluid-structure coupling.",
     "- • WHAT RIGID MEANS: the fully inflated outer mould line is frozen: no pressure-load deflection, fabric wrinkling, ablation or recession, and no fluid-structure coupling."),
    (4, 9,
     "- • HOW IT IS CHECKED: Sutton-Graves and SPARTA surface quantities against IRVE-3 flight data, a five-level grid independence study, and a fixed seed 42 for re-runs.",
     "- • HOW IT IS CHECKED: IRVE-3 flight validation, a five-level grid study, one 2200-step verification of the selected design, and ten fixed seeds 42-51."),
    (5, 4,
     "Note: The five themes the literature chapter actually reviews, which the deck previously compressed into one picture.",
     "Note: The five pillars named in the summary of the thesis literature review: hypersonic aerodynamics, continuum CFD, kinetic theory and DSMC, parametric HIAD geometry and optimization theory."),
    (5, 6,
     "- Hypersonic aerodynamics: continuum breakdown, shock layers and the rarefied regime above 50 km Aerothermodynamics: Sutton-Graves and Fay-Riddell heating, and the IRVE-3 flight record TPS technology: inflatable decelerators, HIAD and LOFTID, and their material generations Geometry: scalloping, shock boundary layer interaction, recirculation and localised peak heating Numerics: kinetic theory and the Boltzmann equation, then DSMC with VSS collisions",
     "- Hypersonic aerodynamics: strong shocks, real-gas effects and scalloping-driven shock-boundary-layer interaction (Ma > 10) Continuum CFD: Navier-Stokes and RANS SST k-omega, valid only where Kn < 0.001 Kinetic theory and DSMC: the Boltzmann equation, VSS collisions and the mean free path at Kn about 0.03 near 52 km Parametric HIAD geometry: five design variables and two governing equations on the Rapisarda IRVE-3 baseline Optimization theory: ten seeded analytic GA runs, best-of-ten selection; DSMC reserved for validation"),
    (6, 6,
     "- Gap one: HIAD aerothermal work is mostly continuum CFD, invalid above 50 km where Kn exceeds 0.01 Gap two: design studies are manual parametric sweeps, with no geometry generation coupled to DSMC Gap three: survivability is not optimised jointly on heat load, peak flux, ballistic coefficient and mass Novelty: one pipeline coupling CadQuery geometry, SPARTA DSMC and a genetic algorithm on an analytic cost",
     "- Gap one: continuum CFD cannot represent 0.01 < Kn < 1 above 50 km; particle DSMC is rarely applied to HIAD shape optimization Gap two: manual parametric sweeps with individual CFD runs; no framework couples automated geometry generation, DSMC and a GA Gap three: ballistic coefficient, peak heating, heat load and structural mass are not optimised jointly on a closed-form cost Novelty: first integrated CadQuery-SPARTA-GA framework: ten seeded analytic runs, one selected design, one DSMC verification"),
]


def md5(path: Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()


def latin_counts(prs: Presentation) -> Counter:
    ns = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    out: Counter = Counter()
    for slide in prs.slides:
        for elem in slide.element.iter():
            if elem.tag == ns + "latin":
                out[elem.get("typeface")] += 1
    return out


def effective_fonts(prs: Presentation) -> dict:
    """Effective font per run: run rPr latin, else paragraph defRPr latin."""
    ns = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    out = {}
    for si, slide in enumerate(prs.slides, 1):
        for shp in slide.shapes:
            if not shp.has_text_frame:
                continue
            for pi, par in enumerate(shp.text_frame.paragraphs):
                par_lat = par._p.find(f"{ns}pPr/{ns}defRPr/{ns}latin")
                par_font = par_lat.get("typeface") if par_lat is not None else None
                for ri, run in enumerate(par.runs):
                    r_lat = run._r.find(f"{ns}rPr/{ns}latin")
                    out[(si, shp.name, pi, ri)] = (
                        r_lat.get("typeface") if r_lat is not None else par_font
                    )
        if slide.has_notes_slide:
            for pi, par in enumerate(slide.notes_slide.notes_text_frame.paragraphs):
                par_lat = par._p.find(f"{ns}pPr/{ns}defRPr/{ns}latin")
                par_font = par_lat.get("typeface") if par_lat is not None else None
                for ri, run in enumerate(par.runs):
                    r_lat = run._r.find(f"{ns}rPr/{ns}latin")
                    out[(si, "NOTES", pi, ri)] = (
                        r_lat.get("typeface") if r_lat is not None else par_font
                    )
    return out


def main() -> int:
    print("before md5:", md5(DECK))
    before = Presentation(str(DECK))
    fonts_before = effective_fonts(before)
    latin_before = latin_counts(before)
    n_slides_before = len(before.slides)
    n_shapes_before = sum(1 for s in before.slides for sh in s.shapes)

    if not BACKUP.exists():
        shutil.copy2(DECK, BACKUP)
        print("backup:", BACKUP.name)

    prs = Presentation(str(DECK))
    edits = 0
    for sn, shape_name, pi, ri, old, new in BODY:
        slide = prs.slides[sn - 1]
        shapes = [sh for sh in slide.shapes if sh.name == shape_name]
        if len(shapes) != 1:
            raise SystemExit(f"slide {sn}: expected one {shape_name}, got {len(shapes)}")
        runs = shapes[0].text_frame.paragraphs[pi].runs
        if ri >= len(runs):
            raise SystemExit(f"slide {sn} {shape_name} P{pi} has no run {ri}")
        run = runs[ri]
        if run.text != old:
            raise SystemExit(
                f"slide {sn} {shape_name} P{pi}R{ri} text mismatch:\n"
                f"  expected {old!r}\n  found    {run.text!r}"
            )
        run.text = new
        edits += 1

    for sn, ni, old, new in NOTES:
        slide = prs.slides[sn - 1]
        if not slide.has_notes_slide:
            raise SystemExit(f"slide {sn}: no notes slide")
        runs = slide.notes_slide.notes_text_frame.paragraphs[ni].runs
        if len(runs) != 1:
            raise SystemExit(f"slide {sn} notes P{ni} has {len(runs)} runs")
        if runs[0].text != old:
            raise SystemExit(
                f"slide {sn} notes P{ni} text mismatch:\n"
                f"  expected {old[:120]!r}\n  found    {runs[0].text[:120]!r}"
            )
        runs[0].text = new
        edits += 1

    prs.save(str(DECK))
    print("edits applied:", edits)

    after = Presentation(str(DECK))
    fonts_after = effective_fonts(after)
    if fonts_before.keys() != fonts_after.keys():
        added = fonts_after.keys() - fonts_before.keys()
        removed = fonts_before.keys() - fonts_after.keys()
        print("RUN STRUCTURE CHANGED! added:", added, "removed:", removed)
    changed = {
        k: (fonts_before[k], fonts_after[k])
        for k in fonts_before.keys() & fonts_after.keys()
        if fonts_before[k] != fonts_after[k]
    }
    print("effective-font changes:", len(changed))
    for k, v in list(changed.items())[:10]:
        print("  ", k, v)
    print("a:latin before:", dict(latin_before))
    print("a:latin after :", dict(latin_counts(after)))
    print("slides:", n_slides_before, "->", len(after.slides))
    print("shapes:", n_shapes_before, "->",
          sum(1 for s in after.slides for sh in s.shapes))
    print("after md5:", md5(DECK))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
