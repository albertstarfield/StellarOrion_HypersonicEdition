#!/usr/bin/env python3
"""Compare the force-balance recirculation model with the observed reattachment.

PURPOSE
    Provide the L507 validation evidence by comparing the model reattachment
    station (from pressures/shear measured in the coarse leg) with the station
    observed on the axially resolved refined payload wall, and declare the
    claim scope from a rule fixed before the final dump was read.

AXIOMS
    A1 Both x_re_model and x_re_obs are absolute axial stations in the same
       body frame, so their difference is a like-for-like comparison with no
       free separation reference.
    A2 L_w is the characteristic wake length, so |dx|/L_w is the dimensionless
       discrepancy; a small value means the analytic length predicts where the
       DSMC wall actually reattaches.
    A3 The three spec-payload convergence variants did NOT reach a converged
       limit, so even a close match is mesh-level agreement, not a converged
       validation; the claim scope is bounded accordingly.

THEORY
    x_re_model = x_DSL + L_w with L_w/h = (p_DSL - p_Base)/tau_DSL. The refined
    leg resolves the payload wall into 20 segments; the downstream local max
    of wall kinetic-energy flux is the observed reattachment station.

APPLICATIONS
    L507 (validation scope) and L534 (C_PM/J2 from the analytical model).

RETURNS
    0 on success, 2 on missing/malformed input.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src" / "python"))
from low_fidelity_recirculation import augmented_cost_j2  # noqa: E402


def claim_scope(rel: float) -> tuple[str, str]:
    """Map a dimensionless discrepancy to a declared claim scope.

    Parameters: rel float = abs(dx)/L_w, dimensionless.
    Returns: (label, sentence) describing how strong a claim is supported.
    Raises: ValueError when rel is negative.
    """
    if rel < 0.0:
        raise ValueError("rel must be non-negative")
    if rel <= 0.10:
        return "numerical-agreement", (
            "The analytic reattachment station agrees with the DSMC-observed "
            "station to within 10% of the wake length at this resolution. This "
            "supports the force-balance length as a predictor of reattachment "
            "location, but is mesh-level agreement only: the three convergence "
            "variants did not reach a converged limit, so a converged validation "
            "is not claimed.")
    if rel <= 0.30:
        return "qualitative-support", (
            "The analytic station is within 30% of the wake length of the "
            "observed station. This is qualitative support only; quantitative "
            "agreement is not claimed.")
    return "no-validation", (
        "The analytic station differs from the observed station by more than "
        "30% of the wake length; no validation is claimed.")


def main(argv: list[str]) -> int:
    """Write reattachment_comparison.json consolidating L507 and L534.

    Parameters: argv[1] = refined leg directory.
    Returns: 0 on success, 2 on missing input.
    """
    if len(argv) < 2:
        print("usage: compare_model_observation.py REFINED_LEG_DIR", file=sys.stderr)
        return 2
    leg = Path(argv[1]).resolve()
    model_path = leg.parent / "spec1to1_2200" / "recirculation_model.json"
    obs_path = leg / "reattachment_observation.json"
    camp_path = leg.parent.parent / "seeded_ga_iteration2" / "campaign_iter2.json"
    for p in (model_path, obs_path, camp_path):
        if not p.is_file():
            print(f"missing input: {p}", file=sys.stderr)
            return 2
    model = json.loads(model_path.read_text())
    obs = json.loads(obs_path.read_text())
    camp = json.loads(camp_path.read_text())
    winner = next((w for w in camp["winners"] if w["seed"] == 42), None)
    if winner is None:
        print("no seed-42 winner in campaign", file=sys.stderr)
        return 2

    x_model = float(model["x_reattachment_model_m"])
    x_obs = float(obs["x_reattachment_obs_m"])
    lw = float(model["Lw_m"])
    dx = x_obs - x_model
    rel = abs(dx) / lw
    label, scope = claim_scope(rel)

    c_pm = float(model["C_PM_model"])
    j_base = float(winner["cost"])
    w_pm = float(camp["pm_weight"])
    j2 = augmented_cost_j2(j_base, c_pm, w_pm)

    out = {
        "model_source": str(model_path),
        "observation_source": str(obs_path),
        "campaign_source": str(camp_path),
        "x_reattachment_model_m": x_model,
        "x_reattachment_obs_m": x_obs,
        "dx_m": dx,
        "Lw_model_m": lw,
        "relative_discrepancy": rel,
        "claim_scope": label,
        "claim": scope,
        "C_PM_model": c_pm,
        "J_base": j_base,
        "w_PM": w_pm,
        "J2": j2,
        "note": ("C_PM from analytical force-balance model with DSMC-measured "
                 "p_DSL/tau_DSL, not the fitted exp() screen; F_r,N not used."),
    }
    dest = leg / "reattachment_comparison.json"
    dest.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
