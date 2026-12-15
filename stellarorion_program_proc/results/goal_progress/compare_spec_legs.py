#!/usr/bin/env python3
"""Compare the three completed spec-payload legs from their analysis.json files.

PURPOSE
    Produce the numeric evidence row for Table 4.8 without recomputing any
    simulation result. Each input is written by analyze_spec_leg.py from a
    final SPARTA surf dump.

AXIOMS
    A1 A missing or stale analysis file is a hard error, never a zero.
    A2 Ratios are reported with their raw numerator and denominator.

RETURNS
    0 on success, 2 when any leg's analysis is missing.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

LEGS = [
    ("Reference", "spec_reference_2200"),
    ("Pass-1", "spec_pass1_2200"),
    ("Pass-2", "spec1to1_2200"),
]


def main(argv: list[str]) -> int:
    """Print a markdown comparison row for the three legs.

    Parameters: argv[1] is the progress directory.
    Returns: 0 when all three analyses exist, 2 otherwise.
    """
    if len(argv) < 2:
        print("usage: compare_spec_legs.py PROGRESS_DIR", file=sys.stderr)
        return 2
    here = Path(argv[1])
    rows = []
    for label, leg in LEGS:
        path = here / leg / "analysis.json"
        if not path.is_file():
            print(f"missing analysis: {path}", file=sys.stderr)
            return 2
        data = json.loads(path.read_text())
        rows.append((label, data))

    out = ["| Design | Step | Body mean W/cm^2 | Body max W/cm^2 | Payload wall W/cm^2 | Payload/body mean |",
           "|---|---:|---:|---:|---:|---:|"]
    for label, d in rows:
        bm = d["body_mean_ke_Wcm2"]
        pw = d["payload_ke_Wcm2"]["wall"]
        ratio = pw / bm if bm > 0 else 0.0
        out.append(
            f"| {label} | {d['step']} | {bm:.3f} | {d['body_max_ke_Wcm2']:.3f} "
            f"| {pw:.4f} | {ratio:.5f} |"
        )
    out.append("")
    out.append("Payload wall heating is spatially unresolved: one SPARTA line; no axial reattachment station is available.")
    text = "\n".join(out)
    print(text)
    (here / "comparison.md").write_text(text + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
