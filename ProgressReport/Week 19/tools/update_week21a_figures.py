#!/usr/bin/env python3
"""Replace stale embedded figures in the Week 21 A deck with current thesis figures.

User @241@: "all the old figure must be updated from the thesis".

Only figures that are byte-identical to an OLDER same-named file in the
deck's figures folder are swapped. Deck-specific typeset plates (equation
pictures, composite charts, the progress plate) and byte-exact thesis copies
are left alone; user-inserted pictures match no thesis file at all.

Pictures are updated in place inside their existing picture box; where the
new image has a different aspect ratio, the picture is re-fit (contain) and
centred in that box rather than stretched. No text, notes or fonts change.

Usage:
    .../Week 19/.venv/bin/python3 Week19/tools/update_week21a_figures.py
"""

from __future__ import annotations

import hashlib
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.util import Emu

REPO = Path(
    "/Users/albertstarfield/Documents/NeoSchool14/for_someone"
    "/StellarOrion_HypersonicEdition"
)
WEEK = REPO / "ProgressReport" / "Week 21 A"
DECK = WEEK / "ProgressReport.pptx"
BACKUP = WEEK / "ProgressReport.pptx.pre_figure_update"
THESIS_FIG = REPO / "ProgressReport" / "CurrentThesisFinalReport" / "figures"

# (slide, shape name, expected old embedded md5, thesis filename, thesis md5)
STALE: list[tuple[int, str, str, str, str]] = [
    (15, "figure:recall-methodology-mesh_image",
     "e7214f6ee7", "grid_independence_qoi.png", "2c0ec6c18d"),
    (21, "figure:recall-methodology-conduction_image",
     "39e52e9060", "tps_ply_conduction.png", "e9ff0ad1f6"),
    (22, "figure:recall-methodology-radiation_image",
     "f4f8d8c420", "tps_ply_stack_temperature.png", "2925212e74"),
    (28, "figure:recall-methodology-pipeline-space_image",
     "f4892c765a", "hiad_design_sensitivity.png", "f223f774db"),
    (31, "figure:recall-methodology-pipeline-cost_image",
     "958179efa3", "ga_convergence.png", "0491069c3b"),
    (33, "figure:recall-methodology-pipeline-ga_image",
     "dcbc9653d9", "ga_design_trajectory.png", "cc5fee7ff3"),
]


def md5(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def latin_counts(prs: Presentation) -> dict[str, int]:
    ns = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    out: dict[str, int] = {}
    for slide in prs.slides:
        for elem in slide.element.iter():
            if elem.tag == ns + "latin":
                k = elem.get("typeface")
                out[k] = out.get(k, 0) + 1
    return out


def main() -> int:
    print("deck before md5:", md5(DECK.read_bytes()))
    before = Presentation(str(DECK))
    n_before = len(before.slides)
    shapes_before = sum(1 for s in before.slides for _ in s.shapes)
    fonts_before = latin_counts(before)

    # Resolve and validate every source before touching the deck.
    jobs = []
    for sn, shape_name, old_prefix, filename, new_prefix in STALE:
        src = THESIS_FIG / filename
        if not src.is_file():
            raise SystemExit(f"missing thesis figure: {src}")
        data = src.read_bytes()
        if not md5(data).startswith(new_prefix):
            raise SystemExit(
                f"thesis figure md5 mismatch for {filename}: "
                f"{md5(data)} != {new_prefix}"
            )
        with Image.open(src) as im:
            iw, ih = im.size
        jobs.append((sn, shape_name, old_prefix, data, filename, iw, ih))

    if not BACKUP.exists():
        import shutil
        shutil.copy2(DECK, BACKUP)
        print("backup:", BACKUP.name)

    prs = Presentation(str(DECK))
    for sn, shape_name, old_prefix, data, filename, iw, ih in jobs:
        slide = prs.slides[sn - 1]
        shapes = [sh for sh in slide.shapes if sh.name == shape_name]
        if len(shapes) != 1:
            raise SystemExit(f"slide {sn}: expected one {shape_name}, got {len(shapes)}")
        pic = shapes[0]
        old_bytes = pic.image.blob
        if not md5(old_bytes).startswith(old_prefix):
            raise SystemExit(
                f"slide {sn} {shape_name}: embedded md5 {md5(old_bytes)} "
                f"does not match expected {old_prefix}"
            )

        # Original picture box, kept as the containment area.
        x, y, w, h = pic.left, pic.top, pic.width, pic.height
        img_aspect = iw / ih
        box_aspect = w / h
        if img_aspect >= box_aspect:
            new_w, new_h = w, int(round(w / img_aspect))
        else:
            new_h, new_w = h, int(round(h * img_aspect))
        new_x = x + int(round((w - new_w) / 2))
        new_y = y + int(round((h - new_h) / 2))

        # Swap the image part's bytes, then re-fit the shape to the new image
        # so long/new aspect ratios are not stretched.
        pic.part.related_part(pic._element.blip_rId)._blob = data
        pic.left, pic.top = Emu(new_x), Emu(new_y)
        pic.width, pic.height = Emu(new_w), Emu(new_h)
        print(
            f"S{sn:02d} {shape_name}: {filename} "
            f"{iw}x{ih}, {len(data)} B, "
            f"box {w/914400:.2f}x{h/914400:.2f} -> {new_w/914400:.2f}x{new_h/914400:.2f} in"
        )

    prs.save(str(DECK))
    print("saved:", DECK.name)

    after = Presentation(str(DECK))
    print("slides:", n_before, "->", len(after.slides))
    print("shapes:", shapes_before,
          "->", sum(1 for s in after.slides for _ in s.shapes))
    fonts_after = latin_counts(after)
    print("a:latin before:", fonts_before)
    print("a:latin after :", fonts_after)
    if fonts_before != fonts_after:
        print("WARNING: font counts changed")
    for sn, shape_name, _, filename, new_prefix in STALE:
        slide = after.slides[sn - 1]
        pic = next(sh for sh in slide.shapes if sh.name == shape_name)
        got = md5(pic.image.blob)
        print(f"S{sn:02d} verify {filename}: {got[:10]} "
              f"{'OK' if got.startswith(new_prefix) else 'MISMATCH'}")
    print("deck after md5:", md5(DECK.read_bytes()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
