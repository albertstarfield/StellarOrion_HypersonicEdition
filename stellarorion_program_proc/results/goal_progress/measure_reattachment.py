#!/usr/bin/env python3
"""Measure the reattachment station from the axially resolved payload wall.

PURPOSE
    Provide the observed wake length for L507 by locating the downstream
    maximum of kinetic-energy flux on the 20 wall segments of the refined leg.

AXIOMS
    A1 Surface ids 78..97 are the payload wall segments (front cap 77,
       aft cap 98, axis 99) after refinement with 20 segments.
    A2 The reattachment station is the downstream local maximum of wall KE
       flux; the most upstream point is excluded as the leading-edge peak.

RETURNS
    0 on success, 2 on missing/malformed input.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from measure_surface import load_profile  # type: ignore


def main(argv: list[str]) -> int:
    """Write reattachment_observation.json for the refined leg.

    Parameters: argv[1] = refined leg directory.
    Returns: 0 on success, 2 on missing input.
    """
    if len(argv) < 2:
        print("usage: measure_reattachment.py LEG_DIR", file=sys.stderr)
        return 2
    leg = Path(argv[1])
    surf = leg / "HIAD_custom.surf"
    dumps = sorted(leg.glob("surf.*.out"),
                   key=lambda p: int(p.stem.split(".")[1]))
    if not surf.is_file() or not dumps:
        print(f"missing surf or dumps under {leg}", file=sys.stderr)
        return 2
    try:
        profile = load_profile(surf)
    except ValueError as exc:
        print(f"profile failed: {exc}", file=sys.stderr)
        return 2
    L = dumps[-1].read_text(errors="replace").splitlines()
    start = next((i + 1 for i, l in enumerate(L) if l.startswith("ITEM: SURFS")), None)
    if start is None:
        print(f"no SURFS section in {dumps[-1]}", file=sys.stderr)
        return 2
    wall = []
    for line in L[start:]:
        q = line.split()
        if len(q) < 4 or not q[0].isdigit():
            continue
        lid = int(q[0])
        if 78 <= lid <= 97 and lid in profile:
            wall.append({"line": lid, "x": profile[lid][0],
                         "ke_wcm2": float(q[3]) / 1e4})
    if len(wall) < 4:
        print(f"only {len(wall)} wall segments found", file=sys.stderr)
        return 2
    wall.sort(key=lambda r: r["x"])
    peak = max(wall[1:], key=lambda r: r["ke_wcm2"])
    out = {"source": str(dumps[-1]), "wall_segments": wall,
           "peak_line": peak["line"], "x_reattachment_obs_m": peak["x"],
           "peak_ke_wcm2": peak["ke_wcm2"],
           "note": "Downstream local maximum of wall KE flux, excluding the first segment."}
    (leg / "reattachment_observation.json").write_text(json.dumps(out, indent=2) + "\n")
    print(f"peak line {peak['line']} at x={peak['x']:.4f} m, "
          f"KE={peak['ke_wcm2']:.4f} W/cm^2 from {len(wall)} segments")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
