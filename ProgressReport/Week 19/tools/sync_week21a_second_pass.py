#!/usr/bin/env python3
"""Second pass: remaining stale strings in notes and slide 38 of Week 21 A.

Hidden slides 4/34/35 are deliberately left alone. Edits replace text
inside existing runs only, so no run/paragraph/font is changed.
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
BACKUP = DECK.with_name("ProgressReport.pptx.pre_second_pass")

# Applied to NOTES of every visible slide.
NOTES_ALL = [
    (
        "/ProgressReport/Week 21/figures",
        "/ProgressReport/Week 21 A/figures",
    ),
]

# Applied to NOTES of specific slides only.
NOTES_BY_SLIDE = {
    23: [("eps 0.75", "eps 0.80")],
    31: [
        (
            "over 38 generations.",
            "across the ten seeded runs, 30 to 51 generations.",
        )
    ],
    33: [
        (
            "Tournament selection k = 3, BLX-alpha crossover 0.7, alpha 0.5",
            "Tournament selection k = 3, uniform crossover 0.7",
        ),
        (
            "The campaign stopped on stagnation after 38 generations, "
            "1900 evaluations",
            "Ten seeded runs converged in 1550 to 2600 evaluations, "
            "30 to 51 generations",
        ),
    ],
    38: [
        ("the pass-2 optimised body", "the selected design"),
        ("the pass-2 body", "the selected design"),
        ("pass-2 surface", "selected-design surface"),
        (
            "the slide after the double-pass governing equation",
            "the slide after the correction-factor governing equation",
        ),
        (
            "validation_optimized_round2/paraview/surf_2200.vtu",
            "validation_optimized/paraview/surf_2200.vtu",
        ),
    ],
}

# Applied to BODY of specific slides only.
BODY_BY_SLIDE = {
    38: [
        ("the pass-2 optimised body", "the selected design"),
        ("the pass-2 body", "the selected design"),
        ("pass-2 surface", "selected-design surface"),
        (
            "validation_optimized_round2/paraview/surf_2200.vtu",
            "validation_optimized/paraview/surf_2200.vtu",
        ),
    ],
}


def main() -> int:
    before = Presentation(str(DECK))
    counts: dict[str, int] = {}

    shutil.copy2(DECK, BACKUP)
    prs = Presentation(str(DECK))
    for si, slide in enumerate(prs.slides, 1):
        if slide.element.get("show") == "0":
            continue

        for shape in slide.shapes:
            if not shape.has_text_frame:
                continue
            for para in shape.text_frame.paragraphs:
                for run in para.runs:
                    for old, new in BODY_BY_SLIDE.get(si, []):
                        if old in run.text:
                            run.text = run.text.replace(old, new)
                            counts[f"body s{si}: {old[:34]}"] = (
                                counts.get(f"body s{si}: {old[:34]}", 0) + 1
                            )

        if not slide.has_notes_slide:
            continue
        nt = slide.notes_slide.notes_text_frame
        for para in nt.paragraphs:
            for run in para.runs:
                for old, new in NOTES_ALL + NOTES_BY_SLIDE.get(si, []):
                    if old in run.text:
                        run.text = run.text.replace(old, new)
                        counts[f"notes s{si}: {old[:34]}"] = (
                            counts.get(f"notes s{si}: {old[:34]}", 0) + 1
                        )

    prs.save(str(DECK))

    print("EDITS:")
    for k in sorted(counts):
        print(f"  {counts[k]:>2}x  {k}")

    after = Presentation(str(DECK))
    print(f"\nslides: {len(before.slides)} -> {len(after.slides)}")
    print(
        "shapes with text: "
        f"{sum(1 for s in before.slides for sh in s.shapes if sh.has_text_frame)} -> "
        f"{sum(1 for s in after.slides for sh in s.shapes if sh.has_text_frame)}"
    )
    print(f"md5: {hashlib.md5(DECK.read_bytes()).hexdigest()}  {DECK.stat().st_size} B")
    print(f"backup: {BACKUP.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
