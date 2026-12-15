"""Render timestep-refinement evidence from verified JSON artifacts.

No values are invented. Raw Q_DSMC is not a verdict; heat-load units elsewhere use J/cm$^2$.
The equal-step comparison is not an equal-physical-time comparison.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt

FIG_DIR = Path(__file__).resolve().parent
REPO_ROOT = FIG_DIR.parents[2]
RESULTS = REPO_ROOT / "stellarorion_program_proc" / "results" / "seeded_ga_iteration2"
DATA = RESULTS / "timestep_convergence_grid075_dt_half.json"
OUT = FIG_DIR / "timestep_convergence_payload_c6_grid075_dt_half.png"


def main() -> None:
    with DATA.open(encoding="utf-8") as handle:
        data = json.load(handle)
    metrics = data["metrics"]
    labels = ["heatflux_avg", "heatflux_max", "drag_avg", "lift_avg"]
    keys = ["heatflux_avg_Wm2", "heatflux_max_Wm2", "drag_avg_N", "lift_avg_N"]
    changes = [float(metrics[k]["rel_diff_pct"]) for k in keys]
    scatter = [float(metrics[k]["scatter_dt_half_pct"]) for k in keys]
    raw_q = float(data["raw_Q_DSMC"]["rel_diff_last3_pct"])

    plt.rcParams.update({"font.size": 9.2, "axes.titlesize": 10.5})
    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(9.4, 4.2))
    x = range(len(labels))

    ax0.bar(x, changes, color=["#E15759" if v >= 5 else "#59A14F" for v in changes])
    ax0.set_xticks(list(x)); ax0.set_xticklabels(labels, rotation=20, ha="right")
    ax0.set_ylabel("relative change, dt 1e-6 → 5e-7 (%)")
    ax0.set_title("Last-3 change at 4400 steps: NOT converged")
    ax0.axhline(5, color="black", linestyle="--", linewidth=1, label="5%")
    ax0.axhline(10, color="gray", linestyle=":", linewidth=1, label="10%")
    ax0.grid(axis="y", alpha=0.25); ax0.legend(fontsize=8)
    for i, v in enumerate(changes):
        ax0.text(i, v + 0.25, f"{v:.3f}%", ha="center", fontsize=8)

    ax1.bar(x, scatter, color=["#E15759" if v >= 5 else "#59A14F" for v in scatter])
    ax1.set_xticks(list(x)); ax1.set_xticklabels(labels, rotation=20, ha="right")
    ax1.set_ylabel("last-3 scatter at dt=5e-7 (%)")
    ax1.set_title("Tail scatter: only drag + lift inside 5%")
    ax1.axhline(5, color="black", linestyle="--", linewidth=1, label="5%")
    ax1.axhline(10, color="gray", linestyle=":", linewidth=1, label="10%")
    ax1.grid(axis="y", alpha=0.25); ax1.legend(fontsize=8)
    for i, v in enumerate(scatter):
        ax1.text(i, v + 0.25, f"{v:.3f}%", ha="center", fontsize=8)

    fig.suptitle("Grid .75, 4400 steps, fnum fixed 3.5e19; unequal physical time", fontsize=11)
    fig.text(
        0.01, 0.01,
        f"Raw Q_DSMC change {raw_q:.3f}% (not a verdict); FR heat load uses J/cm$^2$. "
        "Equal-time check requires 8800 steps at dt=5e-7; not performed.",
        fontsize=8,
    )
    fig.tight_layout(rect=(0.0, 0.055, 1.0, 0.93))
    fig.savefig(OUT, dpi=200, facecolor="white")
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")
    print(f"changes={changes} scatter={scatter} raw_Q_DSMC={raw_q}%")
    print(f"converged={data['converged']} meets5={data['meets5']['overall']} meets10={data['meets10']['overall']}")


if __name__ == "__main__":
    main()
