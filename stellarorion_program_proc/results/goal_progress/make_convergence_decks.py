#!/usr/bin/env python3
"""Create grid / particle / timestep convergence decks for the spec leg.

PURPOSE
    Three additional 2200-step SPARTA input decks from the nominal spec leg:
    finer grid, halved particle weight (twice as many simulated particles),
    and halved timestep.  Previous convergence verdicts do not carry over.

AXIOMS
    A1 Only the documented convergence knob changes in each deck.
    A2 Every output path is redirected to its own directory so nominal results
       cannot be overwritten.

RETURNS
    0 on success, 2 when the nominal deck or a required token is missing.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path


def main(argv: list[str]) -> int:
    """Write three convergence decks under goal_progress.

    Parameters: argv[1] is the progress directory.
    Returns: 0 on success, 2 on missing input or token.
    """
    if len(argv) < 2:
        print("usage: make_convergence_decks.py PROGRESS_DIR", file=sys.stderr)
        return 2
    here = Path(argv[1])
    nominal = here / "spec1to1_2200" / "in.hiad"
    if not nominal.is_file():
        print(f"missing nominal deck: {nominal}", file=sys.stderr)
        return 2
    src = nominal.read_text(errors="replace")

    variants = {
        "spec_grid200": [("create_grid     99 99 1", "create_grid     140 140 1")],
        "spec_fnum_half": [
            ("fnum 3.50000E+19", "fnum 1.75000E+19"),
        ],
        "spec_dt_half": [("timestep        1.00000E-06", "timestep        5.00000E-07")],
    }
    for name, changes in variants.items():
        out_dir = here / name
        out_dir.mkdir(parents=True, exist_ok=True)
        pre = f"stellarorion_program_proc/results/goal_progress/{name}/"
        t = src.replace("stellarorion_program_proc/results/goal_progress/spec1to1_2200/", pre)
        for old, new in changes:
            if old not in t:
                # fnum appears twice (global + mixture); replace all occurrences once
                if old in t:
                    t = t.replace(old, new)
                    continue
                print(f"token missing in {nominal}: {old!r}", file=sys.stderr)
                return 2
            t = t.replace(old, new, 1)
        (out_dir / "in.hiad").write_text(t)
        (out_dir / "HIAD_custom.surf").write_bytes(
            (here / "spec1to1_2200" / "HIAD_custom.surf").read_bytes())
        for helper in ("air.species", "air.vss", "air.react"):
            (out_dir / helper).write_bytes(
                (here / "spec1to1_2200" / helper).read_bytes())
        print(f"wrote {out_dir/'in.hiad'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
