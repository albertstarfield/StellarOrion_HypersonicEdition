# Evidence file: ALL recomputed numbers from the three new TPS data dirs

Generated 2026-12-15 for the prose/figure agents and final audit.
Every number below is either read verbatim from a `tps_step2200_summary.json` or
recomputed from that dir's `tps_step2200_{elements,layers,profiles}.csv` with
`stellarorion_program_proc/venv_validation/bin/python3`. No invented values.
Values are quoted at full stored precision; rounded display forms are marked as such.

Scope — the three directories under `stellarorion_program_proc/results/tps_conduction/`:

| label | directory |
|---|---|
| Reference | `00_reference/` |
| Pass-1 | `Pass1/` |
| Pass-2 | `Pass2/` |

(The legacy `03_opt_geometry/` dir is **out of scope**; it is the FAILED candidate
the three-way comparison replaces.)

---

## 0. Provenance and solve condition

Source of truth for the "tree" column of Pass-1 and Pass-2 is the operator context bundle
`results/goal_progress/BUNDLE_LEGACY_FIGURES.md` (lines 10-15 and 34), **not** the
summary JSONs: both Pass summary files record `"tree": "unnamed"`,
`"role": "not stated by the caller"`, `tree_step2200_alt_km = null`,
`tree_step2200_vel_ms = null`, `condition_matches_tree = null`. That is because those
runs were invoked without `--tree`, so the solver did not stamp DSMC-tree provenance.
The DSMC trees themselves are present on disk, which substantiates the operator
attribution (`.../results/` is the base of the paths below).

| label | summary `provenance.tree` (as recorded) | DSMC tree of the snapshot (operator bundle + on-disk evidence) | summary `snapshot` | solve condition used (`altitude_km_used`, `velocity_ms_used`) | `condition_matches_tree` |
|---|---|---|---|---|---|
| Reference | `00_reference` | validation reference tree `00_reference` (the dataset `hiad_optimizer.py` measures every objective against; freshest step-2200 dump on disk, 2026-10-06 12:35 per the summary `verdict` string) | `surf_2200.vtu` | 52.06921 km, 3101.079 m/s | true (summary also records tree step-2200 alt/vel = 52.06921 km / 3101.079 m/s) |
| Pass-1 | `unnamed` | `seeded_ga_campaign/elite1_seed42` (elite-1, seed 42). On disk: `seeded_ga_campaign/elite1_seed42/HIAD_custom.surf`, `validation_timeseries.csv` | `surf_2200.vtu` | 52.06921 km, 3101.079 m/s | null (not asserted by the solver) |
| Pass-2 | `unnamed` | `seeded_ga_iteration2/dsmc_validation`. On disk: `seeded_ga_iteration2/dsmc_validation/paraview/surf_2200.vtu`, `HIAD_custom.surf`, `validation_timeseries.csv` | `surf_2200.vtu` | 52.06921 km, 3101.079 m/s | null (not asserted by the solver) |

Common setup for all three (context bundle line 10-12 + summary `elements`/`layup`):
solver `stellarorion_program_proc/scripts/run_tps_conduction_step2200.py` (Ada FFI),
3648 surface elements, 5 plies, step-2200 snapshot, nose radius 0.55 m, canonical
trajectory point 52.06921 km / 3101.079 m/s.

### q_SG is identical in all three dirs — stated explicitly

`q_sg_Wm2 = q_peak_Wm2 = 193154.21875 W/m^2` (`q_peak_Wcm2 = 19.315421875 W/cm^2`)
in **all three** summary.json files, and the per-element maximum of `q_sg_Wm2` in
all three `elements.csv` files is also 193154.21875 W/m^2. **This is expected and
must not be "corrected":** all three cases were solved at the same canonical
condition (52.06921 km, 3101.079 m/s, nose 0.55 m), so the stagnation-point
convective heat flux is fixed by the trajectory condition, not by the geometry or
DSMC tree. The three-way comparison differs only in how that shared heat load is
redistributed across the surface (T_s, re-rad share, over-limit count), never in
the imposed peak flux. `nextel_bf20_rating_Wcm2 = 30.0` and
`peak_within_nextel_rating = true` for all three.

---

## 1. Reference (`00_reference/tps_step2200_summary.json`) — every numeric key

Non-numeric keys for completeness: `snapshot = "surf_2200.vtu"`;
`provenance.tree = "00_reference"`, `role = "validation reference"`, `verdict = <string>`;
`surface_energy_balance.sigma_source = "recovered from Ada Radiative_Eq_Temp_C identity"`;
`caveats = [<2 strings>]`.

| key (full path) | value |
|---|---|
| `provenance.altitude_km_used` | 52.06921 |
| `provenance.velocity_ms_used` | 3101.079 |
| `provenance.tree_step2200_alt_km` | 52.06921 |
| `provenance.tree_step2200_vel_ms` | 3101.079 |
| `provenance.condition_matches_tree` | true (boolean) |
| `elements` | 3648 |
| `snapshot_shape.axial_segments` | 76 |
| `snapshot_shape.n_theta` | 48 |
| `snapshot_shape.points_per_revolution` | 48 |
| `q_sg_Wm2` | 193154.21875 |
| `q_peak_Wm2` | 193154.21875 |
| `q_peak_Wcm2` | 19.315421875 |
| `nextel_bf20_rating_Wcm2` | 30.0 |
| `peak_within_nextel_rating` | true (boolean) |
| `t_surface_K.min` | 299.9999694824219 |
| `t_surface_K.max` | 1430.2493896484375 |
| `t_surface_K.mean` | 801.3540110337107 |
| `t_back_K.min` | 300.0 |
| `t_back_K.max` | 300.0 |
| `t_back_K.mean` | 300.0 |
| `elements_at_zero_flux` | 912 |
| `elements_with_negative_raw_flux` | 288 |
| `elements_t_surface_over_struct_limit` | 2064 |
| `elements_t_back_over_struct_limit` | 0 |
| `struct_limit_K` | 523.15 |
| `peak_element.element` | 144 |
| `peak_element.q_sg_Wm2` | 193154.21875 |
| `peak_element.t_surface_K` | 1430.248779296875 |
| `peak_element.t_back_K` | 300.0 |
| `layup.ply_thickness_m[1..5]` | 0.000506, 0.000506, 0.003047, 0.003047, 2.5e-05 |
| `layup.ply_thermal_k[1..5]` | 1.5, 1.5, 0.02, 0.02, 0.12 |
| `layup.total_thickness_m` | 0.007130999999999999 |
| `layup.emissivity` | 0.8 |
| `layup.struct_limit_K` | 523.15 |
| `surface_energy_balance.sigma_Wm2K4` | 5.670374515803611e-08 |
| `surface_energy_balance.sigma_codata_Wm2K4` | 5.670374419e-08 |
| `surface_energy_balance.emissivity` | 0.8 |
| `surface_energy_balance.residual_Wm2_abs_max` | 0.0630630943342112 |
| `surface_energy_balance.residual_Wm2_abs_mean` | 0.01036306907382114 |
| `surface_energy_balance.residual_throughput_floor_Wm2` | 1.0 |
| `surface_energy_balance.residual_rel_max` | 0.00017780621976411562 |
| `surface_energy_balance.radiative_population_floor_Wm2` | 1.0 |
| `surface_energy_balance.radiative_elements_used` | 2971 |
| `surface_energy_balance.mean_radiative_fraction` | 0.8660431959765557 |
| `surface_energy_balance.max_radiative_fraction` | 0.9808512294768365 |
| `surface_energy_balance.mean_lateral_Wm2` | -9.847345371206256e-10 |
| `surface_energy_balance.min_lateral_Wm2` | -6.301932138056332 |
| `surface_energy_balance.max_lateral_Wm2` | 6.902449924996648 |
| `surface_energy_balance.elements_losing_to_neighbours` | 1632 |
| `surface_energy_balance.elements_gaining_from_neighbours` | 2016 |

## 2. Pass-1 (`Pass1/tps_step2200_summary.json`) — every numeric key

Non-numeric keys: `snapshot = "surf_2200.vtu"`; `provenance.tree = "unnamed"`,
`role = "not stated by the caller"`, `verdict = <string>`; `sigma_source` as above;
`caveats = [<2 strings>]`. Note `tree_step2200_alt_km = null`, `tree_step2200_vel_ms = null`,
`condition_matches_tree = null` (non-numeric nulls — recorded, not asserted).

| key (full path) | value |
|---|---|
| `provenance.altitude_km_used` | 52.06921 |
| `provenance.velocity_ms_used` | 3101.079 |
| `provenance.tree_step2200_alt_km` | null |
| `provenance.tree_step2200_vel_ms` | null |
| `provenance.condition_matches_tree` | null |
| `elements` | 3648 |
| `snapshot_shape.axial_segments` | 76 |
| `snapshot_shape.n_theta` | 48 |
| `snapshot_shape.points_per_revolution` | 48 |
| `q_sg_Wm2` | 193154.21875 |
| `q_peak_Wm2` | 193154.21875 |
| `q_peak_Wcm2` | 19.315421875 |
| `nextel_bf20_rating_Wcm2` | 30.0 |
| `peak_within_nextel_rating` | true (boolean) |
| `t_surface_K.min` | 299.9999694824219 |
| `t_surface_K.max` | 1430.2493896484375 |
| `t_surface_K.mean` | 798.3072751697741 |
| `t_back_K.min` | 300.0 |
| `t_back_K.max` | 300.0 |
| `t_back_K.mean` | 300.0 |
| `elements_at_zero_flux` | 864 |
| `elements_with_negative_raw_flux` | 96 |
| `elements_t_surface_over_struct_limit` | 2208 |
| `elements_t_back_over_struct_limit` | 0 |
| `struct_limit_K` | 523.15 |
| `peak_element.element` | 48 |
| `peak_element.q_sg_Wm2` | 193154.21875 |
| `peak_element.t_surface_K` | 1430.249267578125 |
| `peak_element.t_back_K` | 300.0 |
| `layup.ply_thickness_m[1..5]` | 0.000506, 0.000506, 0.003047, 0.003047, 2.5e-05 |
| `layup.ply_thermal_k[1..5]` | 1.5, 1.5, 0.02, 0.02, 0.12 |
| `layup.total_thickness_m` | 0.007130999999999999 |
| `layup.emissivity` | 0.8 |
| `layup.struct_limit_K` | 523.15 |
| `surface_energy_balance.sigma_Wm2K4` | 5.670374515803611e-08 |
| `surface_energy_balance.sigma_codata_Wm2K4` | 5.670374419e-08 |
| `surface_energy_balance.emissivity` | 0.8 |
| `surface_energy_balance.residual_Wm2_abs_max` | 0.06407269518240355 |
| `surface_energy_balance.residual_Wm2_abs_mean` | 0.009698042947268691 |
| `surface_energy_balance.residual_throughput_floor_Wm2` | 1.0 |
| `surface_energy_balance.residual_rel_max` | 0.00019384719908516906 |
| `surface_energy_balance.radiative_population_floor_Wm2` | 1.0 |
| `surface_energy_balance.radiative_elements_used` | 3256 |
| `surface_energy_balance.mean_radiative_fraction` | 0.8527398697442381 |
| `surface_energy_balance.max_radiative_fraction` | 0.9808512294768365 |
| `surface_energy_balance.mean_lateral_Wm2` | 9.757465922597875e-10 |
| `surface_energy_balance.min_lateral_Wm2` | -19.867467920310823 |
| `surface_energy_balance.max_lateral_Wm2` | 19.65302407913151 |
| `surface_energy_balance.elements_losing_to_neighbours` | 1728 |
| `surface_energy_balance.elements_gaining_from_neighbours` | 1920 |

## 3. Pass-2 (`Pass2/tps_step2200_summary.json`) — every numeric key

Non-numeric keys: `snapshot = "surf_2200.vtu"`; `provenance.tree = "unnamed"`,
`role = "not stated by the caller"`, `verdict = <string>`; `sigma_source` as above;
`caveats = [<2 strings>]`. `tree_step2200_alt_km/vel_ms/condition_matches_tree` are null.

| key (full path) | value |
|---|---|
| `provenance.altitude_km_used` | 52.06921 |
| `provenance.velocity_ms_used` | 3101.079 |
| `provenance.tree_step2200_alt_km` | null |
| `provenance.tree_step2200_vel_ms` | null |
| `provenance.condition_matches_tree` | null |
| `elements` | 3648 |
| `snapshot_shape.axial_segments` | 76 |
| `snapshot_shape.n_theta` | 48 |
| `snapshot_shape.points_per_revolution` | 48 |
| `q_sg_Wm2` | 193154.21875 |
| `q_peak_Wm2` | 193154.21875 |
| `q_peak_Wcm2` | 19.315421875 |
| `nextel_bf20_rating_Wcm2` | 30.0 |
| `peak_within_nextel_rating` | true (boolean) |
| `t_surface_K.min` | 299.9999694824219 |
| `t_surface_K.max` | 1430.2489013671875 |
| `t_surface_K.mean` | 830.2342767297176 |
| `t_back_K.min` | 300.0 |
| `t_back_K.max` | 300.0 |
| `t_back_K.mean` | 300.0 |
| `elements_at_zero_flux` | 864 |
| `elements_with_negative_raw_flux` | 192 |
| `elements_t_surface_over_struct_limit` | 2208 |
| `elements_t_back_over_struct_limit` | 0 |
| `struct_limit_K` | 523.15 |
| `peak_element.element` | 2208 |
| `peak_element.q_sg_Wm2` | 193154.21875 |
| `peak_element.t_surface_K` | 1430.232177734375 |
| `peak_element.t_back_K` | 300.0 |
| `layup.ply_thickness_m[1..5]` | 0.000506, 0.000506, 0.003047, 0.003047, 2.5e-05 |
| `layup.ply_thermal_k[1..5]` | 1.5, 1.5, 0.02, 0.02, 0.12 |
| `layup.total_thickness_m` | 0.007130999999999999 |
| `layup.emissivity` | 0.8 |
| `layup.struct_limit_K` | 523.15 |
| `surface_energy_balance.sigma_Wm2K4` | 5.670374515803611e-08 |
| `surface_energy_balance.sigma_codata_Wm2K4` | 5.670374419e-08 |
| `surface_energy_balance.emissivity` | 0.8 |
| `surface_energy_balance.residual_Wm2_abs_max` | 0.06177975298487581 |
| `surface_energy_balance.residual_Wm2_abs_mean` | 0.010413162437617805 |
| `surface_energy_balance.residual_throughput_floor_Wm2` | 1.0 |
| `surface_energy_balance.residual_rel_max` | 0.00011378696628791055 |
| `surface_energy_balance.radiative_population_floor_Wm2` | 1.0 |
| `surface_energy_balance.radiative_elements_used` | 3113 |
| `surface_energy_balance.mean_radiative_fraction` | 0.8768913198107524 |
| `surface_energy_balance.max_radiative_fraction` | 0.9808512118926518 |
| `surface_energy_balance.mean_lateral_Wm2` | 3.2499716566815305e-09 |
| `surface_energy_balance.min_lateral_Wm2` | -11.663045393871574 |
| `surface_energy_balance.max_lateral_Wm2` | 11.071968390529797 |
| `surface_energy_balance.elements_losing_to_neighbours` | 1680 |
| `surface_energy_balance.elements_gaining_from_neighbours` | 1968 |

---

## 4. CSV-recomputed quantities (from `tps_step2200_elements.csv`)

All three files have 3648 data rows (one per surface element; matches `summary.elements`).
Columns used: `element`, `ke_raw_Wm2`, `q_sg_Wm2`, `t_surface_K`, `q_cond_Wm2`,
`q_rad_Wm2`, `q_conv_Wm2`, `balance_residual_Wm2`.

### 4.1 Element statistics

| recomputed quantity | Reference | Pass-1 | Pass-2 |
|---|---|---|---|
| rows in `elements.csv` | 3648 | 3648 | 3648 |
| mean T_s (K) — recomputed | 801.3540110337107 | 798.3072751697741 | 830.2342767297176 |
| min T_s (K) — recomputed | 299.9999694824219 | 299.9999694824219 | 299.9999694824219 |
| max T_s (K) — recomputed | 1430.2493896484375 | 1430.2493896484375 | 1430.2489013671875 |
| **peak T_s: element id (argmax over `t_surface_K`)** | **element 168** | **element 52** | **element 2232** |
| **peak T_s value (K)** | **1430.2493896484375** | **1430.2493896484375** | **1430.2489013671875** |
| *summary `peak_element` (argmax over q_sg instead)* | element 144, T_s 1430.248779296875 K | element 48, T_s 1430.249267578125 K | element 2208, T_s 1430.232177734375 K |
| argmax `q_sg_Wm2`: element / value | element 144 / 193154.21875 | element 48 / 193154.21875 | element 2208 / 193154.21875 |
| count T_s > 523.15 K | 2064 | 2208 | 2208 |
| count q_sg == 0 W/m^2 (floored) | 912 | 864 | 864 |
| count ke_raw < 0 (negative raw DSMC flux) | 288 | 96 | 192 |
| median q_cond (W/m^2) | 2097.56096834141 | 1542.36670535296 | 2130.76406298192 |
| mean q_cond (W/m^2) | 1640.64758521813 | 1630.67734517226 | 1735.15632980145 |
| median q_rad (W/m^2) | 35243.0723629015 | 15700.1888572228 | 36774.5386519305 |
| mean q_rad (W/m^2) | 53851.407523778 | 52726.6323437129 | 57084.4401857117 |
| mean abs(`balance_residual_Wm2`) | 0.0103630690738211 | 0.00969804294726869 | 0.0104131624376178 |
| max abs(`balance_residual_Wm2`) | 0.0630630943342112 | 0.06407269518240355 | 0.0617797529848758 |

Every recomputed value in this table equals its summary.json counterpart exactly:
mean/min/max T_s, over-limit counts (2064/2208/2208), zero-flux counts (912/864/864),
negative-raw counts (288/96/192), residual mean/max.

**Peak-element caveat for prose/figures:** the summary `peak_element` is the element
carrying the maximum hot-wall flux q_sg (= q_peak), which is **not** the same element as
the maximum T_s (their T_s values differ by a few hundredths of a kelvin). Use
"element 168 / 52 / 2232" when writing about peak surface temperature, and
"element 144 / 48 / 2208" when writing about the peak-flux element. Do not mix them.

### 4.2 Re-radiation share (definition and recomputation)

The solver defines the share as `q_rad / (q_cond + q_rad)`, averaged over only those
elements whose throughput `(q_cond + q_rad) > 1.0 W/m^2` (`radiative_population_floor_Wm2`).
Source: `run_tps_conduction_step2200.py` lines ~1374-1409. Recomputing from the CSVs
with exactly that definition reproduces `radiative_elements_used` and
`mean_radiative_fraction` **bit-for-bit** in all three dirs:

| recomputed | Reference | Pass-1 | Pass-2 |
|---|---|---|---|
| elements in radiative population | 2971 | 3256 | 3113 |
| mean re-rad share (fraction) | 0.866043195976556 | 0.852739869744238 | 0.876891319810752 |
| mean re-rad share (%) | 86.604320 % | 85.273987 % | 87.689132 % |
| max re-rad share (fraction) | 0.980851229476836 | 0.980851229476836 | 0.980851211892652 |

Do **not** substitute the mean of `q_rad/q_conv` taken over all elements with
`q_conv > 0` (that gives 0.889776 / 0.896466 / 0.909786) — it is a different
quantity and does not match the summary. The "re-rad share" for prose/deltas is the
in-table value.

### 4.3 Per-ply median heat flux, plies 1..5 (from `tps_step2200_layers.csv`)

The layers export carries `temp_K` at the **top** of each ply (depth_m), plus
`ply_thickness_m` and `ply_k_WmK`. Per-ply flux is Fourier's law across each ply:
`q_ply = k_ply * (T_top_ply - T_bottom_ply) / thickness_ply`, with
`T_bottom_ply = temp_K` of ply p+1 for ply 1..4 and `T_back = 300 K` (the pinned
cold face) for ply 5. Median taken over all 3648 elements, per ply.
Cross-check: this equals the median `q_cond_Wm2` from `elements.csv` to CSV rounding
(temp_K stored to 5 decimals), as expected for a steady 1-D series resistance.

| ply | Reference median q (W/m^2) | Pass-1 median q (W/m^2) | Pass-2 median q (W/m^2) |
|---|---|---|---|
| ply 1 (Nicalon SiC) | 2097.560277 | 1542.366107 | 2130.763340 |
| ply 2 (Nicalon SiC) | 2097.560277 | 1542.366107 | 2130.764822 |
| ply 3 (Pyrogel 3350) | 2097.560968 | 1542.366705 | 2130.764063 |
| ply 4 (Pyrogel 3350) | 2097.560971 | 1542.366705 | 2130.764063 |
| ply 5 (thin outer layer) | 2097.559200 | 1542.367200 | 2130.763200 |
| cross-check: median `q_cond_Wm2` (elements.csv) | 2097.56096834141 | 1542.36670535296 | 2130.76406298192 |

Interpretation: flux is essentially constant across all five plies (spread < 0.002
W/m^2, i.e. CSV rounding), confirming the series-resistance physics — the through-
thickness conduction flux is the same in every ply of a given element. The between-
design spread is real: Pass-1 moves ~1542 W/m^2 median through the stack versus
~2098 W/m^2 reference and ~2131 W/m^2 Pass-2.

### 4.4 Note on `tps_step2200_profiles.csv`

Columns `element, sample, depth_m, temp_K` (multiple depth samples per element);
it is the source for the through-thickness profile panel. No additional scalar
statistics were requested from it; its surface sample (`sample = 0`, `depth_m = 0`)
agrees with the `layers.csv` ply-1 `temp_K`, and its last sample agrees with the
pinned back-face temperature.

---

## 5. Deltas: Pass-1 minus Reference and Pass-2 minus Reference

Computed from the summary.json values (which the CSV recomputation reproduces).

| quantity | Reference | Pass-1 | Pass-1 − Ref | Pass-2 | Pass-2 − Ref |
|---|---|---|---|---|---|
| mean T_s (K) | 801.3540110337107 | 798.3072751697741 | **−3.04673586393653 K** | 830.2342767297176 | **+28.880265696007 K** |
| max T_s (K) | 1430.2493896484375 | 1430.2493896484375 | 0 K | 1430.2489013671875 | −0.00048828125 K |
| re-rad share (%) | 86.604320 | 85.273987 | **−1.330333 pp** | 87.689132 | **+1.084812 pp** |
| elements T_s > 523.15 K (of 3648) | 2064 | 2208 | **+144** | 2208 | **+144** |
| q_SG / q_peak (W/m^2) | 193154.21875 | 193154.21875 | 0 (identical) | 193154.21875 | 0 (identical) |

Headline comparison (which is hotter, and by how many K):

- **Pass-2 is the hottest** design: mean T_s = 830.234 K, i.e. **28.88 K hotter than
  the reference** (801.354 K) and **31.93 K hotter than Pass-1** (798.307 K; exact
  Pass-2 − Pass-1 = 31.9270015599435 K). Pass-2 also has the highest re-rad share
  (87.69%) and, with Pass-1, the highest over-limit count (2208/3648).
- **Pass-1 is slightly cooler than the reference**: mean T_s = 798.307 K, i.e.
  **3.05 K below** reference. It has the lowest re-rad share (85.27%) despite
  sharing Pass-2's over-limit count (2208/3648).
- Both GA designs put 144 more elements over the 523.15 K structure limit than the
  reference (2208 vs 2064).
- Max T_s is effectively pinned at ~1430.249 K in all three (differences ≤ 0.0005 K);
  the design-to-design difference is in the *mean* surface temperature, not the peak.
- q_SG is identical across all three by construction (canonical condition); see §0.

### 5.1 Corrections to the context bundle's approximate numbers

- Bundle line 19 says reference mean T_s "801.350 ... (verify)". Verified value is
  **801.3540110337107 K** (≈ 801.35 K). Use 801.35 K in prose, not 801.350 K.
- Bundle line 22 says "Elements q_i==0: 864; over 523.15 K: 2208/3648 (both GA
  designs)". Correct for Pass-1/Pass-2 only; **reference is 912 zero-flux and 2064
  over-limit**.
- Bundle line 19's "1430.249 K" max is correct for reference and Pass-1
  (1430.2493896484375 K); Pass-2 is 1430.2489013671875 K (≈ 1430.249 K).
- Bundle line 21's re-rad shares (Pass-1 85.27%, Pass-2 87.69%) are confirmed;
  reference is 86.60% — the bundle left reference blank ("read CSV"), so record it here.

---

## 6. Source-key index (traceability for the audit)

- All summary scalars: `stellarorion_program_proc/results/tps_conduction/<dir>/tps_step2200_summary.json`.
- Element-level recomputations: `.../<dir>/tps_step2200_elements.csv` (columns listed in §4).
- Per-ply flux recomputation: `.../<dir>/tps_step2200_layers.csv` (`temp_K`, `ply`,
  `ply_thickness_m`, `ply_k_WmK`) plus `t_back_K = 300 K` from the summary.
- Re-rad share definition: `stellarorion_program_proc/scripts/run_tps_conduction_step2200.py`
  (`surface_energy_balance` block, ~lines 1370-1409).
- Provenance of Pass-1/Pass-2 trees: `stellarorion_program_proc/results/goal_progress/BUNDLE_LEGACY_FIGURES.md`
  (lines 10-15, 34) and the on-disk trees `results/seeded_ga_campaign/elite1_seed42/`
  and `results/seeded_ga_iteration2/dsmc_validation/`.
- Parse/compute interpreter: `stellarorion_program_proc/venv_validation/bin/python3` (Python 3.12, stdlib `csv`/`json`/`statistics`).
