#!/usr/bin/env python3
"""Compute L_w/h and an analytical C_PM from measured DSMC surface state.

PURPOSE
    Replace the unavailable F_r,N correlation with pressures and shear measured
    from the completed SPARTA surface dump, then compute the recirculation
    length, its axial reattachment station and the resulting payload penalty.

AXIOMS
    A1 p_DSL is the maximum positive pressure on the near-shoulder plateau
       (r >= 0.97 r_max, x <= x at r_max); p_Base is the minimum positive
       pressure on the aft body (x >= x at r_max). Stations are reported.
    A2 h is the payload radius R_PAY = 0.275 m, the physical scale of the
       obstacle; L_w/h = (p_DSL - p_Base)/tau_DSL from the control-volume
       force balance (thesis eq. 5.1).
    A3 The reattachment station is x_DSL + L_w; the payload is wetted from its
       front face to that station, so touch = clamp((x_re-x0)/(x1-x0),0,1)
       and C_PM = touch^2, matching the screening definition.

RETURNS
    0 on success, 2 on missing/malformed input.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src" / "python"))
from low_fidelity_recirculation import R_PAY, force_balance_length  # noqa: E402

PAYLOAD_X0, PAYLOAD_X1 = 1.082383298874, 2.782383298874


def main(argv: list[str]) -> int:
    """Write recirculation_model.json for the nominal spec leg.

    Parameters: argv[1] = leg directory.
    Returns: 0 on success, 2 on missing input.
    """
    if len(argv) < 2:
        print("usage: compute_recirculation.py LEG_DIR", file=sys.stderr)
        return 2
    leg = Path(argv[1])
    path = leg / "surface_state.csv"
    if not path.is_file():
        print(f"missing surface state: {path}", file=sys.stderr)
        return 2
    rows = [{k: (float(v) if k != "line" else int(v)) for k, v in r.items()}
            for r in csv.DictReader(path.open())]
    if not rows:
        print(f"empty surface state: {path}", file=sys.stderr)
        return 2
    rmax = max(r["r"] for r in rows)
    x_shoulder = min(r["x"] for r in rows if r["r"] == rmax)
    dsl = [r for r in rows if r["r"] >= 0.97 * rmax and r["x"] <= x_shoulder
           and r["p_pa"] > 0 and r["tau_pa"] > 0]
    base = [r for r in rows if r["x"] >= x_shoulder and r["p_pa"] > 0]
    if not dsl or not base:
        print("no positive-pressure DSL/base stations found", file=sys.stderr)
        return 2
    hi = max(dsl, key=lambda r: r["p_pa"])
    lo = min(base, key=lambda r: r["p_pa"])
    lw = force_balance_length(hi["p_pa"], lo["p_pa"], hi["tau_pa"], R_PAY)
    x_re = hi["x"] + lw
    touch = max(0.0, min(1.0, (x_re - PAYLOAD_X0) / (PAYLOAD_X1 - PAYLOAD_X0)))
    out = {
        "source": str(path), "r_max_m": rmax, "x_shoulder_m": x_shoulder,
        "p_dsl_pa": hi["p_pa"], "p_dsl_line": hi["line"], "p_dsl_x_m": hi["x"],
        "tau_dsl_pa": hi["tau_pa"],
        "p_base_pa": lo["p_pa"], "p_base_line": lo["line"], "p_base_x_m": lo["x"],
        "h_m": R_PAY, "Lw_m": lw, "Lw_over_h": lw / R_PAY,
        "x_reattachment_model_m": x_re,
        "payload_touch_fraction_model": touch, "C_PM_model": touch * touch,
        "note": "F_r,N not used: p_DSL and tau_DSL measured from SPARTA surf dump.",
    }
    (leg / "recirculation_model.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
