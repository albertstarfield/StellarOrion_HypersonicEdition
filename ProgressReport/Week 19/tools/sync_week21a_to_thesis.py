#!/usr/bin/env python3
"""Bring the user's Week 21 A deck in line with the rebuilt thesis.

Scope: visible slides only. Hidden slides 4/34/35 are the user's deliberate
archive of the old double-pass slides, so they are left untouched.

Every edit replaces text INSIDE existing runs; no paragraph or run is added
or removed, and no font attribute is rewritten.
"""

from __future__ import annotations

import hashlib
import shutil
from pathlib import Path

from pptx import Presentation

DECK = Path(
    "/Users/albertstarfield/Documents/NeoSchool14/for_someone"
    "/StellarOrion_HypersonicEdition/ProgressReport/Week 21 A/ProgressReport.pptx"
)
BACKUP = DECK.with_name("ProgressReport.pptx.pre_thesis_sync")

# (slide number, old, new)
BODY = [
    (22, "eps 0.75", "eps 0.80"),
    (23, "eps 0.75, k 0.20", "eps 0.80 in the runs, k 0.20"),
    (31, "over 38 generations.", "across the ten seeded runs, 30 to 51 generations."),
    (33, "BLX-alpha crossover 0.7, alpha 0.5", "uniform crossover 0.7"),
    (
        33,
        "The campaign stopped on stagnation after 38 generations, 1900 evaluations",
        "Ten seeded runs converged in 1550 to 2600 evaluations, 30 to 51 generations",
    ),
    (43, "236 pages", "229 pages"),
    (43, "compiled 9 November 2026", "compiled 3 December 2026"),
    (43, "the two-pass table.", "the ten-seed campaign table."),
    (
        45,
        "the two DSMC re-simulations stay the only physical check.",
        "one post-search DSMC run on the selected design is the physical check.",
    ),
    (45, "which now builds 236 pages", "which now builds 229 pages"),
]

NOTES = [
    (
        "ProgressReport/Week 21/figures",
        "ProgressReport/Week 21 A/figures",
    ),
    (
        "- Loop: design space, cost function, DSMC re-simulation, accept test.",
        "- Loop 10x: ten closed-form seeds, one design selected, one DSMC run.",
    ),
    (
        "- Rejection: a resampling of the design space; an accepted geometry is kept.",
        "- Selection: the lowest-cost design is kept; there is no second search.",
    ),
    (
        "- Same pipeline: these twelve steps are the five stages of slide 5 at build detail.",
        "- Same pipeline: this chain is the five stages of slide 5 at build detail.",
    ),
    (
        "The twelve stage validation pipeline of the engine and the geometry "
        "optimization loop that closes it, taken from the thesis figure without "
        "modification.",
        "The single-chain methodology pipeline with the Loop 10x search and one "
        "post-search DSMC run, taken from the thesis figure.",
    ),
    (
        "The double pass band of the source plate is dropped here: its second "
        "line was clipped in the source, so the text carries it.",
        "The Loop 10x stage and the single solver run replace the old optimization loop.",
    ),
    (
        "cropped above the double pass band whose second line the source clipped.",
        "redrawn as one chain for this deck.",
    ),
    (
        "- Gate pass 1 grew to 1.597 m and failed at 175.580, pass 2 shrank to "
        "0.803 m and passed at 117.526",
        "- Gate: the seed-42 design at X1 = 3.0 m measured 117.526 J/cm2 against "
        "the 165.716 target, accepted 29.08 percent below it",
    ),
    ("236 pages", "229 pages"),
    ("compiled 9 November 2026", "compiled 3 December 2026"),
    ("built on 2026-11-09 at 11:48 WIB", "built on 2026-12-03 at 12:16 WIB"),
    (
        "- What remains open is the screening cost: the two DSMC re-simulations "
        "stay the only physical check.",
        "- What remains open is the screening cost: one post-search DSMC run on "
        "the selected design is the physical check.",
    ),
]

# Slides whose notes may still contain the old double-pass narration.
NOTES_SLIDES = {36, 37, 39, 40, 41, 43, 45, 31, 33}


def effective_fonts(prs: Presentation):
    """Effective font of every run, keyed by (slide, shape, para, run)."""
    out = {}
    ns = {
        "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
        "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    }
    for si, slide in enumerate(prs.slides, 1):
        frames = [sh for sh in slide.shapes if sh.has_text_frame]
        if slide.has_notes_slide:
            frames.append(slide.notes_slide.notes_text_frame)
        for sh in frames:
            for pi, para in enumerate(sh.text_frame.paragraphs if hasattr(sh, "text_frame") else sh.paragraphs):
                defRPr = para._p.find("a:pPr/a:defRPr", ns)
                default = None
                if defRPr is not None:
                    lat = defRPr.find("a:latin", ns)
                    if lat is not None:
                        default = lat.get("typeface")
                for ri, run in enumerate(para.runs):
                    lat = run._r.find("a:rPr/a:latin", ns)
                    out[(si, sh.name if hasattr(sh, "name") else "notes", pi, ri)] = (
                        lat.get("typeface") if lat is not None else default
                    )
    return out


def main() -> int:
    before_fonts = effective_fonts(Presentation(str(DECK)))
    before = Presentation(str(DECK))
    before_text = [
        (i, sh.name, sh.text_frame.text)
        for i, s in enumerate(before.slides, 1)
        for sh in s.shapes
        if sh.has_text_frame
    ]

    shutil.copy2(DECK, BACKUP)
    prs = Presentation(str(DECK))
    counts: dict[str, int] = {}

    for si, slide in enumerate(prs.slides, 1):
        hidden = slide.element.get("show") == "0"
        for shape in slide.shapes:
            if not shape.has_text_frame:
                continue
            for para in shape.text_frame.paragraphs:
                # Cover date is split over two runs.
                if si == 1 and shape.name == "cover_author_block":
                    texts = [r.text for r in para.runs]
                    if texts == ["9", " November 2026"]:
                        para.runs[0].text = "3"
                        para.runs[1].text = " December 2026"
                        counts["cover date"] = counts.get("cover date", 0) + 1
                for sn, old, new in BODY:
                    if si != sn or hidden:
                        continue
                    for run in para.runs:
                        if old in run.text:
                            run.text = run.text.replace(old, new)
                            key = f"body s{si}: {old[:38]}"
                            counts[key] = counts.get(key, 0) + 1

        if si in NOTES_SLIDES and slide.has_notes_slide and not hidden:
            nt = slide.notes_slide.notes_text_frame
            for para in nt.paragraphs:
                for run in para.runs:
                    for old, new in NOTES:
                        if old in run.text:
                            run.text = run.text.replace(old, new)
                            counts[f"notes: {old[:38]}"] = (
                                counts.get(f"notes: {old[:38]}", 0) + 1
                            )

    prs.save(str(DECK))

    after = Presentation(str(DECK))
    after_fonts = effective_fonts(after)
    after_text = [
        (i, sh.name, sh.text_frame.text)
        for i, s in enumerate(after.slides, 1)
        for sh in s.shapes
        if sh.has_text_frame
    ]

    print("EDITS:")
    for k in sorted(counts):
        print(f"  {counts[k]:>2}x  {k}")
    print(f"\nslides: {len(before.slides)} -> {len(after.slides)}")
    print(f"shapes with text: {len(before_text)} -> {len(after_text)}")
    print(f"font entries: {len(before_fonts)} -> {len(after_fonts)}")
    changed_fonts = {
        k: (before_fonts.get(k), after_fonts.get(k))
        for k in set(before_fonts) | set(after_fonts)
        if before_fonts.get(k) != after_fonts.get(k)
    }
    print(f"font changes: {len(changed_fonts)} {list(changed_fonts.items())[:5]}")
    print(f"md5: {hashlib.md5(DECK.read_bytes()).hexdigest()}  {DECK.stat().st_size} B")
    print(f"backup: {BACKUP.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
