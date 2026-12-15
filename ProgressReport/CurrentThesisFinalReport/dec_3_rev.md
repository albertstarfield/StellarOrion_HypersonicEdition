# dec_3_rev, Payload-from-nose-arc integration checklist (December 3, 2026)

**Status: WORKING CHECKLIST — do not treat as done until every box is ticked with a concrete file:line handle.**

## Context / verification target

The IRVE-3 payload is a rigid centerbody positioned by the **nose arc**, not by the
two-dimensional aft face. The nose sphere centre is `(R_N, 0)` on the axis, so a
point on the cap satisfies `(x - R_N)^2 + r^2 = R_N^2`, i.e. `R_N = (x^2 + r^2)/(2x)`.
The payload's circumscribing circle is concentric with that sphere and offset
inward by the standoff:

```
r_pay = 0.275 m,  h_pay = 1.7 m,  s = 0.15 m
R_N,payload = sqrt(r_pay^2 + (h_pay/2)^2) + s = 1.0434 m
```

Fitted from the validated surface profiles: reference `R_N ~ 0.55 m` (does not
enclose the payload), optimized elite seed 42 `R_N ~ 1.07 m` (does enclose it).

## Acceptance criteria

1. The payload geometry is stated once and consistently in model + parameters.
2. It is represented in the mesh/figure without being meshed as gas.
3. It participates in the optimization and in the penalty.
4. The deceleration (g-force) calculation is audited end-to-end against the
   artifacts and the stated limit.
5. All LaTeX edits survive a full rebuild and `report_warnings.py` CLEAN.

## Conventions

- No commit / push; keep every caveat and label; no PINN in rendered text.
- Absolute paths; figure scripts only with `.../stellarorion_program_proc/venv_validation/bin/python3`.
- Image `read` can serve a stale cache — verify figures programmatically.
- Rebuild: `pdflatex x3 → bibtex → pdflatex x4` on `main.tex`, then `report_warnings.py` CLEAN.
- Tick rule: a box becomes `[x]` only when the change is present in the file and
  a rebuild is CLEAN; append a concrete `file:line` handle as evidence.

---

## A. Mesh / figure representation

- [x] MESH-01 — Payload is a schematic, **not meshed** as gas in either DSMC grid; the
  cyan hatched body is an overlay only, and no payload temperature is claimed.
  <!-- evidence: chapter_04_results.tex fig:thermal_contour_comparison caption; figures/make_thermal_comparison.py FancyBboxPatch "payload (from nose arc, not meshed)" -->
- [x] MESH-02 — Nose arc fitted from the actual surface profile (`R_N=(x^2+r^2)/(2x)`):
  reference `R_N=0.5497 m`, optimized `R_N=1.0661 m`.
  <!-- evidence: figures/make_thermal_comparison.py _nose_radius(); venv run output -->
- [x] MESH-03 — Panel framing spends vertical space on shield + payload: near-square
  tall panels, `xlim(-0.3,3.0)`, `ylim(0,2.4)`, no in-panel text/legend.
  <!-- evidence: figures/make_thermal_comparison.py set_size_inches/set_xlim/set_ylim; PNG sha256 41b9830a... -->

## B. Model definition

- [x] MODEL-01 — Payload geometry defined once from the arc: concentric
  circumscribing circle + standoff, `R_N,payload = 1.0434 m`.
  <!-- evidence: chapter_02_literature_review.tex:1249; chapter_03_methodology.tex:426,467-469 -->
- [x] MODEL-02 — No "fits arc / arc too small" verdict; the arc is part of the body
  outline, not a separate object.
  <!-- evidence: chapter_04_results.tex:471-474 (AccSupp + caption), figures/make_thermal_comparison.py (no ax.text) -->
- [x] MODEL-03 — Nose-radius mapping `R_n = kappa X_1` (kappa = 0.3667) ties the
  payload-driven growth of `X_1` to the heating correlation.
  <!-- evidence: chapter_02_literature_review.tex eq:nose_ratio; chapter_03_methodology.tex:478 -->

## C. Parameters

- [x] PARAM-01 — `r_pay = 0.275 m`, `h_pay = 1.7 m`, `s = 0.15 m`, `R_N,payload = 1.0434 m`
  tabulated where the constants are read, not buried in prose.
  <!-- evidence: chapter_03_methodology.tex tab:design_constraints:426, tab:cost_configuration:467-469 -->
- [x] PARAM-02 — The 500 mm IRVE-3 payload-adapter radius (`R_pay = 0.500 m`, used in
  `R_N = R_pay/sin(theta_c)`) and the 0.275 m cavity radius are distinct quantities;
  do not conflate.
  <!-- evidence: figures/make_hiad_sensitivity.py R_PAY_M=0.500; chapter_03_methodology.tex:467 (r_pay=0.275) -->
- [x] PARAM-03 — Design-box bounds satisfy the payload fit: `X_1 >= R_N,payload = 1.0434 m`,
  and the elite `X_1 = 3.0 m` is well inside.
  <!-- evidence: chapter_03_methodology.tex tab:design_constraints:426; chapter_04_results.tex tab:ga_ten_seed_fr -->

## D. Optimization

- [x] OPT-01 — Payload fit enters the search through the penalty term of the analytic
  cost; no solver call in the loop.
  <!-- evidence: chapter_03_methodology.tex eq:cost_configuration_penalty:490; chapter_02_literature_review.tex eq:penalty -->
- [x] OPT-02 — Selected design (seed 42, `x=[3.0,0.050,40.0]`, `J=4.9614`) grew the
  nose to `R_N ~ 1.07 m`, above the `1.0434 m` requirement.
  <!-- evidence: chapter_04_results.tex tab:ga_ten_seed_fr; venv R_N fit 1.0661 m -->
- [x] OPT-03 — Deceleration is computed and screened beside `J`, deliberately not
  priced; selected design and DSMC reference inside the 25 g limit.
  <!-- evidence: chapter_03_methodology.tex tab:deceleration_reference:496-508, connector:514 -->

## E. Penalty

- [x] PEN-01 — Payload term present in both penalty statements:
  `Phi = max(0,R_max-3)^2 + max(0,1-X_1)^2 + max(0,1.0434-X_1)^2`.
  <!-- evidence: chapter_02_literature_review.tex eq:penalty; chapter_03_methodology.tex eq:cost_configuration_penalty:490 -->
- [x] PEN-02 — Combined objective consistent with the substituted weights
  (`W_HL=1`, `W_q=0.5`, `W_beta=0.5`, `W_Cd=30`, `Lambda_pen=100`).
  <!-- evidence: chapter_03_methodology.tex eq:cost_configuration:486-488 -->
- [x] PEN-03 — Soft quadratic penalties (not hard filters) so the population can
  traverse infeasible space.
  <!-- evidence: chapter_03_methodology.tex:412, structural-envelope paragraph -->

---

## F. G-force / deceleration calculation audit (elaborated steps)

**Why:** the reported peak deceleration is a flight-relevant safety number. Audit
the definition, the numbers, and the caveats against the raw artifacts — never
conflate distinct runs or mistake a trajectory point for a flight peak.

- [x] G-01 — **Definition.** Confirm `n = F_drag/(m g_0)` with `g_0 = 9.81 m/s^2`
  and the equivalent closed form `n(x) = q_bar Cd(x) A(x)/(m g_0)`.
  <!-- evidence: chapter_02_literature_review.tex:475-483 eq:gload; chapter_03_methodology.tex tab:deceleration_reference:496 -->
  *Step:* read eq:gload and the table Function row; check `g_0` and the `q_bar*Cd*A` product.

- [x] G-02 — **Reference value.** Confirm the DSMC reference peak `22.72 g` in the
  thesis against the artifact.
  <!-- evidence: chapter_03_methodology.tex:498; results/00_reference/validation_timeseries.csv step100 g_load=22.719528 -->
  *Step:* `grep g_load` the step-100 row; compare `drag_sum_N/(g_load*9.81)` => implied `m ~ 281 kg`.

- [x] G-03 — **Flight reference.** Confirm IRVE-3 flight peak `19.7 g`.
  <!-- evidence: chapter_03_methodology.tex:499; chapter_04_results.tex:264; results/validation_optimized/validation_pipeline_output/unified_comparison_data.json peak_g_load=19.7 -->
  *Step:* match the JSON flight field to the table row and the validation table.

- [x] G-04 — **Percentage check.** Recompute `SO vs flight = (22.72-19.7)/19.7 = +15.3%`.
  <!-- evidence: chapter_04_results.tex:264,311 (SO +15.3%); arithmetic = 15.33% -->
  *Step:* recompute by hand; confirm sign and that it is reported as outside the ±10% band.

- [x] G-05 — **Peak-location caveat.** The `22.72 g` peak is a single trajectory
  point at step ~100, not the flight peak, and load is low while deceleration is
  high; this caveat is present.
  <!-- evidence: chapter_04_results.tex:311,320; results/00_reference/validation_timeseries.csv step100 -->
  *Step:* confirm the text states "one trajectory point, maximum at step~100, not the flight peak".

- [x] G-06 — **Distinct artifacts.** The optimized-elite artifact reports
  `peak_g_load = 23.14-23.37 g`, and the scalloped/smooth artifacts `16.83 g`;
  these are NOT the `22.72 g` reference value and must not be conflated. All
  remain inside the 25 g limit.
  <!-- evidence: results/validation_optimized/validation_pipeline_output/unified_comparison_table.csv:5; results/validation_smooth/validation_timeseries.csv step100; results/validation_scalloped/.../unified_comparison_table.md:75 -->
  *Step:* list each artifact's value, state its run condition, verify each `< 25 g`.

- [x] G-07 — **Limit and pricing.** Limit `n <= 25 g` is screened after scoring and
  deliberately not folded into `J` (with `Lambda_pen=100` it would swamp the
  physical terms).
  <!-- evidence: chapter_03_methodology.tex:419 tab:design_constraints, :496-514 -->

- [x] G-08 — **Build gate.** All LaTeX edits survive full rebuild and CLEAN gate.
  <!-- evidence: main.tex rebuild 7/7, report_warnings.py VERDICT CLEAN, HARD_ERRORS=0 -->

### Audit verdict

The g-force chain is internally consistent: definition, flight reference, reference
peak, and +15.3% all match the artifacts; the single-point/peak-location caveat and
the "not in J" decision are documented. One caution recorded in G-06: the optimized
and scalloped artifacts carry different peak g-loads and are separate evidence, not
replacements for the reference value.
