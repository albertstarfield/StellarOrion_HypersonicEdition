#!/usr/bin/env python3
"""Subdivide the spec payload wall into axially resolved SPARTA lines.

PURPOSE
    The coarse 1:1 patch has ONE wall line, so its surf dump cannot show where
    along the payload the wake reattaches. This rewrites a COPY of the completed
    spec Pass-2 surface with the wall split into N collinear segments, leaving
    the body profile and all four patch corners unchanged.

AXIOMS
    A1 The refined mesh is topologically identical except for the wall split.
    A2 Every new point lies on the original wall segment; no geometry invented.

RETURNS
    0 on success, 2 on malformed input.
"""
from __future__ import annotations

import sys
from pathlib import Path


def main(argv: list[str]) -> int:
    """Write a refined copy of an augmented spec .surf.

    Parameters: argv[1]=source surf, argv[2]=output surf, argv[3]=segments.
    Returns: 0 on success, 2 on malformed input.
    """
    if len(argv) < 4:
        print("usage: refine_payload_surf.py SRC DST N", file=sys.stderr)
        return 2
    src, dst = Path(argv[1]), Path(argv[2])
    try:
        n = int(argv[3])
    except ValueError:
        print(f"segments must be an integer, got {argv[3]!r}", file=sys.stderr)
        return 2
    if n < 2:
        print("segments must be >= 2", file=sys.stderr)
        return 2
    lines = src.read_text(errors="replace").splitlines()
    pi = next((i for i, l in enumerate(lines) if l.strip() == "Points"), None)
    li = next((i for i, l in enumerate(lines) if l.strip() == "Lines"), None)
    if pi is None or li is None:
        print(f"no Points/Lines section in {src}", file=sys.stderr)
        return 2
    pts: dict[int, tuple[float, float]] = {}
    for row in lines[pi + 1:li]:
        q = row.split()
        if len(q) >= 3 and q[0].isdigit():
            pts[int(q[0])] = (float(q[1]), float(q[2]))
    all_lines = [tuple(map(int, q[:3])) for q in
                 (l.split() for l in lines[li + 1:])
                 if len(q) >= 3 and all(v.isdigit() for v in q[:3])]
    body_lines = [t for t in all_lines if max(t[1], t[2]) <= 77]
    if len(body_lines) != 76 or not all(k in pts for k in (78, 79, 80, 81)):
        print(f"unexpected surf topology: {len(body_lines)} body lines", file=sys.stderr)
        return 2
    x0, r_pay = pts[79]
    x1, _ = pts[80]
    if not x1 > x0:
        print("payload wall endpoints are not ordered", file=sys.stderr)
        return 2

    # Keep point 79: it is the front end of the original wall and the
    # endpoint of the front cap (line 77).
    new_pts = {k: v for k, v in pts.items() if k <= 80}
    wall_ids: list[int] = [79]
    for k in range(1, n):
        x = x0 + (x1 - x0) * k / n
        pid = 1000 + k
        new_pts[pid] = (x, r_pay)
        wall_ids.append(pid)
    wall_ids.append(80)
    new_pts[81] = pts[81]
    new_lines = list(body_lines)
    new_lines.append((77, 78, 79))                 # front cap
    for i in range(len(wall_ids) - 1):             # resolved wall
        new_lines.append((200 + i, wall_ids[i], wall_ids[i + 1]))
    new_lines.append((79 + n, 80, 81))             # aft cap
    new_lines.append((80 + n, 81, 78))             # axis closing line

    # SPARTA's reader indexes points by position in the Points block, so the
    # ids must be contiguous 1..N. Renumber every point and rewrite endpoints.
    renumber = {old: idx for idx, old in enumerate(sorted(new_pts), start=1)}
    out = ["# Spec 1:1 payload, 10 m body, wall resolved into "
           f"{n} axial segments (copy of {src.name})",
           f" {len(new_pts)} points", f" {len(new_lines)} lines", "", "Points", ""]
    for old, idx in renumber.items():
        a, b = new_pts[old]
        out.append(f" {idx} {a:.12f} {b:.12f}")
    out += ["", "Lines", ""]
    # SPARTA likewise indexes surfaces by contiguous id 1..M.
    for sid, (_, i, j) in enumerate(new_lines, start=1):
        out.append(f" {sid} {renumber[i]} {renumber[j]}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text("\n".join(out) + "\n")
    print(f"wrote {dst}: {len(new_pts)} points, {len(new_lines)} lines, "
          f"wall x={x0:.6f}..{x1:.6f} m, r={r_pay:.6f} m")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
