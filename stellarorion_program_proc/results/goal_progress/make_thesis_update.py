#!/usr/bin/env python3
"""Turn the completed comparison into a LaTeX table-row snippet.

PURPOSE
    Produce a reviewable snippet for Table 4.8 from the three final legs'
    analysis.json files. It never edits the thesis itself.

AXIOMS
    A1 All three legs must be complete (DONE rc=0 and step 2200).
    A2 Missing or partial inputs are hard errors; no number is inferred.

RETURNS
    0 on success, 2 on incomplete input.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

LEGS = [("Reference", "spec_reference_2200"),
        ("Pass-1", "spec_pass1_2200"),
        ("Pass-2", "spec1to1_2200")]


def main(argv: list[str]) -> int:
    """Write a LaTeX snippet file from completed leg analyses.

    Parameters: argv[1] is the progress directory.
    Returns: 0 on success, 2 on incomplete input.
    """
    if len(argv) < 2:
        print("usage: make_thesis_update.py PROGRESS_DIR", file=sys.stderr)
        return 2
    here = Path(argv[1])
    rows = []
    for label, leg in LEGS:
        done = here / leg / "DONE"
        if not done.is_file():
            print(f"missing DONE: {done}", file=sys.stderr)
            return 2
        status = json.loads(done.read_text())
        if status.get("rc") != 0 or status.get("last_restart") != "2200":
            print(f"leg not complete: {leg} {status}", file=sys.stderr)
            return 2
        path = here / leg / "analysis.json"
        if not path.is_file():
            print(f"missing analysis: {path}", file=sys.stderr)
            return 2
        d = json.loads(path.read_text())
        if d.get("step") != 2200:
            print(f"analysis is not final: {leg} step {d.get('step')}", file=sys.stderr)
            return 2
        rows.append((label, d))

    out = ["% Auto-generated from the three completed spec-payload legs; review before inserting.",
           "\\begin{tabularx}{\\textwidth}{lXXX}", "\\toprule",
           "Quantity & Reference & Pass-1 & Pass-2 \\\\", "\\midrule"]
    out.append("Payload wall KE flux (DSMC, spec mesh) [W/cm$^2$] & " +
               " & ".join(f"{d['payload_ke_Wcm2']['wall']:.4f}" for _, d in rows) + " \\\\")
    out.append("Body mean KE flux [W/cm$^2$] & " +
               " & ".join(f"{d['body_mean_ke_Wcm2']:.3f}" for _, d in rows) + " \\\\")
    out.append("Body max KE flux [W/cm$^2$] & " +
               " & ".join(f"{d['body_max_ke_Wcm2']:.3f}" for _, d in rows) + " \\\\")
    out.extend(["\\bottomrule", "\\end{tabularx}", "",
                "% Caveat: the 1:1 payload is one SPARTA line, so no axial reattachment station",
                "% is resolved; L_w/h additionally needs the unavailable F_{r,N} correlation."])
    text = "\n".join(out)
    (here / "table_snippet.tex").write_text(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
