# Replace legacy-candidate figures in Chapter 4 (operator-approved)

## Scope (operator decision 2026-12-15)
"optimized" was traced to FAILED legacy candidates `03_opt_geometry` (round-1
gate, VALIDATION FAILED) and `validation_optimized_round2`. Operator chose:
- replace with THREE-WAY comparison: Reference vs Pass-1 vs Pass-2
- RECOMPUTE all numeric prose from new data
- EYEBALL each regenerated figure (done via Image Specialist — see below)

## Eyeball triage (Image Specialist, 2026-12-15) — 9 figures, all legible PASS
Genuine legacy references to REPLACE (5):
1. tps_thermal_print.png        -> 03_opt_geometry column header "optimized"
2. tps_balance_print.png        -> 03_opt_geometry column header "optimized"
3. tps_ply_conduction.png       -> 03_opt_geometry legend "optimised geometry"
4. field_development_strip.png  -> legend "optimized body (03_opt_geometry)"
5. flight_history_panel.png     -> header "validation_optimized_round2"

False positives (generator grep hit, NO legacy label in image) — DO NOT touch:
- surface_pressure_vs_axial.png, grid_independence_qoi.png,
  survivability_panel.png, heatflux_vs_x_panel.png

## Atomic actions
| # | Action | Verification | Status |
|---|--------|--------------|--------|
| 1 | Read flight conditions (alt/vel) for Pass-1 elite1_seed42 and Pass-2 dsmc_validation | step-2200 row from each validation_timeseries.csv | DONE |
| 2 | Register two new trees in TPS solver PER_PLY_TREES and plot STAGE_TEXT_INFO | DONE: solved via --out-dir (no tree registration needed); canonical cond 52.06921km/3101.079m/s, nose 0.55 |
| 3 | Generate per-ply TPS CSVs for Pass-1 and Pass-2 (3648 cells, 48 plies) | DONE: tps_conduction/Pass1 + Pass2, 4 files each; q_SG=193154.2, T_s mean 798.3/830.2 K |
| 4 | Rewrite make_tps_comparison_print.py -> 3-way; regen tps_thermal_print + tps_balance_print | 3 labeled columns, numbers from CSVs | DONE: 3 cols reference/Pass-1/Pass-2, text audit 0 findings, print pt preserved |
| 5 | Rewrite make_tps_ply_figure.py -> 3-way; regen tps_ply_conduction | 3 series, numbers from CSVs | DONE: legend reference/Pass-1/Pass-2, 0 legacy strings |
| 6 | Rewrite make_results_plates.py: flight_history_panel + field_development_strip -> Pass-1/Pass-2 | no legacy tree strings in output | DONE: 4x3 CSV-driven plate + 3-outline strip; survivability/geom left untouched |
| 7 | Recompute Chapter 4 prose numbers (830.03 K, "29 K hotter", peak flux, etc.) from new CSVs | every changed number traced to CSV | DONE: 830.234 K=Pass-2 mean (+28.88 vs ref), 798.307 K=Pass-1 (-3.05), all traced to TPS_THREE_WAY_NUMBERS.md |
| 8 | Rebuild thesis CLEAN; U+2013/U+2014 zero; captions one line | report_warnings VERDICT CLEAN | DONE: VERDICT CLEAN (0 warn/ref/box/err), dashes 0 in edited tex |
| 9 | Eyeball all regenerated figures via Image Specialist | visual PASS per figure | IN PROGRESS: flight/field PASS; 3 TPS figures pending |

## Constraints
- Ada/SPARK primary; Python is FFI wrapper only. Reuse existing solver, no new physics.
- No commit/push (explicit operator no-push).
- Every figure visually inspected, never accepted on exit code alone.
