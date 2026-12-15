# Context bundle: replace legacy-candidate figures in Chapter 4

## Operator decision (2026-12-15)
- "optimized" in Chapter 4 figures was traced to FAILED legacy candidates
  `03_opt_geometry` (round-1 gate, VALIDATION FAILED) and `validation_optimized_round2`.
- Replace with THREE-WAY comparison: Reference | Pass-1 | Pass-2.
- RECOMPUTE all numeric prose from new data.
- Commit/push stays blocked (explicit operator no-push).

## Verified TPS data (generated 2026-12-15, canonical condition 52.06921 km / 3101.079 m/s, nose 0.55 m)
Solver: stellarorion_program_proc/scripts/run_tps_conduction_step2200.py (Ada FFI, 3648 elements, 5 plies)
Directories (each has tps_step2200_{elements,layers,profiles}.csv + summary.json):
- Reference: stellarorion_program_proc/results/tps_conduction/00_reference/
- Pass-1:    stellarorion_program_proc/results/tps_conduction/Pass1/   (from seeded_ga_campaign/elite1_seed42)
- Pass-2:    stellarorion_program_proc/results/tps_conduction/Pass2/   (from seeded_ga_iteration2/dsmc_validation)

Summary values (from each summary.json):
- q_SG = q_peak = 193154.21875 W/m^2 (19.315 W/cm^2) for ALL three
- T_s mean/max: Reference 801.350/1430.249 K (verify), Pass-1 798.307/1430.249 K, Pass-2 830.234/1430.249 K
- T_back = 300 K everywhere
- Re-radiation share mean: reference (read CSV), Pass-1 85.27%, Pass-2 87.69%
- Elements q_i==0: 864; over 523.15 K limit: 2208/3648 (both GA designs)

## Figures to regenerate (Image Specialist eyeballed all; all currently legible PASS)
Generator `figures/make_tps_comparison_print.py` (FIG_DIR = figures/):
- tps_thermal_print.png  (Figure 4.15) -> 3 columns reference|Pass-1|Pass-2
- tps_balance_print.png  (Figure 4.16) -> 3 columns
  Current TREES = [("00_reference","reference"),("03_opt_geometry","optimized")].
  Data loader `_load(tree)` reads results/tps_conduction/<tree>/. Point paths at 00_reference, Pass1, Pass2.
  Column labels: "reference","Pass-1","Pass-2". Keep print-size typography and text audits.
Generator `figures/make_tps_ply_figure.py`:
- tps_ply_conduction.png -> panel (b) legend currently "reference geometry"/"optimised geometry"; make 3 series reference/Pass-1/Pass-2 from the three CSV dirs.
Generator `figures/make_results_plates.py`:
- flight_history_panel.png -> header "optimised topology (validation_optimized_round2)"; make 3 columns reference|Pass-1|Pass-2 from each tree's validation_timeseries.csv (Pass-1: seeded_ga_campaign/elite1_seed42; Pass-2: seeded_ga_iteration2/dsmc_validation). Both have step-2200 rows.
- field_development_strip.png -> legend "optimized body (03_opt_geometry)"; replace with Pass-1/Pass-2 body outlines (HIAD_custom.surf of each GA tree) alongside reference.

## False positives — DO NOT TOUCH
surface_pressure_vs_axial.png, grid_independence_qoi.png, survivability_panel.png, heatflux_vs_x_panel.png

## Prose to recompute (chapter_04_results.tex)
Any number tied to the legacy tree, e.g. "830.03 K", "29 K hotter", peak flux, re-rad share.
Trace every changed number to the new summary.json / CSVs. Keep canonical Pass-2 cost data unchanged.

## Verification required
- Run each generator with venv_validation/bin/python3.
- report_warnings.py VERDICT CLEAN; U+2013/U+2014 = 0 in edited .tex.
- Every regenerated figure eyeballed by Image Specialist (visual PASS, no clipping/overlap).
