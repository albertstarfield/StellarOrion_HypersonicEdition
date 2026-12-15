#!/usr/bin/env python3
"""Extract payload and body heating from a spec-payload SPARTA leg.

PURPOSE
    Read the final surf dump of a completed leg and report the kinetic-energy
    flux on the payload patch versus the body, with no re-simulation.

AXIOMS
    A1  SPARTA dumps line ids, not geometry; the augment function appends the
        four payload lines after the 76 body lines of the 10 m shield.
    A2  `f_1[3]` is the kinetic-energy flux in W/m^2 (compute surf ... ke);
        W/cm^2 is that value divided by 1e4.
    A3  A zero-valued row means the surface received no sampled particles and
        is excluded from means rather than treated as a cold measurement.

RETURNS
    0 on success, 2 when the dump is missing or malformed. Every failure is
    reported to stderr with the full path; no silent sentinel is returned.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

BODY_LAST = 76
PAYLOAD_LINES = {77: "front_cap", 78: "wall", 79: "aft_cap", 80: "axis"}


def read_dump(path: Path) -> tuple[int, dict[int, list[float]]]:
    """Return (step, {line_id: numeric columns}) from a SPARTA surf dump.

    Parameters: path to a `surf.<step>.out` file.
    Returns: step and a mapping of line id to its numeric row.
    Raises: ValueError when the expected ITEM: SURFS section is absent.
    """
    lines = path.read_text(errors="replace").splitlines()
    step = int(lines[1].strip())
    start = next(
        (i + 1 for i, l in enumerate(lines) if l.startswith("ITEM: SURFS")), None
    )
    if start is None:
        raise ValueError(f"no ITEM: SURFS section in {path}")
    rows: dict[int, list[float]] = {}
    for line in lines[start:]:
        parts = line.split()
        if len(parts) < 4 or not parts[0].isdigit():
            continue
        try:
            rows[int(parts[0])] = [float(v) for v in parts[1:]]
        except ValueError:
            continue
    return step, rows


def main(argv: list[str]) -> int:
    """Analyse one leg directory and print its JSON summary.

    Parameters: argv[1] is the leg directory.
    Returns: 0 on success, 2 on missing/malformed input.
    """
    if len(argv) < 2:
        print("usage: analyze_spec_leg.py LEG_DIR", file=sys.stderr)
        return 2
    leg = Path(argv[1])
    wanted = int(argv[2]) if len(argv) > 2 else None
    dumps = sorted(leg.glob("surf.*.out"),
                   key=lambda p: int(p.stem.split(".")[1]))
    if wanted is not None:
        chosen = [p for p in dumps if int(p.stem.split(".")[1]) == wanted]
        if not chosen:
            print(f"no dump at step {wanted} under {leg}", file=sys.stderr)
            return 2
        dumps = chosen
    if not dumps:
        print(f"no surf dumps under {leg}", file=sys.stderr)
        return 2
    try:
        step, rows = read_dump(dumps[-1])
    except (OSError, ValueError, IndexError) as exc:
        print(f"failed to read {dumps[-1]}: {exc}", file=sys.stderr)
        return 2

    body = [r[2] for lid, r in rows.items() if lid <= BODY_LAST and r[2] > 0]
    payload = {
        name: rows[lid][2] / 1e4 if lid in rows and len(rows[lid]) > 2 else 0.0
        for lid, name in PAYLOAD_LINES.items()
    }
    summary = {
        "leg": str(leg),
        "dump": str(dumps[-1]),
        "step": step,
        "body_cells_positive": len(body),
        "body_mean_ke_Wcm2": sum(body) / len(body) / 1e4 if body else 0.0,
        "body_max_ke_Wcm2": max(body) / 1e4 if body else 0.0,
        "payload_ke_Wcm2": payload,
        "note": ("Payload wall heating is spatially unresolved: the 1:1 patch "
                 "is one SPARTA line, so no axial reattachment station can be "
                 "read from this dump; L_w/h additionally needs F_r,N, which "
                 "is not available in the repository."),
    }
    print(json.dumps(summary, indent=2))
    (leg / "analysis.json").write_text(json.dumps(summary, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
