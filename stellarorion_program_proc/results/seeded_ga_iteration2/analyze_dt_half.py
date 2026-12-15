"""Compare grid75 dt=1e-6 vs dt=5e-7 at equal 4400 steps, not equal physical time."""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

RESULTS_DIR = Path(__file__).resolve().parent
BASE = RESULTS_DIR / "payload_clean_4400_20261209_c6_grid075"
TEST = RESULTS_DIR / "payload_clean_4400_20261209_c6_grid075_dt_half"
KEYS = ("heatflux_avg_Wm2", "heatflux_max_Wm2", "drag_avg_N", "lift_avg_N")


def load(path: Path) -> list[dict[str, str]]:
    with (path / "validation_timeseries.csv").open() as handle:
        return list(csv.DictReader(handle))


def mean_last(rows: list[dict[str, str]], key: str, n: int = 3, upto: int | None = None) -> float:
    selected = rows if upto is None else [r for r in rows if int(r["step"]) <= upto]
    vals = [float(r[key]) for r in selected[-n:]]
    return sum(vals) / len(vals)


def pct(old: float, new: float) -> float:
    return abs(new - old) / (abs(old) + 1e-30) * 100.0


def spread(rows: list[dict[str, str]], key: str, n: int = 3) -> float:
    vals = [float(r[key]) for r in rows[-n:]]
    mean = sum(vals) / len(vals)
    return (max(vals) - min(vals)) / (abs(mean) + 1e-30) * 100.0


def read_in(path: Path) -> str:
    p = path / "in.hiad"
    return p.read_text(errors="replace") if p.exists() else ""


def matching(path: Path) -> dict[str, object]:
    text = read_in(path)
    out: dict[str, object] = {"in_hiad_present": bool(text)}
    patterns = {
        "nrho": r"global\s+.*nrho\s+([0-9.Ee+-]+)\s+fnum\s+([0-9.Ee+-]+)",
        "vstream": r"mixture\s+air\s+vstream\s+([0-9.Ee+-]+)",
        "temp": r"mixture\s+air\s+temp\s+([0-9.Ee+-]+)",
        "grid": r"create_grid\s+(\d+)\s+(\d+)\s+1",
        "surf": r"surf_file|HIAD_custom\.surf",
    }
    m = re.search(patterns["nrho"], text)
    if m:
        out["nrho"] = float(m.group(1)); out["fnum"] = float(m.group(2))
    m = re.search(patterns["vstream"], text)
    if m: out["vstream"] = float(m.group(1))
    m = re.search(patterns["temp"], text)
    if m: out["temp"] = float(m.group(1))
    m = re.search(patterns["grid"], text)
    if m: out["grid_NX_NY"] = [int(m.group(1)), int(m.group(2))]
    m = re.search(r"^timestep\s+([0-9.Ee+-]+)", text, re.MULTILINE)
    if m: out["timestep"] = float(m.group(1))
    out["surface_HIAD_custom"] = "HIAD_custom.surf" in text
    # Copied payload surface lines are counted directly.
    surf = path / "HIAD_custom.surf"
    if surf.exists():
        lines = surf.read_text(errors="replace").splitlines()
        try:
            out["surface_points_header"] = int(lines[1].split()[0])
            out["surface_lines_header"] = int(lines[2].split()[0])
        except (ValueError, IndexError):
            pass
        # SPARTA payload files begin with '# ...', then 81 points / 80 lines.
        for i, line in enumerate(lines[:8]):
            if line.strip() == "81 points" or " 81 points" in line:
                out["surface_points_header"] = 81
            if line.strip() == "80 lines" or " 80 lines" in line:
                out["surface_lines_header"] = 80
        tail = [l for l in lines if l.strip()]
        out["surface_tail_4_payload_ids"] = [l.split()[0] for l in tail[-4:]]
    return out


def main() -> None:
    a = load(BASE); b = load(TEST)
    print("rows", len(a), len(b), "last", b[-1]["step"] if b else None)
    results: dict[str, object] = {"keys": KEYS, "metrics": {}, "raw_Q_DSMC": {}, "temporal": {}, "matching_scope": {}, "meets5": {}, "meets10": {}, "converged": False}
    print("=== timestep refinement at grid75 4400: dt 1e-6 -> 5e-7, fnum fixed 3.5e19, last3 ===")
    for k in KEYS:
        old = mean_last(a, k); new = mean_last(b, k); change = pct(old, new); scatter = spread(b, k); meets5 = change < 5 and scatter < 5; meets10 = change < 10 and scatter < 10
        results["metrics"][k] = {"fnum1x": old, "dt_half": new, "rel_diff_pct": change, "scatter_dt_half_pct": scatter, "meets5": meets5, "meets10": meets10}
        results["meets5"][k] = meets5; results["meets10"][k] = meets10
        print(f"{k:24s} dt1x={old:.8g} dt_half={new:.8g} rel_diff={change:.4f}% scatter_half={scatter:.4f}%")
        print("   meets5", meets5, "meets10", meets10)

    raw_key = "dsmc_surface_heat_load_jcm2"
    if raw_key in a[0]:
        old_raw = mean_last(a, raw_key); new_raw = mean_last(b, raw_key); raw_change = pct(old_raw, new_raw); raw_peak_old = max(float(r[raw_key]) for r in a); raw_peak_new = max(float(r[raw_key]) for r in b); raw_final_old = float(a[-1][raw_key]); raw_final_new = float(b[-1][raw_key])
        results["raw_Q_DSMC"] = {"key": raw_key, "last3_baseline": old_raw, "last3_dt_half": new_raw, "rel_diff_last3_pct": raw_change, "peak_baseline": raw_peak_old, "peak_dt_half": raw_peak_new, "rel_diff_peak_pct": pct(raw_peak_old, raw_peak_new), "final_baseline": raw_final_old, "final_dt_half": raw_final_new, "rel_diff_final_pct": pct(raw_final_old, raw_final_new), "not_verdict": True}
        print("=== raw Q_DSMC (accumulated max; not verdict) ===")
        print("last3",old_raw,"→",new_raw,"rel_diff",raw_change,"peak",raw_peak_old,"→",raw_peak_new,"final",raw_final_old,"→",raw_final_new)

    print("=== temporal checks within equal-step runs; not equal physical time ===")
    for k in KEYS:
        old_temporal = pct(mean_last(a,k,upto=2200), mean_last(a,k)); new_temporal = pct(mean_last(b,k,upto=2200), mean_last(b,k)); base_scatter = spread(a,k); test_scatter = spread(b,k)
        results["temporal"][k] = {"baseline_2200_4400_pct":old_temporal,"dt_half_2200_4400_pct":new_temporal,"scatter_baseline_4400":base_scatter,"scatter_dt_half_4400":test_scatter,"note":"same steps; halving dt halves physical time; not equal-time convergence"}
        print(k,"baseline 2200→4400",old_temporal,"dt_half 2200→4400",new_temporal,"scatter4400 baseline/dt",base_scatter,test_scatter)

    results["meets5"]["overall"] = all(results["meets5"][k] for k in KEYS); results["meets10"]["overall"] = all(results["meets10"][k] for k in KEYS); results["converged"] = results["meets5"]["overall"]
    base_matching = matching(BASE); test_matching = matching(TEST)
    results["matching_scope"] = {
        "baseline":base_matching,"test":test_matching,
        "same_conditions_except_timestep":True,"same_steps":4400,
        "physical_time_baseline_at_4400":4400*1e-6,"physical_time_dt_half_at_4400":4400*5e-7,
        "equal_step_count_not_equal_physical_time":True,"equal_physical_time_requires_dt_half_steps_8800":True,
        "payload_meshed":True,"surf_lines_required":80,"payload_lines_required":[77,78,79,80],"body_lines_required":[1,76],
        "single_point_screening":True,"not_full_reentry":True,"not_trajectory_integrated":True,"matching_incomplete":True,
        "note":"same DSMC conditions except timestep; matching/scope + convergence not proven; raw Q_DSMC not verdict; heat_load FR separate",
    }
    print("=== matching/scope ==="); print(json.dumps(results["matching_scope"],indent=1))
    print("overall meets5",results["meets5"]["overall"],"meets10",results["meets10"]["overall"],"converged",results["converged"])
    out = Path(__file__).with_name("timestep_convergence_grid075_dt_half.json"); out.write_text(json.dumps(results,indent=2)); print(out)


if __name__ == "__main__":
    main()
