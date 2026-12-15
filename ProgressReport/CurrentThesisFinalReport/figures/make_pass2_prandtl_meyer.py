"""Render verified Pass-2 Prandtl--Meyer optimization results.

Reads only recorded campaign artifacts; no result values are invented.
All printed heat-load quantities use J/cm$^2$; scalar objective terms are dimensionless.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt

FIG_DIR = Path(__file__).resolve().parent
REPO_ROOT = FIG_DIR.parents[2]
RESULTS = REPO_ROOT / "stellarorion_program_proc" / "results" / "seeded_ga_iteration2"
OUT = FIG_DIR / "pass2_prandtl_meyer_optimization.png"


def load_selected(name: str) -> dict:
    with (RESULTS / name).open(encoding="utf-8") as handle:
        return json.load(handle)["selected"]


def main() -> None:
    canonical = load_selected("campaign_iter2.json")
    conditional = load_selected("campaign_iter2_recheck_mr7.json")

    components = canonical["components"]
    recirculation = canonical["recirculation"]
    pm_weight = 100.0

    # Eq. components recorded by the verified Ada FFI + Pass-2 driver.
    terms = [
        ("Heat load", float(components["heat_load_ratio"])),
        ("Flux", 0.5 * float(components["flux_ratio"])),
        ("Ballistic", 0.5 * float(components["beta_dev"])),
        ("Drag deficit", 30.0 * float(components["cd_deficit"])),
        ("Envelope penalty", float(components["penalty"])),
        ("Prandtl--Meyer", pm_weight * float(recirculation["recirculation_penalty"])),
    ]
    labels = [label for label, _ in terms]
    values = [value for _, value in terms]

    plt.rcParams.update({
        "font.size": 9.5,
        "axes.titlesize": 11,
        "axes.labelsize": 9.5,
    })
    fig, (ax_left, ax_right) = plt.subplots(1, 2, figsize=(9.2, 4.4))

    colors = ["#4C78A8", "#59A14F", "#F1CE63", "#4C78A8", "#E15759", "#B279A2"]
    ax_left.bar(range(len(labels)), values, color=colors)
    ax_left.set_xticks(range(len(labels)))
    ax_left.set_xticklabels(labels, rotation=25, ha="right")
    ax_left.set_ylabel("Contribution to scalar cost $J$ (dimensionless)")
    ax_left.set_title("Canonical Pass-2 cost decomposition")
    ax_left.grid(axis="y", alpha=0.25)
    ax_left.axhline(0.0, color="black", linewidth=0.7)
    ax_left.set_ylim(0.0, max(values) * 1.08)
    for idx, value in enumerate(values):
        if value > 1.0:
            if value > 30.0:
                # Keep the tall bar's label off the top spine.
                ax_left.text(idx, value - 1.2, f"{value:.3f}", ha="center",
                             va="top", fontsize=8, color="white")
            else:
                ax_left.text(idx, value + 0.8, f"{value:.3f}", ha="center",
                             va="bottom", fontsize=8)

    c_labels = ["$J_{can}$", "$J_{cond}$", "$P_{can}$", "$P_{cond}$"]
    c_values = [
        float(canonical["cost"]),
        float(conditional["cost"]),
        float(components["penalty"]),
        float(conditional["components"]["penalty"]),
    ]
    c_bars = ax_right.bar(range(len(c_values)), c_values,
                          color=["#4C78A8", "#F58518", "#E15759", "#F1CE63"])
    for bar, entry in zip(c_bars, (
            "$J_{can}$: canonical cost",
            "$J_{cond}$: conditional ($R_{max}=7$)",
            "$P_{can}$: canonical penalty",
            "$P_{cond}$: conditional penalty")):
        bar.set_label(entry)
    ax_right.set_xticks(range(len(c_values)))
    ax_right.set_xticklabels(c_labels)
    ax_right.legend(fontsize=7.0, loc="upper right", framealpha=0.95)
    ax_right.set_title("Canonical vs conditional re-run")
    ax_right.set_ylabel("Scalar objective contribution")
    ax_right.grid(axis="y", alpha=0.25)
    for idx, value in enumerate(c_values):
        ax_right.text(idx, value + max(c_values) * 0.02, f"{value:.4f}", ha="center", va="bottom", fontsize=8)

    fig.suptitle("Pass-2 Prandtl--Meyer optimization; conditional scenario not canonical", fontsize=12)
    fig.text(
        0.01,
        0.01,
        "Source: campaign_iter2.json + campaign_iter2_recheck_mr7.json. "
        "Screening proxy, not validated wake solver; heat-load quantities elsewhere use J/cm$^2$.",
        fontsize=8,
    )
    fig.tight_layout(rect=(0.0, 0.05, 1.0, 0.94))
    fig.savefig(OUT, dpi=200, facecolor="white")
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes); printed source heat-load units use J/cm$^2$")
    print("canonical_X", canonical["x"], "J", canonical["cost"], "Penalty", components["penalty"], "PM", recirculation["recirculation_penalty"])
    print("conditional_mr7_X", conditional["x"], "J", conditional["cost"], "Penalty", conditional["components"]["penalty"])
    print("canonical_term_sum", sum(values), "canonical_total_with_PM", float(canonical["cost"]))
    print("Q_Jcm2", components["heat_load_jcm2"], "Q_target_ratio", components["heat_load_ratio"])
    print("Q_conditional_Jcm2", conditional["components"]["heat_load_jcm2"], "Q_target_ratio", conditional["components"]["heat_load_ratio"])


if __name__ == "__main__":
    main()
