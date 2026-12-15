#!/usr/bin/env python3
"""Summarise the grid / particle / timestep convergence variants.

PURPOSE
    Compare each completed variant's final surface dump with the nominal
    Pass-2 spec leg and report the change in body and payload kinetic flux.

AXIOMS
    A1 A variant without a successful DONE marker is incomplete, not converged.
    A2 A missing final dump is a hard error; no value is inferred.

RETURNS
    0 on success, 2 when any required input is missing.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

VARIANTS = [("grid 140x140", "spec_grid200"),
            ("fnum half", "spec_fnum_half"),
            ("timestep half", "spec_dt_half")]
NOMINAL = "spec1to1_2200"


def metrics(path: Path) -> dict:
    """Return body mean/max and payload-wall KE flux from a surf dump.

    Parameters: path to a `surf.<step>.out` file.
    Returns: dict of float metrics.
    Raises: ValueError if the dump has no SURFS section.
    """
    lines = path.read_text(errors="replace").splitlines()
    start = next((i + 1 for i, l in enumerate(lines)
                  if l.startswith("ITEM: SURFS")), None)
    if start is None:
        raise ValueError(f"no SURFS section in {path}")
    body, payload = [], 0.0
    for line in lines[start:]:
        q = line.split()
        if len(q) < 4 or not q[0].isdigit():
            continue
        lid, ke = int(q[0]), float(q[3])
        if lid <= 76 and ke > 0:
            body.append(ke)
        if lid == 78:
            payload = ke / 1e4
    return {"body_mean": sum(body) / len(body) / 1e4 if body else 0.0,
            "body_max": max(body) / 1e4 if body else 0.0,
            "payload_wall": payload}


def main(argv: list[str]) -> int:
    """Write convergence_summary.json in the progress directory.

    Parameters: argv[1] is the progress directory.
    Returns: 0 on success, 2 on incomplete input.
    """
    if len(argv) < 2:
        print("usage: analyze_convergence.py PROGRESS_DIR", file=sys.stderr)
        return 2
    here = Path(argv[1])
    base = here / NOMINAL / "surf.2200.out"
    if not base.is_file():
        print(f"missing nominal dump: {base}", file=sys.stderr)
        return 2
    try:
        nominal = metrics(base)
    except (OSError, ValueError) as exc:
        print(f"failed to read nominal: {exc}", file=sys.stderr)
        return 2
    rows = []
    for label, leg in VARIANTS:
        done = here / leg / "DONE"
        if not done.is_file():
            print(f"missing DONE: {done}", file=sys.stderr)
            return 2
        st = json.loads(done.read_text())
        if st.get("rc") != 0 or st.get("last_restart") != "2200":
            print(f"incomplete variant {leg}: {st}", file=sys.stderr)
            return 2
        path = here / leg / "surf.2200.out"
        if not path.is_file():
            print(f"missing final dump: {path}", file=sys.stderr)
            return 2
        try:
            m = metrics(path)
        except (OSError, ValueError) as exc:
            print(f"failed to read {path}: {exc}", file=sys.stderr)
            return 2
        rows.append({"variant": label, "leg": leg, "metrics": m,
                     "body_mean_change_pct":
                         100.0 * (m["body_mean"] - nominal["body_mean"]) / nominal["body_mean"],
                     "payload_change_pct":
                         100.0 * (m["payload_wall"] - nominal["payload_wall"]) / nominal["payload_wall"]
                         if nominal["payload_wall"] else 0.0})
    out = {"nominal": nominal, "variants": rows,
           "note": "Changes are variant-vs-nominal at step 2200; no grid-independent limit is implied."}
    (here / "convergence_summary.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
