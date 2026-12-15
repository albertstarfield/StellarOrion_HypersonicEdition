#!/usr/bin/env python3
"""Fix slide 31 caption/source and notes to match the regenerated ten-seed figure.

Only text INSIDE existing runs is replaced. No font, shape or slide changes.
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
BACKUP = WEEK / "ProgressReport.pptx.pre_s31_text"

OLD_CAP = (
    "The recorded convergence of the composite cost of the genetic algorithm "
    "across the ten seeded runs, 30 to 51 generations."
)
NEW_CAP = (
    "The ten seeded runs spend 1550 to 2600 evaluations, 30 to 51 generations, "
    "all reaching the same cost J = 4.9614."
)
OLD_SRC = (
    "Source: ga_convergence.png from CurrentThesisFinalReport/figures, drawn by "
    "figures/make_ga_figures.py from the recorded campaign."
)
NEW_SRC = (
    "Source: thesis_ga_ten_seed.png, drawn from "
    "stellarorion_program_proc/results/seeded_ga_campaign/campaign.json."
)
OLD_NOTE = (
    "Note: The objective that every candidate is scored against, and its "
    "recorded convergence."
)
NEW_NOTE = (
    "Note: The objective that every candidate is scored against, and what the "
    "ten seeded runs cost to reach it."
)
OLD_PATH = "path: /Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition/ProgressReport/Week 21 A/figures/thesis_ga_convergence.png"
NEW_PATH = "path: /Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition/ProgressReport/Week 21 A/figures/thesis_ga_ten_seed.png"

# (shape name or "NOTES", para, run, old, new)
EDITS = [
    ("figure_caption", 0, 0, OLD_CAP, NEW_CAP),
    ("figure_source", 0, 0, OLD_SRC, NEW_SRC),
    ("NOTES", 4, 0, OLD_NOTE, NEW_NOTE),
    ("NOTES", 12, 0, OLD_PATH, NEW_PATH),
    ("NOTES", 13, 0, "caption: " + OLD_CAP, "caption: " + NEW_CAP),
    ("NOTES", 14, 0, "source: " + OLD_SRC, "source: " + NEW_SRC),
]


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def latin_counts(prs: Presentation) -> Counter:
    ns = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    out: Counter = Counter()
    for slide in prs.slides:
        for elem in slide.element.iter():
            if elem.tag == ns + "latin":
                out[elem.get("typeface")] += 1
    return out


def main() -> int:
    print("before md5:", md5(DECK))
    before = Presentation(str(DECK))
    before_latin = latin_counts(before)
    if not BACKUP.exists():
        shutil.copy2(DECK, BACKUP)
        print("backup:", BACKUP.name)

    prs = Presentation(str(DECK))
    slide = prs.slides[30]  # slide 31
    notes = slide.notes_slide.notes_text_frame
    for target, pi, ri, old, new in EDITS:
        if target == "NOTES":
            run = notes.paragraphs[pi].runs[ri]
            label = f"NOTES P{pi}R{ri}"
        else:
            shapes = [s for s in slide.shapes if s.name == target]
            if len(shapes) != 1:
                raise SystemExit(f"expected one {target}, got {len(shapes)}")
            run = shapes[0].text_frame.paragraphs[pi].runs[ri]
            label = f"{target} P{pi}R{ri}"
        if run.text != old:
            raise SystemExit(f"{label} mismatch:\n expected {old!r}\n found    {run.text!r}")
        run.text = new
        print("edited:", label)

    prs.save(str(DECK))
    after = Presentation(str(DECK))
    print("a:latin before:", dict(before_latin))
    print("a:latin after :", dict(latin_counts(after)))
    print("slides:", len(before.slides), "->", len(after.slides))
    print("shapes:", sum(1 for s in before.slides for sh in s.shapes), "->",
          sum(1 for s in after.slides for sh in s.shapes))
    print("after md5:", md5(DECK))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
