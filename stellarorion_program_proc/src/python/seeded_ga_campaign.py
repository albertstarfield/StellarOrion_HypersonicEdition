"""Ten-run seeded analytic GA -> elite selection -> DSMC -> IRVE-3 comparison.

This module is Python FFI-wrapper code only.  The Ada/SPARK core is NOT edited:
the existing `run_sbo_ga()` wrapper already accepts a `--seed` initiator and
runs the *analytic* screening model with no solver call in the search loop.
All ten GA passes below therefore use that same unmodified Ada runner.

PROTOCOL (Rev_Nov27_2026.md:511-523)
  1. Use ten PREDETERMINED DISTINCT seeds: 42, 43, ..., 51.
  2. Run the analytic GA once per seed (no DSMC inside any GA loop).
  3. Collect the ten winners; re-score each with the Ada FFI J(x).
  4. Select the single best winner: the ONE lowest J(x) design, ties by
     ascending seed.
  5. Run DSMC+PINN_AUX ONLY on that one design (one high-fidelity leg).
  6. Compare that design against the IRVE-3 reference and accept/reject.
  7. If required (rejection or >2 % analytic/DSMC heat-load discrepancy),
     record a bounded same-state fidelity correction c = clamp(q_DSMC/q_SG,
     0.5, 2.0) and its corrected J; do NOT run a second GA search.

Every reported number is written to the JSON artifact named by --out.
No number is ever copied from the retired `tab:ga_two_pass` table.

Usage:
    python3 seeded_ga_campaign.py --dsmc --out results/seeded_ga_campaign/campaign.json
    python3 seeded_ga_campaign.py --ga-only --out results/.../ga_only.json

The analytic search correlation defaults to Fay--Riddell (``--correlation fr``);
``--correlation sg`` restores the former Sutton--Graves behaviour.  The chosen
value is recorded in the artifact alongside the runner's own echo of it.
"""

from __future__ import annotations

import argparse
import contextlib
import csv
import hashlib
import json
import os
import sys
import time
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ada_pinn_wrapper import estimate_cd
from hiad_optimizer import (
    _GATE_DSMC_TIMEOUT_S,
    _GATE_PIPE_ITERATIONS,
    _GATE_PIPE_TARGET_STEP,
    _GATE_SKIN,
    _correction_factor,
    _gate_geometry_qa,
    _gate_preconditions,
    _load_hybrid_q,
    _load_validation_refs,
    _make_corrected_cost,
    _run_logged,
    hiad_cost_components,
    hiad_cost_function,
    run_sbo_ga,
    set_validation_refs,
)

# --- The seed scheme (exact values; mirrored in chapter_03_methodology.tex) ---
GA_SEEDS: tuple[int, ...] = tuple(range(42, 52))  # (42,43,44,45,46,47,48,49,50,51)
ELITE_COUNT = 1
DISTINCT_TOL = 1.0e-6
CORRECTION_TRIGGER_PCT = 2.0
DEFAULT_POPULATION = 50
DEFAULT_GENERATIONS = 200
# User priority: minimise heat load / peak analytic heat flux (q_SG).  This
# overrides the base W_Heat_Load=1.0 in the Ada J(x) used by the GA search so
# the search targets the low-heat vertex of the documented drag/heat Pareto
# front rather than the drag-regime default (W_Cd=30).
HEAT_LOAD_WEIGHT = 30.0
# Main-pipeline default correlation.  Fay--Riddell replaced Sutton--Graves as
# the default heat-flux correlation of the analytic screening search; the
# choice is applied inside the Ada cost, not only when re-scoring afterwards.
CORRELATION_DEFAULT = "fr"
ELITE_RULE = (
    "The selected design is the ONE winner with the lowest heat-prioritised "
    "analytic cost J(x) (heat-load weight = 30) among the 10 seeded winners; "
    "ties are broken by ascending seed. Only that single design is sent to DSMC."
)
ACCEPT_RULE = (
    "The selected design is ACCEPTED iff its fresh DSMC+PINN_AUX total heat "
    "load q_hybrid <= q_target (165.716 J/cm2, gate criterion A4); otherwise "
    "REJECTED. Peak flux and peak g are compared with IRVE-3 flight as "
    "diagnostics, not as like-for-like pass criteria."
)


def _digest(*parts: Any) -> str:
    """Stable SHA-256 of a tuple of protocol values (artifact identity)."""
    payload = json.dumps(parts, sort_keys=True, default=str).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _distinct(x: tuple[float, float, float],
              chosen: list[dict[str, Any]]) -> bool:
    """True when x differs from every already-chosen winner beyond tol."""
    return all(
        max(abs(float(a) - float(b)) for a, b in zip(x, c["x_opt"]))
        > DISTINCT_TOL
        for c in chosen
    )


def run_analytic_runs(
    population: int = DEFAULT_POPULATION,
    generations: int = DEFAULT_GENERATIONS,
    calibration_path: str | None = None,
    log_path: str | None = None,
    correlation: str = CORRELATION_DEFAULT,
) -> list[dict[str, Any]]:
    """Run the ten analytic GA passes, one per predetermined seed.

    No solver is invoked here: run_sbo_ga() drives the Ada SBO GA over the
    closed-form screening model (chapter_03_methodology.tex:506,623).
    """
    runs: list[dict[str, Any]] = []
    with contextlib.ExitStack() as stack:
        log_fh = (
            stack.enter_context(open(log_path, "w", encoding="utf-8"))
            if log_path
            else None
        )
        for i, seed in enumerate(GA_SEEDS, start=1):
            t0 = time.monotonic()
            result = run_sbo_ga(
                seed=seed,
                population_size=population,
                max_generations=generations,
                calibration_path=calibration_path,
                heat_load_weight=HEAT_LOAD_WEIGHT,
                correlation=correlation,
            )
            x_opt = tuple(float(v) for v in result["x_opt"])
            j_analytic = float(hiad_cost_function(*x_opt))
            comp = hiad_cost_components(*x_opt)
            row = {
                "run_index": i,
                "seed": seed,
                "correlation": str(result.get("correlation", correlation)),
                "x_opt": list(x_opt),
                "analytic_cost_J": j_analytic,
                "runner_fitness": float(result["cost"]),
                "analytic_Q_Jcm2": float(comp["heat_load_jcm2"]),
                "Cd": float(estimate_cd(*x_opt)),
                "physical_geometry": dict(result["physical_geometry"]),
                "n_evals": int(result["n_evals"]),
                "n_generations": int(result["n_generations"]),
                "converged": bool(result["converged"]),
                "elapsed_s": round(time.monotonic() - t0, 6),
                "winner_sha256": _digest(seed, x_opt, j_analytic),
            }
            runs.append(row)
            line = (
                f"GA run {i:2d}/10 seed={seed} J={j_analytic:.12f} "
                f"Q={row['analytic_Q_Jcm2']:.9f} Cd={row['Cd']:.9f} "
                f"gens={row['n_generations']} conv={row['converged']} "
                f"sha256={row['winner_sha256'][:16]}"
            )
            print("  " + line)
            if log_fh:
                log_fh.write(line + "\n")
                log_fh.flush()
    if len(runs) != 10 or [r["seed"] for r in runs] != list(GA_SEEDS):
        raise RuntimeError("the ten seeded GA passes did not all complete")
    return runs


def _elite_rank_key(row: dict[str, Any]) -> tuple[float, int]:
    """Deterministic elite ordering: lowest heat-prioritised cost first, then
    lowest seed.

    Ranking uses ``runner_fitness`` (the Ada runner cost evaluated with
    ``heat_load_weight = HEAT_LOAD_WEIGHT``) rather than the base-weight
    ``analytic_cost_J`` so that elite selection is consistent with the
    heat-dominant GA search.  A named, annotated key function instead of a
    bare lambda: pyrefly's strict preset reports an unannotated lambda
    parameter as implicit-any-lambda, an error under this project's config.
    """
    return (float(row["runner_fitness"]), int(row["seed"]))


def select_elites(runs: list[dict[str, Any]],
                  count: int = ELITE_COUNT) -> list[dict[str, Any]]:
    """Apply the documented elite rule to the ten analytic winners."""
    ranked = sorted(runs, key=_elite_rank_key)
    elites: list[dict[str, Any]] = []
    for row in ranked:
        if _distinct(tuple(row["x_opt"]), elites):
            elite = dict(row)
            elite["elite_rank"] = len(elites) + 1
            elites.append(elite)
        if len(elites) == count:
            break
    if len(elites) != count:
        raise RuntimeError(
            f"only {len(elites)} distinct elite designs found; need {count}"
        )
    return elites


def _csv_peak_flux(csv_path: str) -> tuple[float, float, float]:
    """Return (peak DSMC flux W/cm2, SG flux W/m2 at same row, peak step)."""
    peak = -1.0
    sg = 0.0
    step = -1.0
    with open(csv_path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            v = float(row["heatflux_max_Wm2"])
            if v > peak:
                peak = v
                sg = float(row["heatflux_sg_Wm2"])
                step = float(row["step"])
    if peak <= 0.0 or sg <= 0.0:
        raise RuntimeError(f"no positive peak flux/SG row in {csv_path}")
    return peak / 1.0e4, sg, step


def dsmc_elite(
    elite: dict[str, Any],
    refs: dict[str, float],
    steps: int,
    root: str,
    base_dir: str,
    resume: bool = False,
) -> dict[str, Any]:
    """Run the ONE post-elite DSMC+PINN_AUX leg for a single elite.

    With resume=True, a previously completed leg whose unified comparison
    JSON and target-step surf dumps are present is read back instead of
    re-running the multi-hour DSMC; this is fail-loud if the artifact is
    truncated or missing, so no verdict is ever fabricated from partial data.
    """
    elite_id = f"elite{elite['elite_rank']}_seed{elite['seed']}"
    out_rel = os.path.join("results", "seeded_ga_campaign", elite_id)
    out_dir = os.path.join(root, out_rel)
    os.makedirs(out_dir, exist_ok=True)
    phys = elite["physical_geometry"]
    geo_flags = [
        "--diameter", f"{float(phys['diameter_m']):.6f}",
        "--nose", f"{float(phys['nose_radius_m']):.6f}",
        "--tradius", f"{float(phys['toroid_radius_m']):.6f}",
        "--angle", f"{float(phys['angle_deg']):.6f}",
        "--skin", _GATE_SKIN,
    ]
    info: dict[str, Any] = {
        "elite_id": elite_id,
        "seed": elite["seed"],
        "results_dir": out_rel,
        "geometry": elite["x_opt"],
        "physical_geometry": dict(phys),
        "steps": steps,
        "skin": _GATE_SKIN,
    }
    # RESUME: a completed leg has the unified comparison JSON written by the
    # validation pipeline after the FULL 2200-step DSMC. Detect it and read
    # it back; never resume from a truncated surf-dump set.
    unified_resume = os.path.join(
        out_dir, "validation_pipeline_output", "unified_comparison_data.json")
    if resume and os.path.isfile(unified_resume):
        try:
            hybrid = _load_hybrid_q(unified_resume)
            peak_wcm2, sg_wm2, peak_step = _csv_peak_flux(
                os.path.join(out_dir, "validation_timeseries.csv"))
            c = _correction_factor(peak_wcm2 * 1.0e4, sg_wm2)
            q_dsmc = float(hybrid["q_hybrid_Jcm2"])
            info.update({
                "q_dsmc_Jcm2": q_dsmc,
                "cd_dsmc": float(hybrid["cd_hybrid"]),
                "resumed": True,
                "unified_json": os.path.relpath(unified_resume, root),
                "dsmc_peak_flux_Wcm2": peak_wcm2,
                "sg_flux_same_row_Wm2": sg_wm2,
                "peak_flux_step": peak_step,
                "correction_factor": c,
                "q_analytic_Jcm2": float(elite["analytic_Q_Jcm2"]),
                "q_analytic_relative_error_pct": (
                    (q_dsmc - float(elite["analytic_Q_Jcm2"]))
                    / float(elite["analytic_Q_Jcm2"]) * 100.0
                ),
            })
            info["irve3_comparison"] = compare_to_irve3(info, refs)
            info["accepted"] = bool(info["irve3_comparison"]["accepted"])
            print(f"[seeded-GA] RESUME {elite_id}: q_hybrid="
                  f"{q_dsmc:.6f} J/cm2 from completed artifact, "
                  f"accepted={info['accepted']}")
            return info
        except (RuntimeError, KeyError, TypeError, ValueError) as exc:
            raise RuntimeError(
                f"{elite_id}: resume artifact invalid, refusing to reuse: {exc}") from exc
    qa_rc = _gate_geometry_qa(
        os.path.join(root, "bin", "main"), geo_flags, root, f"{elite_id}-qa")
    info["qa_rc"] = qa_rc
    if qa_rc != 0:
        raise RuntimeError(f"{elite_id}: geometry QA failed (rc={qa_rc})")

    dsmc_log = os.path.join(out_dir, "dsmc.log")
    child_env = dict(os.environ)
    child_env["STELLARORION_PYTHON"] = sys.executable
    dsmc_cmd = [
        os.path.join(root, "bin", "main"), "--validate", "--headless",
        *geo_flags, "--steps", str(steps), "--results-dir", out_rel,
    ]
    info["dsmc_command"] = dsmc_cmd
    info["dsmc_log"] = os.path.relpath(dsmc_log, root)
    rc, seconds = _run_logged(
        dsmc_cmd, dsmc_log, _GATE_DSMC_TIMEOUT_S, root,
        f"{elite_id}-dsmc", env=child_env)
    info["dsmc_rc"] = rc
    info["dsmc_seconds"] = round(seconds, 3)
    if rc != 0:
        raise RuntimeError(f"{elite_id}: DSMC leg failed (rc={rc})")

    pipe_out = os.path.join(out_dir, "validation_pipeline_output")
    pipe_cmd = [
        os.path.join(root, "venv_validation", "bin", "python3"),
        os.path.join(root, "src", "python", "validation_pipeline.py"),
        "--csv", os.path.join(out_dir, "validation_timeseries.csv"),
        "--target-step", str(_GATE_PIPE_TARGET_STEP),
        "--iterations", str(_GATE_PIPE_ITERATIONS),
        "--device", "auto", "--headless", "--output-dir", pipe_out,
    ]
    pipe_log = os.path.join(out_dir, "pipeline.log")
    info["pipeline_log"] = os.path.relpath(pipe_log, root)
    rc, seconds = _run_logged(
        pipe_cmd, pipe_log, 3600, root, f"{elite_id}-pipeline")
    info["pipeline_rc"] = rc
    info["pipeline_seconds"] = round(seconds, 3)
    if rc != 0:
        raise RuntimeError(f"{elite_id}: PINN pipeline failed (rc={rc})")

    unified = os.path.join(pipe_out, "unified_comparison_data.json")
    hybrid = _load_hybrid_q(unified)
    peak_wcm2, sg_wm2, peak_step = _csv_peak_flux(
        os.path.join(out_dir, "validation_timeseries.csv"))
    c = _correction_factor(peak_wcm2 * 1.0e4, sg_wm2)
    q_dsmc = float(hybrid["q_hybrid_Jcm2"])
    info.update({
        "q_dsmc_Jcm2": q_dsmc,
        "cd_dsmc": float(hybrid["cd_hybrid"]),
        "unified_json": os.path.relpath(unified, root),
        "dsmc_peak_flux_Wcm2": peak_wcm2,
        "sg_flux_same_row_Wm2": sg_wm2,
        "peak_flux_step": peak_step,
        "correction_factor": c,
        "q_analytic_Jcm2": float(elite["analytic_Q_Jcm2"]),
        "q_analytic_relative_error_pct": (
            (q_dsmc - float(elite["analytic_Q_Jcm2"]))
            / float(elite["analytic_Q_Jcm2"]) * 100.0
        ),
    })
    info["irve3_comparison"] = compare_to_irve3(info, refs)
    info["accepted"] = bool(info["irve3_comparison"]["accepted"])
    return info


def compare_to_irve3(info: dict[str, Any],
                     refs: dict[str, float]) -> dict[str, Any]:
    """Compare one elite's DSMC result to the IRVE-3 reference artifact."""
    q_dsmc = float(info["q_dsmc_Jcm2"])
    q_flight = float(refs["flight_q_jcm2"])
    q_target = float(refs["q_target_jcm2"])
    q_peak = float(info["dsmc_peak_flux_Wcm2"])
    peak_flight = float(refs["flux_ref_wcm2"])
    return {
        "reference_artifact": os.path.join(
            "results", "00_reference", "validation_pipeline_output",
            "unified_comparison_data.json"),
        "q_flight_irve3_Jcm2": q_flight,
        "q_target_Jcm2": q_target,
        "q_dsmc_Jcm2": q_dsmc,
        "q_dsmc_minus_flight_pct": (q_dsmc - q_flight) / q_flight * 100.0,
        "q_dsmc_minus_target_pct": (q_dsmc - q_target) / q_target * 100.0,
        "peak_flux_dsmc_Wcm2": q_peak,
        "peak_flux_flight_Wcm2": peak_flight,
        "peak_flux_ratio_vs_flight": q_peak / peak_flight,
        "like_for_like": False,
        "accepted": bool(q_dsmc <= q_target),
        "rule": ACCEPT_RULE,
    }


def apply_correction(elites: list[dict[str, Any]],
                     validations: list[dict[str, Any]]) -> dict[str, Any]:
    """Record bounded post-search correction; never re-run the GA."""
    triggered = [
        v for v in validations
        if (not v["accepted"])
        or abs(v["q_analytic_relative_error_pct"]) > CORRECTION_TRIGGER_PCT
    ]
    by_seed = {e["seed"]: e for e in elites}
    rows = []
    for v in triggered:
        elite = by_seed[v["seed"]]
        c = float(v["correction_factor"])
        j_corr = float(_make_corrected_cost(c)(*elite["x_opt"]))
        rows.append({
            "seed": v["seed"],
            "elite_id": v["elite_id"],
            "trigger": (
                "rejected" if not v["accepted"]
                else "analytic/DSMC discrepancy > 2 %"
            ),
            "correction_factor": c,
            "analytic_J": float(elite["analytic_cost_J"]),
            "corrected_J": j_corr,
            "ga_rerun_performed": False,
        })
    return {
        "triggered": bool(rows),
        "trigger_pct": CORRECTION_TRIGGER_PCT,
        "rule": (
            "c = clamp(q_DSMC_peak / q_SG_same_row, 0.5, 2.0); "
            "J_corr(x) = J(x) + (c-1)*heat_load_ratio(x). "
            "Applied after elite selection; no second GA search."
        ),
        "rows": rows,
    }


def _parse(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", required=True, help="campaign JSON artifact path")
    p.add_argument("--ga-only", action="store_true",
                   help="run the ten analytic GA passes, omit DSMC")
    p.add_argument("--dsmc", action="store_true",
                   help="include the post-elite DSMC legs (default off)")
    p.add_argument("--steps", type=int, default=2200,
                   help="SPARTA timestep count for each elite (default 2200)")
    p.add_argument("--elites", type=int, default=ELITE_COUNT)
    p.add_argument("--population", type=int, default=DEFAULT_POPULATION)
    p.add_argument("--generations", type=int, default=DEFAULT_GENERATIONS)
    p.add_argument("--calibration", default=None)
    p.add_argument("--correlation", choices=("fr", "sg", "dkr", "chapman", "vd"),
                   default=CORRELATION_DEFAULT,
                   help="stagnation correlation used by the analytic GA cost "
                        "(default: fr; Fay--Riddell replaced Sutton--Graves "
                        "as the main-pipeline default)")
    p.add_argument("--resume", action="store_true",
                   help="reuse completed elite DSMC artifacts instead of re-running")
    args = p.parse_args(argv)
    if args.steps <= 0 or args.population < 1 or args.generations < 1:
        p.error("--steps/--population/--generations must be positive")
    return args


def main(argv: list[str] | None = None) -> int:
    args = _parse(argv)
    root = os.path.abspath(os.path.join(
        os.path.dirname(os.path.abspath(__file__)), os.pardir, os.pardir))
    out_path = args.out if os.path.isabs(args.out) else os.path.join(root, args.out)
    if args.ga_only and os.path.basename(out_path) == "campaign.json":
        print("ERROR: --ga-only cannot write campaign.json; "
              "use a GA-only filename such as ga_only.json, or add --dsmc "
              "for the full single-design campaign", file=sys.stderr)
        return 2
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    log_dir = os.path.dirname(out_path)
    refs = _load_validation_refs()
    set_validation_refs(
        refs["q_target_jcm2"], refs["flux_ref_wcm2"],
        refs["tau_sec"], refs["cd_ref"])
    print(f"[seeded-GA] seeds={list(GA_SEEDS)} elites={args.elites} "
          f"correlation={args.correlation} (default={CORRELATION_DEFAULT})")
    runs = run_analytic_runs(
        population=args.population, generations=args.generations,
        calibration_path=args.calibration,
        log_path=os.path.join(log_dir, "ga_runs.log"),
        correlation=args.correlation)
    elites = select_elites(runs, args.elites)
    print("[seeded-GA] elites: " + ", ".join(
        f"seed {e['seed']} J={e['analytic_cost_J']:.9f}" for e in elites))

    payload: dict[str, Any] = {
        "protocol": "10 seeded analytic GA runs -> select the single best "
                    "design -> DSMC on that one design only -> IRVE-3 "
                    "comparison -> correction",
        "seed_scheme": {
            "choice": "10 predetermined distinct seeds",
            "seeds": list(GA_SEEDS),
            "ada_core_modified": False,
        },
        "elite_rule": ELITE_RULE,
        "accept_rule": ACCEPT_RULE,
        "correlation": args.correlation,
        "correlation_default": CORRELATION_DEFAULT,
        "refs": refs,
        "ga_runs": runs,
        "elites": elites,
        "dsmc": [],
        "complete": False,
        "complete_rule": (
            "true iff --dsmc ran and every selected elite has a DSMC "
            "verdict; a --ga-only artifact always has complete=false"
        ),
        "correction": {"triggered": False, "rows": []},
    }
    do_dsmc = bool(args.dsmc and not args.ga_only)
    if do_dsmc:
        ok, _paths = _gate_preconditions(root)
        if not ok:
            print("ERROR: DSMC preconditions failed; no verdict fabricated",
                  file=sys.stderr)
            return 1
        for elite in elites:
            elite_id = f"elite{elite['elite_rank']}_seed{elite['seed']}"
            print(f"[seeded-GA] DSMC on {elite_id} "
                  f"(seed {elite['seed']}) ...")
            result = dsmc_elite(elite, refs, args.steps, root, log_dir,
                               resume=args.resume)
            payload["dsmc"].append(result)
            print(f"  q_DSMC={result['q_dsmc_Jcm2']:.6f} J/cm2 "
                  f"accepted={result['accepted']}")
        payload["correction"] = apply_correction(elites, payload["dsmc"])
        payload["complete"] = bool(
            len(payload["dsmc"]) == len(elites)
            and all("accepted" in row for row in payload["dsmc"])
        )
    payload["artifact_sha256"] = _digest(
        runs, elites, payload["dsmc"], payload["correction"])
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2, sort_keys=False)
    print(f"[seeded-GA] artifact: {out_path}")
    print(f"[seeded-GA] sha256: {payload['artifact_sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
