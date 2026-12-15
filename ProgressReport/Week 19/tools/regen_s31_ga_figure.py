#!/usr/bin/env python3
"""Regenerate the S31 GA figure from the REAL ten-seed campaign data.

User @272@: replace ONLY the Week 21 A deck's S31 picture with an honest
ten-seed figure; leave the thesis figures and main.pdf untouched.

The old figure was a convergence curve from the OLD single-run campaign
("38 generations, 1900 evaluations", J ~= 4.21). campaign.json has NO
per-generation trace -- only final per-seed summaries -- so a convergence
curve cannot be reconstructed truthfully. This script instead plots the
recorded evaluations and generations for all ten seeds (42-51), all of
which converge to the same J = 4.9614, with the elite seed 42 highlighted.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(
    "/Users/albertstarfield/Documents/NeoSchool14/for_someone"
    "/StellarOrion_HypersonicEdition"
)
CAMPAIGN = (
    REPO / "stellarorion_program_proc" / "results" / "seeded_ga_campaign" / "campaign.json"
)
WEEK = REPO / "ProgressReport" / "Week 21 A"
DECK = WEEK / "ProgressReport.pptx"
BACKUP = WEEK / "ProgressReport.pptx.pre_ga_figure"
NEW_IMG = WEEK / "figures" / "thesis_ga_ten_seed.png"
PLOT_PY = (
    REPO / "ProgressReport" / "CurrentThesisFinalReport" / ".venv-pdf" / "bin" / "python"
)
OLD_MD5 = "446fcdc28f23"

SHAPE = "figure:recall-methodology-pipeline-cost_image"
SLIDE = 31


def md5(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def load_seeds():
    data = json.loads(CAMPAIGN.read_text())
    rows = []
    for run in data["ga_runs"]:
        rows.append(
            {
                "seed": int(run["seed"]),
                "J": float(run["analytic_cost_J"]),
                "Q": float(run["analytic_Q_Jcm2"]),
                "Cd": float(run["Cd"]),
                "evals": int(run["n_evals"]),
                "gens": int(run["n_generations"]),
                "converged": bool(run["converged"]),
            }
        )
    rows.sort(key=lambda r: r["seed"])
    return rows


def render(rows) -> None:
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    plt.rcParams["font.family"] = "DejaVu Sans"
    fig, ax = plt.subplots(figsize=(8.26, 6.025), dpi=200)
    ax.set_xlim(48, 4320)
    ax.set_ylim(-0.6, 9.6)

    seeds = [r["seed"] for r in rows]
    evals = [r["evals"] for r in rows]
    gens = [r["gens"] for r in rows]
    J = rows[0]["J"]
    y_eval = [i + 0.55 for i in range(len(rows))]
    y_gen = [i - 0.05 for i in range(len(rows))]

    # Elite seed 42 highlighted.
    colors = ["#B8860B" if r["seed"] == 42 else "#0E6B6E" for r in rows]
    ax.barh(y_eval, evals, height=0.48, color=colors,
            edgecolor="#062A31", linewidth=0.6, label="evaluations")
    ax.barh(y_gen, [g * (4320 / 60) for g in gens], height=0.48,
            color="#D8E7F2", edgecolor="#264653", linewidth=0.6,
            label="generations (right scale: 0-60)")

    for i, r in enumerate(rows):
        ax.text(r["evals"] + 40, y_eval[i], f"{r['evals']}", va="center",
                fontsize=7.0, color="#062A31")
        ax.text(gens[i] * (4320 / 60) + 40, y_gen[i], f"{r['gens']}",
                va="center", fontsize=7.0, color="#264653")
    ax.set_yticks([i + 0.25 for i in range(len(rows))])
    ax.set_yticklabels([f"seed {s}" for s in seeds], fontsize=8.5)
    ax.invert_yaxis()
    ax.set_xlabel("evaluations (left axis); generations rescaled x72 (right axis)",
                  fontsize=9)
    ax.set_title(
        f"Ten-seed analytic GA - seeds {min(seeds)}-{max(seeds)}\n"
        f"all converge to J = {J:.4f}; 1550-2600 evaluations, 30-51 generations",
        fontsize=11.5, fontweight="bold", color="#062A31", pad=10,
    )
    ax.text(0.99, -0.09, "Elite seed 42 (gold) selected for the single DSMC verification.",
            transform=ax.transAxes, ha="right", fontsize=8, color="#B8860B")
    ax.grid(axis="x", alpha=0.3, linestyle="--")
    ax.legend(loc="upper left", fontsize=8, framealpha=0.9)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    fig.tight_layout()
    fig.savefig(NEW_IMG, dpi=200, facecolor="white")
    plt.close(fig)
    print(f"new image: {NEW_IMG.name} {NEW_IMG.stat().st_size} B md5 {md5(NEW_IMG.read_bytes())[:12]}")


def main() -> int:
    rows = load_seeds()
    assert len(rows) == 10, f"expected 10 seeds, got {len(rows)}"

    # The plotting interpreter has matplotlib; the pptx interpreter does not.
    if "--render" in sys.argv:
        render(rows)
        return 0
    completed = subprocess.run(
        [str(PLOT_PY), str(Path(__file__)), "--render"],
        capture_output=True,
        text=True,
        check=False,
    )
    if completed.returncode != 0:
        raise SystemExit(f"render failed: {completed.stderr.strip()[-2000:]}")
    print(completed.stdout.strip())
    if not NEW_IMG.is_file():
        raise SystemExit(f"render did not produce {NEW_IMG}")

    from pptx import Presentation
    from pptx.util import Emu

    print("before md5:", md5(DECK.read_bytes()))
    before = Presentation(str(DECK))
    slide = before.slides[SLIDE - 1]
    shapes = [s for s in slide.shapes if s.name == SHAPE]
    assert len(shapes) == 1, f"expected one {SHAPE}, got {len(shapes)}"
    pic = shapes[0]
    old_data = pic.image.blob
    assert md5(old_data).startswith(OLD_MD5), (
        f"unexpected old image md5 {md5(old_data)[:12]}"
    )

    if not BACKUP.exists():
        shutil.copy2(DECK, BACKUP)
        print("backup:", BACKUP.name)

    new_data = NEW_IMG.read_bytes()
    part = pic.part.related_part(pic._element.blip_rId)
    part._blob = new_data

    # Fit inside the original picture box without stretching.
    from PIL import Image
    import io

    with Image.open(io.BytesIO(new_data)) as im:
        nw, nh = im.size
    box_w, box_h = pic.width, pic.height
    scale = min(box_w / nw, box_h / nh)
    w = int(nw * scale)
    h = int(nh * scale)
    cx = pic.left + box_w // 2
    cy = pic.top + box_h // 2
    pic.left = Emu(cx - w // 2)
    pic.top = Emu(cy - h // 2)
    pic.width = Emu(w)
    pic.height = Emu(h)

    before.save(str(DECK))
    print("after md5:", md5(DECK.read_bytes()))

    after = Presentation(str(DECK))
    pic2 = [s for s in after.slides[SLIDE - 1].shapes if s.name == SHAPE][0]
    print("verify new md5:", md5(pic2.image.blob)[:12])
    print("slides:", len(before.slides), "->", len(after.slides))
    print("shapes:", sum(1 for s in before.slides for sh in s.shapes),
          "->", sum(1 for s in after.slides for sh in s.shapes))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
