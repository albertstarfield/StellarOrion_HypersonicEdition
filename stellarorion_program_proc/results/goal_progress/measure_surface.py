#!/usr/bin/env python3
"""Measure per-station pressure and shear from a SPARTA surf dump.

PURPOSE
    Supply p_DSL, p_Base and tau_DSL for the control-volume force balance from
    sampled DSMC surface data, so the recirculation model needs no guessed
    free-interaction pressure correlation.

AXIOMS
    A1 f_surfavg[4] is pressure [Pa] and f_surfavg[1:3] are force [N] on one
       axisymmetric surface element.
    A2 A line element represents a ring of area len * 2*pi*r_mid [m^2], so
       tangent force / area is wall shear [Pa].
    A3 The DSL plateau and base stations are selected by axial position from
       the body profile and reported with their line ids.

RETURNS
    0 on success, 2 on missing/malformed input.
"""
from __future__ import annotations

import csv
import math
import sys
from pathlib import Path

BODY_LAST = 76


def load_profile(surf: Path) -> dict[int, tuple[float, float]]:
    """Return line-id -> (x_mid, r_mid) from a .surf file.

    Parameters: surf path to a SPARTA surface file.
    Returns: mapping of contiguous surface id to midpoint coordinates.
    Raises: ValueError when the Points/Lines sections are absent.
    """
    L = surf.read_text(errors="replace").splitlines()
    pi = next((i for i, l in enumerate(L) if l.strip() == "Points"), None)
    li = next((i for i, l in enumerate(L) if l.strip() == "Lines"), None)
    if pi is None or li is None:
        raise ValueError(f"no Points/Lines in {surf}")
    pts: dict[int, tuple[float, float]] = {}
    for row in L[pi + 1:li]:
        q = row.split()
        if len(q) >= 3 and q[0].isdigit():
            pts[int(q[0])] = (float(q[1]), float(q[2]))
    out: dict[int, tuple[float, float]] = {}
    for row in L[li + 1:]:
        q = row.split()
        if len(q) >= 3 and all(v.isdigit() for v in q[:3]):
            a, b = pts[int(q[1])], pts[int(q[2])]
            out[int(q[0])] = ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
    return out


def measure(dump: Path, profile: dict[int, tuple[float, float]]) -> list[dict]:
    """Return per-line x, r, p, tau and kinetic-energy flux.

    Parameters: dump surf.<step>.out, profile from load_profile.
    Returns: list of dicts for body lines only.
    Raises: ValueError when the SURFS section is absent.
    """
    L = dump.read_text(errors="replace").splitlines()
    start = next((i + 1 for i, l in enumerate(L) if l.startswith("ITEM: SURFS")), None)
    if start is None:
        raise ValueError(f"no ITEM: SURFS in {dump}")
    rows = []
    for line in L[start:]:
        q = line.split()
        if len(q) < 8 or not q[0].isdigit():
            continue
        lid = int(q[0])
        if lid > BODY_LAST or lid not in profile:
            continue
        fx, fy, press = float(q[4]), float(q[5]), float(q[7])
        x, r = profile[lid]
        a, b = profile[lid][0], profile[lid][1]
        # Tangent from neighbouring profile points is approximated by the
        # finite difference of the body meridian at this station.
        neighbours = sorted(k for k in profile if k <= BODY_LAST)
        k = neighbours.index(lid)
        lo = profile[neighbours[max(0, k - 1)]]
        hi = profile[neighbours[min(len(neighbours) - 1, k + 1)]]
        dx, dr = hi[0] - lo[0], hi[1] - lo[1]
        length = math.hypot(dx, dr)
        if length <= 0 or r <= 0:
            continue
        tx, tr = dx / length, dr / length
        area = length * 2.0 * math.pi * r
        rows.append({"line": lid, "x": x, "r": r, "p_pa": press,
                     "tau_pa": (fx * tx + fy * tr) / area,
                     "ke_wcm2": float(q[3]) / 1e4})
    rows.sort(key=lambda r: r["line"])
    return rows


def main(argv: list[str]) -> int:
    """Write measured per-station table as CSV.

    Parameters: argv[1]=leg directory.
    Returns: 0 on success, 2 on missing input.
    """
    if len(argv) < 2:
        print("usage: measure_surface.py LEG_DIR", file=sys.stderr)
        return 2
    leg = Path(argv[1])
    surf, dumps = leg / "HIAD_custom.surf", sorted(leg.glob("surf.*.out"),
                                  key=lambda p: int(p.stem.split(".")[1]))
    if not surf.is_file() or not dumps:
        print(f"missing surf or dumps under {leg}", file=sys.stderr)
        return 2
    try:
        rows = measure(dumps[-1], load_profile(surf))
    except (OSError, ValueError) as exc:
        print(f"measurement failed for {dumps[-1]}: {exc}", file=sys.stderr)
        return 2
    out = leg / "surface_state.csv"
    with out.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["line", "x", "r", "p_pa", "tau_pa", "ke_wcm2"])
        w.writeheader()
        for row in rows:
            w.writerow({k: (f"{v:.6f}" if isinstance(v, float) else v)
                        for k, v in row.items()})
    print(f"wrote {out}: {len(rows)} body stations from {dumps[-1].name}")
    for row in rows[::10]:
        print(f"  line {row['line']:3d} x={row['x']:.4f} r={row['r']:.4f} "
              f"p={row['p_pa']:.1f} Pa tau={row['tau_pa']:.2f} Pa")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
