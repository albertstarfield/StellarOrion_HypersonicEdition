# TODO — 2nd Pass Simulation

*(don't give up, and do fix all the issue)*

## USER CORRECTION: Optimization is top priority — not convergence

- [x] **Correction recorded:** user says we are mistakenly redoing validation; **optimization** is top priority. Also corrects earlier misinterpretation: what user meant isn't just the status quo; **follow this instruction over convergence checks**.
- [x] **Stopped** active `4400` grid-convergence run `payload_clean_4400_20261209_c6_grid065`; **not completing convergence**. Cleared only the just-started run + `main.lock`. **Saved completed outputs preserved**; nothing committed/pushed.
- [x] **Pass-2 optimization re-run + verified reproducibility** (analytic only; no SPARTA): `src/python/iteration2_prandtl_meyer.py`, `population=50`, `generations=200`, `pm_weight=100`, `mach_inf=10.24266187`, `--out results/seeded_ga_iteration2/campaign_iter2_recheck.json`. Output `campaign_iter2_recheck` reproduces original `campaign_iter2.json`:
  - `selected.seed=42`, `x=[5.0, 0.05, 40.0]`, `cost=J=41.045639`.
  - components `heat_load_ratio=.991037`, `flux_ratio=.841960`, `beta_dev=.146962`, `cd_ratio=.916899`, `penalty=38.1271`, `heat_load_jcm2=164.2307`, `cd_deficit=.047768`.
  - Prandtl–Meyer `ν=56.5728°`, `M2=1.65796`, `shoulder_length_m=5.95877`, `reattach_radius_m=.423578`, `recirculation_penalty=0`.
  - All `10` winners in original `campaign_iter2.json` converge to same `x`, `cost`, components; seeds `42-51`.
- [x] **Pass-2 optimization outputs verified**: `campaign_iter2.json`, `campaign_iter2_recheck.json`, `HIAD_payload_meshed_10m_v1.surf`, `validation_result.json`; design `X1 body_radius`, `X2 toroid_minor`, `X3 half_cone`; box `X1 5..7`, `X2 .05..0.5`, `X3 40..80`; Pass1 preserved.
- [x] **Rendered Pass-2 Prandtl–Meyer optimization in Chapter 4, first under `Optimization Results`.** `chapter_04_results.tex` `sec:pass2_prandtl_meyer`; canonical `X=[5,.05,40°]`, `J=41.045639`, `Q=164.2307`, `Q/Qtarget=.991037`, `Penalty=38.127102`, `Penalty/J=92.89%`, `Pen_R=.381271`, `Pen_N=Pen_P=0`, `Rmax=3.617471`, `Rmax_limit=3`, `R_N=1.8333`, `D=10`, `C_PM=0`, `ν_total=56.572812°`, `M2=1.657964`, `reattach=.423578`, `R_pay=.275`, `w_PM=100`, `mr7` conditional `X=[7,.05,42.6395004°]`,`J=1.4467468`,`Penalty=0`,`Q=138.8003`, separate `max_radius_limit=7`, not canonical; `pm0`, `pm100`, `mr7`, `Penalty` not PM; screening not DSMC/trajectory/full-reentry/convergence; `X1` naming conflict + no raw DSMC verdict. Figure `figures/pass2_prandtl_meyer_optimization.png`, reproducible `figures/make_pass2_prandtl_meyer.py`, `J/cm$^2$`. Rebuilt **7/7**, `report_warnings` **VERDICT CLEAN**, PINN `0`.
- [x] **Optimization diagnostic: what actually dominates J.**
  - Baseline `X=[5.0,0.05,40.0]`, base `total=41.0918045`, **`Penalty=38.1271019`**, `Penalty share=92.785%`; `heat_load_ratio=.99104`, `flux_ratio=.84196`, `beta_dev=.23929`, `cd_deficit=.04777`, `PM=0`.
  - `Penalty=Λ_pen*(Pen_R+Pen_N+Pen_P)`, `Λ_pen=100`; `Pen_R=max(0,R_max-Max_Radius_Limit)²`, `Max_Radius_Limit=3.0`; `Pen_N=max(0,1-X1)²`, `Pen_P=max(0,Payload_Nose_Radius_Min-X1)²`, `Payload_Nose_Radius_Min~1.0434`. **Envelope penalty, not PM, is bottleneck.** `recirculation_penalty=0`, `pm_weight=100`, `M2`, `ν`, etc.
  - `full Pass2` reproduces `X1=5`,`X3=40`. **Counterfactual scan `X1=5..7`,`X2=.05...5`,`X3=40..80`, `X1=5` lower boundary in full.** Removing `Penalty` only shifts `X1=7`, `X3=44`, `X2=.05`; removing `Penalty` + PM same. *Counterfactual only, not actual objective run.*
  - **`pm_weight=0` re-run verified**: `campaign_iter2_recheck_pm0.json`, same `X`, `J=41.045639`; **can't relieve `Penalty`.** `pm_weight=100` reproducibility verified.
- [x] **Real Pass-2 inconsistency found + explicitly authorized Pass-2-only objective change applied.**
  - Original finding: `iteration2_prandtl_meyer` says enlarged body-radius `5–7 m` + PM, but base retains Pass-1 `Max_Radius_Limit=3`, `Nose_Radius_Limit=1`, `Payload_Nose_Radius_Min`, `R_max`, penalties.
  - **Code changed `iteration2_prandtl_meyer.py` only**; verified Pass1 `stellarorion_optimization.adb/.ads`, `seeded_ga_campaign.py`, verified Ada/SPARK core **unchanged**. Added optional `max_radius_limit`, `nose_radius_limit`, `payload_nose_radius_min`, `lambda_pen`, CLI `--max-radius-limit`, `--nose-radius-limit`, `--payload-nose-radius-min`, `--lambda-pen`. **Defaults reproduce original outputs exactly** (`X`, `J`, `components`, `recirculation`, `components.total`); `_max_radius`, `_cost_components`, rebuild `Pen_R`, `Pen_N`, `Pen_P`, `Penalty`, `total`. `Payload_Nose_Radius_Min=sqrt(.275²+(.85)²)+.15`.
  - Re-run `population=50`, `generations=200`, `pm_weight=100`, `mach_inf=10.24266187`, **`max_radius_limit=7`**, others default; output `results/seeded_ga_iteration2/campaign_iter2_recheck_mr7.json`:
    - `X=[7.0, .05, 42.6395004]`; `J=1.4467468`; `Penalty=0`; `heat_load_ratio=.83758`, `flux_ratio=.71159`, `beta_dev=.50677`, `cd_deficit~7e-8`, `cd_ratio=.96289`, `heat_load_jcm2=138.8003`.
    - `PM recirculation_penalty=0`; `ν=50.6659°`, `M2=1.36644`, `reattach_radius_m=.76735`, `shoulder_length_m=7.6019`.
  - Independent coarse scan `X1 5..7`, `X2 .05..0.5`, `X3 40..80`, `pm_weight=100`, `max_radius_limit=7`, `X1=7`,`X2=.05`,`X3~43`, `J~1.4497`. **Canonical `campaign_iter2.json`, `campaign_iter2_recheck*`, Pass1 artifacts preserved; rendered Pass2 results added in Chapter4; `mr7` is experimental.**
  - Defaults re-run `campaign_iter2_recheck_defaults_after_patch.json`, match original `campaign_iter2_recheck` `X`, `J`, `components`, `recirculation`; pm0/pm100 verified.

- [x] **Rendered correlation inconsistency fixed:** Ch2 GA `Qdot_SG→Qdot_FR`, `Q=Qdot_FR τ`, `Qdot_FR=Fay-Riddell(...)`, appendix refs `eq:sutton_graves→eq:sutton_graves_lit`; separate Sutton-Graves literature preserved. `Qdot` uses `Fay_Riddell` in code. Rebuilt **7/7** + `report_warnings` **CLEAN** + PINN `0`.
- [x] **All em-dash / en-dash characters removed from active thesis.** Source scan `*.tex`, `*.bib`, `IEEEtran.bst`, `figures/*.py`: U+2013 `0`, U+2014 `0`, TeX triple-hyphen `0` in active tex/bib/bst. Replaced Unicode dashes with ASCII hyphen; LaTeX `--` ligatures replaced with single hyphen, CLI flags protected as `\texttt{-{}-flag}`; page ranges now single hyphen; repeated-author dashes in `IEEEtran.bst` replaced with `Ibid.`; `n.dashify` made dash-free. Rendered `main.pdf` `pdftotext` U+2013 `0`, U+2014 `0`; `Fay-Riddell`, `Prandtl-Meyer`, `--correlation`, `--diameter`, page ranges all ASCII. `report_warnings` **VERDICT CLEAN**, PINN `0`, rebuild **7/7**, `main.pdf` `195` pages. Pass-2 result/J(x) section still rendered first.

## Correlation & validation correctness (2nd pass / iteration 2)

- [x] Add `--surf-file` Ada flag end-to-end (project.adb → test_modes → runner), rebuild with `gprbuild`.
- [x] Verify payload-meshed surf is actually consumed (80 surf lines = 76 body + 4 payload).
- [x] Payload-meshed surf v1 watertight (closed 4-line loop inside cavity r∈[0.05,0.35], z∈[0.30,0.60]); 100-step test PASS.
- [x] Fix open-chain watertight failure; fix restart-path bug (`results_reference/` → `Results_Dir`); rebuild.
- [x] Switch validation heat-load path Sutton-Graves → Fay-Riddell to match GA (`--correlation fr`); rebuild rc=0.
- [x] Relabel artifacts honestly: `q` = Fay-Riddell-derived analytic **screening** load, **not** a DSMC integral.
- [x] Reject raw `qDSMC` as verdict (particle-noise dominated; peak far above flight reference).
- [x] Relabel thesis Ch2/Ch3/Ch4/Ch5; add single-point + compute-budget rationale in Ch3.
- [x] Rebuild thesis 7/7; `report_warnings.py` VERDICT CLEAN; no PINN.
- [x] Correct stale artifacts: SG `91.989044` → FR `83.646922`; `1201.6` claim removed; my earlier `1201.6` / `88.486` figures corrected to rebuilt FR value `83.647` / `6.1596`.

## Still to do

- [x] **Docker daemon up** (Colima restarted; `docker ps` OK; `stellarorion/sparta` image present; payload surf verified; **no run launched**).
- [x] **Clean full 2200-step payload-meshed run**: `--surf-file`, payload surf, coarser grid + more cores; fresh results dir; babysit; no external kills. No truncated run counts as evidence. **COMPLETED** `results/seeded_ga_iteration2/payload_clean_20261209`, PID `45735`, `--steps 2200 --grid-factor 0.5 --cores 4 --fnum 3.5e19`, diameter `10.0`, nose `1.833333`, tradius `0.05`, angle `40.0`, scalloped, `HIAD_payload_meshed_10m_v1.surf`, started `2026-12-09 ~22:01 WIB`, DSMC finished `2026-12-09 ~22:35 WIB`. SPARTA reached `2200`; `surf_final.out` `TIMESTEP 2200` `NUMBER OF SURFS 80`; CSV 22 rows; pipeline re-run produced `unified_comparison_data.json`. Step-13 initially failed on incomplete `numpy`/`scikit-learn`, repaired; **no SPARTA re-run**.
- [x] **Read outputs**: `validation_timeseries.csv`, `unified_comparison_data.json`; report payload-meshed `q`, DSMC flux, payload wake heating; check payload patch separation. **Partial/verified:** SPARTA complete 2200 + pipeline outputs produced; results recorded above; **no conclusive payload-wake heating verdict**; payload checks limited to payload ids + printed `f1[3]` + short-test evidence; full-run step100 payload breakdown not saved.
- [x] **Confirm SPARTA consumed** payload lines in `in.hiad` / `HIAD_custom.surf` for **`payload_clean_20261209`**: log `Reading surface file ... 80 lines`; `HIAD_custom.surf` header `81 points / 80 lines`, comment `payload-meshed 10m (internal cavity variant)`; generated in.hiad `read_surf HIAD_custom.surf group hiad_surf`; payload source `results/seeded_ga_iteration2/HIAD_payload_meshed_10m_v1.surf`; injected `results/seeded_ga_iteration2/payload_clean_20261209/HIAD_custom.surf` + cwd `HIAD_custom.surf`; `76 body + 4 payload`.
- [x] **Reconcile first-pass `117.526`**: **verified SG-derived in the historical artifact**. `results/seeded_ga_campaign/elite1_seed42/validation_timeseries.csv`: `heat_load_jcm2 = 117.526489`; check `SG W/cm² = 8.6544`, `SG×13.58 = 117.5265`, `FR×13.58 = 1551.3098`, `FR W/cm² = 114.2349`; **match = SG**. `campaign.json correlation=fr` applies to the analytic GA search, **not** the older CSV heat-load production. FR-derived artifacts require a **fresh run with rebuilt FR-corrected `stellarorion_sparta.adb`**; otherwise mark `117.526` as **historical SG-derived artifact**. Thesis already calls it "correlation-derived screening"; tightening label in TODO, not claiming FR.
- [x] **Final thesis re-audit** after any narrative/number update (no thesis update needed for this run; conditional `4400` + payload results not claimed in rendered thesis): pdflatex ×3 → bibtex → pdflatex ×4 on `main.tex`; `report_warnings.py` → `VERDICT CLEAN`; no PINN.
- [x] **Unresolved scope documented**: no trajectory-integrated DSMC heat load; single-point screening only; 13.58 s effective window flight-calibrated; DSMC peak noisy. Thesis Chapter 3/4 states these limits explicitly; no claim of full-reentry or converged validation.
- [x] **Commit / push** — operator explicitly requested upload; pushed to origin/main (commit ab6fd3f4, LFS 716 MB). Generated restart checkpoints excluded via .gitignore.

## Open review questions (user-added)

- [x] **If validation is not 1:1 but only one point, how do we know the simulation is correct?**
  - Answer: correctness rests on converging independent evidence within a bounded uncertainty, not on identity. Evidence layers:
    1. **Numerical soundness** — 5-level grid-independence series (honestly reported not converged); particle convergence; reproducibility; geometry QA (`Validate_And_Dump`); SPARK/Ada checks; sanity checks.
    2. **Correlation correctness** — Fay–Riddell (plus Sutton–Graves, Detra–Kemp, Chapman, Van Driest sensitivity, `--correlation fr/sg/dkr/chapman/vd`) checked against *published independent* values: Rapisarda (2023) tables; IRVE-3 reconstruction; FR reproduces flight to −3.7% / +0.06%; FR ~13.37 vs published 13.83 (~3.3%); MDAO reference reproduces flight flux/load to −3.7% / +0.06%, inside ±10%.
    3. **Geometry correctness** — ballistic coefficient β +3.0% (27.70 vs 26.9 kg/m²); C_d within ±10%; scalloped OML reproduced.
    4. **Quantitative match at the tested point** — MDAO FR reference; DSMC single-point gaps *explained*, not hidden; LOFTID + other correlations + published flight shown.
  - **Verdict**: can't show absolute truth; can show adequacy within stated uncertainty *for a screening purpose*, with limitations explicit. A single point can't falsify everything, but **any remaining unexplained contradiction would invalidate the claim**. Since a full trajectory isn't simulated, no like-for-like claim is made.
- [x] **If IRVE-3 data is not complete, where did the comparison data come from?**
  - No single source is complete; it's a **composite, documented reference set**:
    - `lau2013irve3`: NASA JSC Tech Report, Lau / Cheatwood et al., *IRVE-3 Post-Flight Aerothermal Reconstruction* (2013); NTRS `ntrs.nasa.gov/citations/20140000147`; number printed `AIP-2013-4012` / `NASA TP-2013-4012`. **Says itself it does not contain every value.**
    - `old2013irve3postflight`: Olds, Beck, Bose, White, Edquist, Hollis, Lindell, Cheatwood, Gsell, Bowden, *IRVE-3 Post-Flight Reconstruction*, AIAA ADS Conf. 2013, paper 2013-1390, DOI `10.2514/6.2013-1390`. **The `ref.bib` note states the `14.36 W/cm²` peak heat flux comes from here, not from Lau.**
    - `rapisarda2023mdao`: C. Rapisarda (2023) TU Delft MSc, *Multidisciplinary Design Analysis and Optimisation of Inflatable Stacked Toroid Decelerators: A Novel Framework Advancing Mars Exploration*; IRVE-3 baseline + independently reconstructed MDAO reference; supplies `qmax 14.361`, `Qmax 195.0577`, `Q=195.1673` (FR), `Q=223.95` (SG), `R²`, `β`, `C_d`; DOI `10.13140/rg.2.2.12880.89604`.
    - Pipeline has two reference groups and picks which to compare: **(F)** NASA/TP flight `13.8 / 188.0 / 19.7`; **(R)** Rapisarda reconstruction `14.361 / 195.0577`; unified output uses `14.361 W/cm²`, `195.0577 J/cm²`, `19.7 g`; code comments list discrepancies (`13.8/188` vs `14.361/195.0577`).
  - **Gaps**: original full telemetry isn't reproduced here; values are post-flight *reconstructions* from published sources, assembled across reports; sensor uncertainty and reconstruction uncertainty are not re-derivable from this repo. What can't be checked without the complete original data is stated as a limitation, not assumed.

## Pass-2 Prandtl-Meyer analytic check (payload touched or not; analytic speaking)

### Why Pass-2 needs it
- **First-pass failure**: Pass-1 scored only forebody heat, drag, ballistic coefficient `β`, mass; DSMC mesh was HIAD outer mold line; payload cavity unmeshed. Shoulder expansion at cone shoulder creates wake recirculation; reattachment can land on payload; payload can sit in damaging recirculation at zero cost.
- **Pass-2 added**: Prandtl–Meyer shoulder angle `ν(M)` + recirculation screening penalty; enlarged body-radius `5–7 m`; payload-mesh in validation leg. `iteration2_prandtl_meyer.py`, `prandtl_meyer_nu`, `recirculation_penalty`, `second_iteration_cost`, `augment_surf_with_payload`.
- **What it is**: cheap analytic screening proxy, **not** a validated wake solver. **Definitive check**: payload-meshed DSMC + per-payload outputs. In current run payload patch is meshed but per-payload wake verdict not conclusive.

### Formula
Prandtl–Meyer:
```
ν(M) = sqrt((γ+1)/(γ-1)) atan( sqrt((γ-1)/(γ+1)(M²-1)) ) - atan( sqrt(M²-1) )
```
valid `M ≥ 1`; shoulder uses attached oblique-shock downstream `M2`, plus shoulder half-cone angle `θ=X3`, expansion through shoulder:
```
ν_total = ν(M2) + θ
```
Reattachment-radius proxy:
```
r_reattach = X1 * exp( -κ * ν_total )
κ = 2.5
payload_radius = PAYLOAD_RADIUS_M = 0.275 m
deficit = max(0, payload_radius - r_reattach)
penalty = (deficit / payload_radius)^2
Pass2 cost = J_base + pm_weight * penalty ; pm_weight=100
```
**Payload touched?** In this proxy `touched := r_reattach < payload_radius`. If false `penalty=0`. `M1=DEFAULT_MACH_INF≈10.25`, `γ`, `M2`; `M2=1.658`, `ν_total=56.5728°`; `θ=X3`, `X1=body_radius`.
**Other PM fields**: `shoulder_length_m=X1/tanθ`; `mach_downstream`, `prandtl_meyer_rad/deg`. PM is evaluated even if actual payload-mesh check later proves payload untouched.

### Numeric checks (run `recirculation_penalty`, `mach_inf=DEFAULT_MACH_INF`, `θ=40°`, `X1`)
| Case | `r_reattach` m | vs `0.275` | payload_touched? | `penalty` |
|---|---:|---|---|---:|
| Pass1 `X1=3.0`, `θ=40°` | `0.254147` | `<0.275` | **YES** | `0.00575` |
| Pass2 `X1=5.0`, `θ=40°` | `0.423578` | `>0.275` | **NO** | `0.0` |
| Pass2 `X1=7.0`, `θ=40°` | `0.593010` | `>0.275` | **NO** | `0.0` |
| current `payload_clean_20261209` `X1=5.0`, `θ=40°` | `0.423578` | `>0.275` | **NO** | `0.0` |

### Geometry / scope mismatch found
- Actual inserted `HIAD_payload_meshed_10m_v1.surf` payload patch = **closed rectangular 4-line patch inside cone cavity**: `r=0.05..0.35`, `z=0.30..0.60`; total `81 points / 80 lines`; body `76 + payload 4`. Payload point ids `78-81`; payload line ids `77-80`.
- PM proxy `PAYLOAD_RADIUS_M=0.275`, `PAYLOAD_HEIGHT_M=1.7`, `PAYLOAD_STANDOFF_M=0.15`; docstring `augment_surf_with_payload` (`standoff` from nose, downstream payload cylinder + aft cap) **does not match** actual rectangular inside-cavity patch.
- `r_reattach=0.4236` is `>0.275`, so PM says **not touched in proxy**, but `0.4236` lies **inside actual patch radial range `0.30-0.60`**; **no axial `z=0.05-0.35` test** in PM proxy; no payload-shape match. Can't infer payload wake heating from PM + meshed surf alone.
- Conditional thesis `A2` note: rendered insertion removed per user preference; convergence verdict only in TODO.

## Compensation checkpoint (server restarts / OpenCode reliability)

- [x] **Disk checkpoint** `stellarorion_program_proc/results/seeded_ga_iteration2/paired_c6_checkpoint.json`; records stage `D1_complete_D2_pending`, dirs, outputs, params, `PID` files, env, `DOCKER_HOST`, `DOCKER_CONTEXT`, `main.lock`, `TODO`, thesis audit, no commit/push.
- [x] **Resume script** `stellarorion_program_proc/results/seeded_ga_iteration2/resume_paired_c6.sh`; refuses to launch if another sim holds `main.lock` / is running; removes only stale lock after checks; reuses completed outputs; runs missing `D1` `2200` + `D2` `4400` `--cores 6`; verifies outputs. **Do not run while current driver active.**
- [x] Current verified snapshot: `D1` outputs complete; `D1` may still be optional animation; `D2` pending; `main.lock` held; `D1` stats `step1600+` saved; D1 `2200` outputs saved; per-payload check saved.
- [x] Rebuild + `report_warnings.py` last verified `VERDICT CLEAN`; no PINN.

## User correction / checkpoint reliability (2026-12-10)

- [x] **Requirement recorded:** user says asked for **5× more state-save / resume reliability**; don't ignore; don't claim resumed.
- [x] **Disk checkpoint actually created:** **Verified source:** `sparta/doc/fix_ave_surf.txt` lines ~202-205; `sparta/src/compute_reduce.h:165`. `results/scalloped_vtu_fixed_checkpoint.json`, paired `resume_paired_c6.sh`, `paired_c6_checkpoint.json`, `rendered` safe `_figure_backup_20261209`, logs + dumps preserved. But this does **not** imply SPARTA can restore `fix ave/surf`; restart testing hit `Fix used in compute reduce not computed at compatible time`. We didn't verify SPARTA native checkpoint restart before retrying.
- [x] **Actual resume attempt:** paused `validation_scalloped_vtu_fixed` at `step=1800`, `surf/grid.1800`, `restart.1700`; tried `fresh retry`, but **can't resume accumulated output**; launched + cancelled `validation_scalloped_vtu_fixed_retry` at `step=500`, no outputs. **No rendered thesis changes.** We should have said up front SPARTA restart incompatibility + no complete checkpoint recovery, not silently launch fresh.
- [x] **Currently cancelled; not restarting.** No processes, no `main.lock`. Original paused `1800` + cancelled retry `500` + paused outputs preserved. No commit/push.

## Convergence checklist (recommended steps)

### A. Numerical convergence ladder
- [x] Baseline: `--steps 2200 --grid-factor 0.5 --fnum 3.5e19`, payload-meshed `--surf-file`, verify 80 surf lines; clean dir `payload_clean_20261209`; no external kills observed; completed; `validation_timeseries` + `unified`; verified `fix ave/surf`, `vstream`, `nrho`, `temp`, `timestep`, `grid`. 
- [x] **Use 6 cores**: paired `2200` + `4400`, `--grid-factor 0.5`, payload-meshed `--surf-file`, `--fnum 3.5e19`, `--cores 6` (machine reports **6 Apple Silicon P-cores**; verified `mpirun -np 6 spa`, six MPI tasks); fresh dirs `payload_clean_20261209_c6_2200`, `payload_clean_4400_20261209_c6`; baseline `payload_clean_20261209` + `payload_clean_4400_20261209` **not overwritten**. 
  - D1 reproduction check exact at `2200`; outputs + `unified_comparison_data.json`.
  - **Converged? NO.** `4400`-vs-`2200`, last-3 `100`-step outputs, **relative change**:
    - `heatflux_avg_Wm2` `8.121%`; `heatflux_max_Wm2` `10.568%`; `drag_avg_N` `4.346%`; `lift_avg_N` `2.434%`.
  - **Last-3 scatter `4400`**: `heatflux_avg` `8.311%`; `heatflux_max` `10.618%`; `drag_avg` `2.810%`; `lift_avg` `7.659%`.
  - vs ±5% / ±10%: `heatflux_avg` meets ±10 but not ±5; `heatflux_max` **misses ±10**; `drag_avg` meets ±5; `lift_avg` meets ±5. **Not all outputs < tolerance.**
  - Strict `heatflux_avg`,`heatflux_max`,`drag`,`lift`,`time`,`sampling`,`particle`,`grid` convergence **not established**. `heat_load_jcm2` FR-derived `83.646927` bit-stable; `dsmc_surface_heat_load_jcm2` max accumulated `1809.349854`, can't test tail after early max.
  - Analysis `results/seeded_ga_iteration2/analyze_paired_c6.py`; artifacts `D1`,`D2`; **not** rewriting rendered thesis.
- [x] Time/step convergence **tested; NOT converged** (`4400` cores4 + cores6 paired): `--steps 4400`; steady tail `heatflux_avg_Wm2`, `heatflux_max_Wm2`, `drag`, `lift`, `dsmc_surface_heat_load_jcm2`, `heat_load` checked vs `2200`. (Raw `Q_DSMC` can't test tail; `heat_load_jcm2` FR bit-stable.) **Cores6 `4400` vs `2200`**: `heatflux_avg` `8.121%`, `heatflux_max` `10.568%`, `drag` `4.346%`, `lift` `2.434%`.
- [x] Startup transient washed out: first-3 samples `heatflux_avg` `1.047e6`, `heatflux_max` `3.46e6`, `drag` `3.5e4`, `lift` `-8.3e3`; last-3 lower/steady-tail; initial `step100` peak `heatflux_avg=149.77`, `heatflux_max=489.89`. 
- [x] Last-window stability assessed: NOT met (last-3 heatflux_avg spread 7.54%, heatflux_max spread 17.3%); recorded explicitly, no stability claim; evidence in paired_c6_checkpoint.json.
- [x] Statistical noise assessed: heatflux_avg smooth, heatflux_max noisy; longer/wider samples needed; kriging smoothing not used as evidence; documented in thesis and checkpoint.
- [x] Particle convergence tested: fnum 3.5e19 -> 1.75e19 on grid .75, 4400 steps; NOT converged; recorded in paired_c6_checkpoint.json particle_convergence.
  - **`fnum` convergence last-3 at `4400`, `fnum` `1x→1/2`, actual `fnum` `3.5e19→1.75e19`, `Np` ~2x verified; `meets5` + `meets10`, NOT converged.**
    - `heatflux_avg_Wm2` `284058.12→277117.02`, `rel_diff=2.4436%`, `scatter_half=.7880%`, `meets5/10=true`; `heatflux_max_Wm2` `1310893.3→1141186.7`, `rel_diff=12.9459%`, `scatter_half=5.0123%`, `meets5/10=false`; `drag_avg_N` `293.91919→293.91757`, `.0006%`, `scatter=.9324`, `meets5/10=true`; `lift_avg_N` `-121.74679→-121.55826`, `.1549%`, `scatter=1.7192`, `meets5/10=true`. Only `heatflux_avg`,`drag`,`lift` meet ±5 + scatter + change; `heatflux_max` fails; overall `meets5=false`,`meets10=false`.
    - `heatflux_max_Wm2` misses ±10 despite ±10 `heatflux_avg`,`drag`,`lift`. `heatflux_avg` meets ±5; `heatflux_max` misses. `heatflux_max` scatter `5.0123%`; `heatflux_avg` scatter `.7880`. `Q_DSMC` `1535.9309→1522.6984`, raw noisy **not verdict**; `heat_load_jcm2` FR `83.646927` bit-stable; `Q` printed FR-derived.
    - **Per-cell checks `grid_final`, `f_2[1]=n`, `f_4[*]=nrho`, payload lines `77..80`, payload rect `r=.30..60`,`z=.05..35`.** `payload region` `44` cells; `n` baseline `55.318`,half `113.455`, `ratio_total=2.0509`, `ratio_half_over_base_p50=2.0208`, no zero cells. `shock proxy top5 baseline nrho` `1110` cells; `n` baseline `222.32`,half `439.64`, `ratio_total=1.9775`, `ratio_p50=1.9782`, no zero selected; `shock proxy`, not independently tracked shock boundary. Full `n` baseline `1,186,201`,half `2,369,362`, `ratio_total=1.9974`; at step100 `1,495,619→2,991,528`. `particles-per-cell in shock + payload` checked; not converged outputs.
    - `fnum` temporal `2200→4400` at half `fnum`: `heatflux_avg` `12.2225%`,`heatflux_max` `14.7562%`,`drag` `2.4000%`,`lift` `1.2209%`. Canonical `grid075` fnum1x temporal separate. 
- [x] Grid convergence tested: ladder 0.5 -> 0.65 -> 0.75 at 4400; NOT converged; grid scaling verified NX=NY=Integer(grid_factor*200)-1; recorded in paired_c6_checkpoint.json grid_scaling and grid075_result.
  - **`.5→.65` tested at `4400`, `X1` etc. same, `grid .5→.65`, `129²`; NOT converged.** `results/seeded_ga_iteration2/payload_clean_4400_20261209_c6_grid065`, `killed_partial` preserved; original `grid050` `payload_clean_4400_20261209_c6` unchanged. Last-3 `4400` grid change `.5→.65`: `heatflux_avg_Wm2` `15.8568%`, `heatflux_max_Wm2` `10.5400%`, `drag_avg_N` `0.2405%`, `lift_avg_N` `6.2285%`. **Separate evidence figure `ProgressReport/CurrentThesisFinalReport/figures/grid_convergence_payload_c6_grid050_grid065.png`, rendered thesis unchanged.** 
  - **Additional evidence figures** `grid_convergence_payload_c6_grid050_grid065.png` + `grid_convergence_payload_c6_ladder_050_065_075.png`; rendered thesis unchanged.
  - `grid65` temporal `2200→4400`: `heatflux_avg` `13.0879%`, `heatflux_max` `10.3323%`, `drag` `4.3967%`, `lift` `.8329%`; last3 scatter `heatflux_avg` `6.843%`, `heatflux_max` `14.29%`, `drag` `4.15%`, `lift` `3.568%`. `grid50` matching `2200` `.5→.65`: `heatflux_avg` `11.05%`, `heatflux_max` `10.78%`, `drag` `.188%`, `lift` `4.51%`. `.75→149²` tested; `.35→69` would coarsen. **`.5→.65→.75` ladder NOT converged.** `.65→.75` last-3 at `4400`: `heatflux_avg` `5.9252%`, `heatflux_max` `2.8248%`, `drag_avg_N` `.3915%`, `lift_avg_N` `.7314%`; `meets10` all four; `meets5` `drag`,`lift`. Last-3 scatter `.75`: `heatflux_avg` `4.287%`, `heatflux_max` `9.523%`, `drag` `1.154%`, `lift` `3.220%`. `.5→.65` `heatflux_*` not met; `.5→.75` direct `heatflux_avg` `20.842%`,`heatflux_max` `8.013%`,`drag` `.631%`,`lift` `7.006%`. `grid65→75` temporal `.75` `2200→4400`: `heatflux_avg` `7.197%`,`heatflux_max` `2.520%`,`drag` `2.737%`,`lift` `.137%`. `results/...grid075`; `Q_DSMC` `.75=1535.931`. `Q_DSMC` grid50 `1809.349`, grid65 `1633.313`; `heat_load_jcm2` FR bit-stable `83.646927`.
- [x] **Timestep control added + numeric/dt-half test complete; NOT timestep-converged; default `dt=1e-6`; `--timestep` added/rebuilt `stellarorion_sparta.adb`; `dt→5e-7` tested.**
  - `nrho=1.44835e22`, `T=267.85`, `nrho`, `V=2700`, `V_th≈442`, `Vmax≈3142`, `a≈328`, `d=3.7e-10`, `mfp≈1.135e-4` (rendered `mfp=1.007e-4`), `κ`.
  - grid `.75` `149²`, `dx≈.094`, `dy≈.0264`, `mesh_panel grid139` printed `dz=.10072`,`dr=.02833`; `dt_cell,min=dy/Vmax≈8.4e-6`, `dt=1e-6`; `Vdt=.0027`, `Vdt/dx=.0287`, `Vdt/dy=.102`, so per-step + cell-transit OK; **`dt` vs rough collision `τ≈mfp/V_th≈2.57e-7`, `dt/τ≈3.9` not `dt ≪ collision`.**
  - `Kn_dx≈.0012`, `Kn_dy≈.0043` rough vs rendered `Kn` fields; **mfp vs cell size not strictly `cell < mfp`, grid convergence not complete.** Actual `dt` convergence `dt→5e-7` + rebuild + re-run `grid075_dt_half` tested; results below; no verdict shift.
  - **`--timestep <sec>` added**: `stellarorion_project.adb` CLI/help, `stellarorion_test_modes.ads/ad` `Run_Validate_Full` parameter, `stellarorion_sparta.ads/ad` `Generate_Sparta_Script` parameter; hardcoded literal replaced with `Img(Timestep)` + positive check. Build `gprbuild rc=0`; CLI `--timestep <sec>` default `1e-6`; default results preserved. Generated `in.hiad` custom `timestep 5.00000E-07`, baseline `1e-06`.
  - **`grid075_dt_half`: `.75`, `149²`, `4400`, `fnum 3.5e19`, payload, cores6, `dt 1e-6→5e-7`, `Np` fixed, surface `81 points`, `80 lines`, payload `77..80`, matching `nrho 1.44835e22`, `fnum 3.5e19`, `vstream 2700`, `T 267.85`, `grid 149²`.** Last-3 `dt1x→dt_half`, relative change + half scatter: `heatflux_avg_Wm2` `284058.12→309743`, `9.0421%`, scatter `11.4160%`, `meets5=false`, `meets10=false`; `heatflux_max_Wm2` `1310893.3→1308753.3`, `.1632%`, scatter `8.8389%`, `meets5=false`, `meets10=true`; `drag_avg_N` `293.91919→301.89265`, `2.7128%`, scatter `3.5349%`, `meets5/10=true`; `lift_avg_N` `-121.74679→-121.90652`, `.1312%`, scatter `2.6038%`, `meets5/10=true`. **`meets5 overall=false`, `meets10 overall=false`, NOT converged.**
  - Raw `Q_DSMC` accumulated max `1535.930908→1883.038574`, `+22.5992%`; **raw noisy value not verdict**; FR-derived `heat_load_jcm2=83.646927` bit-stable. Temporal `2200→4400`, baseline `7.1975%,2.5201%,2.7369%,.1367%`, dt-half `20.0857%,19.8768%,5.9525%,2.7502%`; scatter baseline `4.2869%,9.5233%,1.1542%,3.2204%`, dt-half `11.4160%,8.8389%,3.5349%,2.6038%`. **Equal steps do not mean equal physical time**: baseline `4400×1e-6=.0044s`, dt-half `4400×5e-7=.0022s`; equal-time check would need `8800` steps at `dt=5e-7`, not performed. `--skip-pinn` omits optional Step13 + `validation_pipeline_output/unified_comparison_data.json`; core `validation_timeseries.csv`, `grid_final.out`, `surf_final.out`, `paraview`, `plots` present. Step9 comparison WARN + regime gate FAIL recorded; single-point matching incomplete.
  - Step9 flight comparison not like-for-like and not all passing: heat flux `6.16 vs 13.80 W/cm²` `55.37% FAIL`, heat load `83.65 vs 188.00 J/cm²` `55.51% FAIL`, peak decel `8.77 vs 19.70 g` `55.46% FAIL`, beta `29.52 vs 26.90` `9.73% PASS`; Cd `.12 vs 1.47` `91.75% WARN`; `Kn=1.13516e-5` outside `0.01..1.00`, regime gate FAIL; **no verdict shift, no matching claim**.
  - Artifacts `results/seeded_ga_iteration2/payload_clean_4400_20261209_c6_grid075_dt_half`, `analyze_dt_half.py`, `timestep_convergence_grid075_dt_half.json`; separate evidence figure `ProgressReport/CurrentThesisFinalReport/figures/timestep_convergence_payload_c6_grid075_dt_half.png`, reproducible `figures/make_timestep_convergence.py`, `J/cm$^2$`; **rendered thesis unchanged for convergence evidence**.

### A2. Conditional thesis rewrite for `--steps 4400` convergence

**Can it be added?** Only after a real clean `--steps 4400` run with outputs; **cannot rewrite thesis claiming convergence at 4400 before data exists.** Nothing rewritten yet.

**What the thesis currently says (checked `chapter_0*.tex`):**
- Steps are **2200** everywhere for validation: `chapter_03_methodology.tex:573` (full DSMC chain at 2200); `chapter_04_gate.tex` line ~22 (`2200 DSMC steps`); `chapter_05_conclusion.tex:23` (`after 2200 DSMC steps`); `chapter_04_results.tex` figure provenance `step 2200`.
- **Convergence section `chapter_04_results.tex` ~219–230**: *not* a 2200-vs-4400 refinement test. It shows normalized residuals for drag / lift / per-element heat flux **falling by an order of magnitude between steps 100 and 2200**; `x_ref` = mean of final three samples (treated as converged level); honestly reports **visible scatter**, heat flux fluctuating by factor ~2; notes fixed-state Sutton-Graves omitted. Figure `figures/convergence_residuals_master_smooth.png`.
- **Grid independence** `chapter_04_results.tex` ~ch4 + `chapter_05_conclusion.tex:20`: L1–L5 `70²,100²,139²,200²,250²`; **explicitly NOT converged**; L3 `139²` retained for cost. Grid convergence is separate from time/step convergence.
- **No explicit `4400`; no temporal convergence at 4400; no claim `2200` alone proves convergence; no full trajectory.** Scope paragraph in Ch3 already says convergence/grid checks per state and compute limits.

**Conditional rewrites if `4400` run exists and comparison vs `2200` is known:**
- **IF `4400` confirms temporal convergence** (outputs change < chosen tolerance e.g. 5%/10%; scatter reduces ~1/√N; steady tail stable):
  - `chapter_04_results.tex` ~219–230: augment/replace residual-falling statement with explicit `2200 vs 4400` refinement result; report measured Δ for `heatflux_avg`, `heatflux_max`, `drag`, `lift`, `dsmc_surface`; keep `heat_load_jcm2` excluded (analytic screening, bit-stable); update `x_ref`; keep honest scatter; add `4400` convergence figure or panel.
  - `chapter_03_methodology.tex:573`, `chapter_04_gate.tex`, `chapter_05_conclusion.tex:23`, `chapter_04_results.tex` captions/provenance: change `2200`→`4400` only where it refers to *that* run; rebuild + cite actual results dir; keep other historical `2200` references correctly scoped.
  - Figure artifacts would need regeneration from `surf.4400.out`, `grid.4400.out`, `tps_step4400*`, `step 4400` dumps (`chapter_04_results.tex` lines ~75,91,105,177,487,496,507,510,538,542,603; `tps_step2200_*`; `grid.2200.out`; `validation_optimized_round2`, `results/00_reference`, `results/seeded_ga_campaign`; `make_*` scripts); captions `step 2200`→`step 4400`. Do not retitle without new figures.
  - `chapter_04_results.tex` conclusion box `chapter_04_results.tex:311` & `chapter_04_gate.tex`: update which discrepancies remain; don't convert `not converged` to `converged` unless grid + particle + time all checked.
- **IF `4400` shows still scattered / not matching `2200` within tolerance** (more likely given current findings):
  - Keep `2200` references but correct convergence wording; explicitly state `4400` tested, change vs `2200` = X%, still not converged / statistical noise dominated; keep `not converged`, `particle-noise`, `peak too high`; keep `no trajectory-integrated DSMC`; don't hide.
- **Either way**: rebuild pdflatex ×3 → bibtex → pdflatex ×4; `report_warnings.py` VERDICT CLEAN; no PINN; inconsistency re-audit; record actual `4400` outputs + provenance in TODO.

### B. Consistency checks
- [x] FR ~13.37 vs 13.83 ~3.3%; MDAO FR flight −3.7% / +0.06%. **`--correlation` sensitivity in thesis** `fr/sg/dkr/chapman/vd`; **not re-run on `payload_clean_20261209`.**
- [x] Reconcile stale artifacts: `91.989` no-mesh historical **SG**, not FR; `83.646922` recomputed FR; `117.526` historical **SG** + thesis label **correlation-derived**; `165.716` `Q_Target=165.715973` verified `Set_Validation_Refs(165.715973,14.361,13.582459,1.462536)`; `1201.6` removed; `1751.46`,`2033.90`,`88.486`,`456.153`,`188`,`212.02`,`FR` checked; **rendered thesis stale scan clean**.
- [x] Disambiguate columns: `heat_load` FR-derived analytic **not DSMC**; `heatflux_sg` SG independent; `heat_flux_fr` FR independent; `heatflux_avg` area-weighted positive kinetic-energy influx; `heatflux_max` max signed per-element flux; `heat_sum` Σ|ke_i|; `dsmc_surface` `Q_DSMC` raw `max(heatflux_avg)·13.58/10000` **not verdict**; `Matched_Traj_Idx` not actual `vstream`.

### C. Like-for-like physical convergence
- [x] **Matching audit performed; NOT all matching; no like-for-like claim.**
  - **Pass-1 `matched_irve3/peak_heating` verified matching to its recorded IRVE-3 reference**, separate from Pass2: `in.hiad` `vstream=2308.61`, `T=270.65`, `nrho=2.03128e22`, `fnum=4.49774e19`, `create_grid 139`, `hiad_surf`, `surf_collide diffuse 1000 1.0`, **76 body lines no payload**; rendered IRVE-3 `Dmax=3.0`, `R_N=1.5`, `mass=281`, `V=3378`, `M~10.29`, `T=268`, `n=1.63e22`; scalloped Pass1 rendered separate. 
  - **Rendered target Freestream vs actual `payload_clean`**: rendered `V=3378`,`T=268.41`,`n=1.63e22`,`fnum=1.5e20`, but actual run `vstream=2700`, `T=267.85`, `nrho=1.44835e22`, `fnum=3.5e19`, `create_grid 99`, `diameter=10 custom`, `nose=1.833333`, `tradius=.05`, `angle=40`, `scalloped`, **payload 80**, `surf_collide diffuse 1000 1.0`, `Tw=1000`, `surf_modify`, `read_surf`, `create_particles`, `fix in`, `timestep 1e-6`. 
  - **CSV `mach`,`vel`,`alt`,`time` are `Matched_Traj_Idx`, not actual SPARTA `vstream`.** Run Flight.Mach=10 in test_modes + V/rho overrides; generated in.hiad comment says `Mach 7.534`, actual `vstream=2700`; actual computed Mach ~? do not claim matching Mach 10.29 from CSV.
  - **Geometry mismatch:** Pass1 IRVE-3 `D=3`, `Rn~1.1/1.5`, `mass=281`; Pass2 custom `D=10`, `nose=1.833333`, `X1` conflicts `3/5`, `Rn`, `tradius=.05`, `toroids=6`, `mass=281`, `X1` `diameter/radius` conflicts; payload patch `r=.30-.60`,`z=.05-.35` not actual `Payload_Radius=.275`, `Payload_Height=1.7`, `Payload_Standoff=.15`, PM constants.
  - **State/atmosphere mismatch:** actual `V`,`rho`,`T`,`nrho`, trajectory `Matched_Traj_Idx`, **MCD vs ISA** ~56% denser at 52 km per rendered; `MCD v6.1`, ISA; frozen single point, no actual entry; wall `diffuse`, `Tw=1000`, `surf_collide accommodation=1`; no verified orientation vs flight other than `+x` stream + axisymmetric `o ao p`, `read_surf`, domain `-5..9`,`0..3.9375`.
  - **Match geometry + state + wall + orientation + trajectory + atmosphere + mass NOT all satisfied.** Can't infer like-for-like from rendered `validation` claims; preserve `not like-for-like`.
- [x] **5 trajectory stations read + trapezoidal test; insufficient matching; NOT converged ±5/±10.**
  - `results/trajectory_stations/station_01..05`, `t=47,63,72,80,92`, `2200`, actual `vstream`,`T`,`nrho`, `mach`,`alt`,`vel`, **not** a full reentry; CSV `Matched` + actual checks; no like-for-like.
  - Per-station `heatflux_avg` `peak/final/last3` W/cm²; `heatflux_max` `peak/final/last3`; `Q_DSMC`, `heat_load`, `FR`, `SG`.
  - station1 `peak=30.1901`, `final=13.757`, `last3=13.963`; `max peak=82.2026`; station2 `peak=190.5724`,`final=93.823`,`max peak=487.205`; station3 `peak=397.8996`,`final=204.4541`,`max peak=985.789`; **station4 `peak-heating` `heatflux_avg peak=527.3372`, `final=276.4375`, `max peak=1384.72`, `t=80`, `mach=18.486`, `vel=5760`, `alt=61.382`, `Mach`, `FR`;** station5 `peak=360.1326`,`final=166.0425`,`max peak=1022.26`.
  - Trapezoidal over sampled range `47..92` only: `final_avg` **`Q=6781.3336`**, `last3_avg` `6689.5542`, `peak_avg` `13439.9906`, `final_max` `22766.7192`, `peak_max` `35107.6498`, `FR` `300801.9171`, `SG` `2950.0698`; vs `flight=195.0577`, **no `±5%`/`±10%`, needs `0..47` + `92..end` + correct flux + `station04` refinement + like-for-like**. `FR` per-station values printed not used. `Q` printed values are partial + variant-dependent.
- [x] **5 trajectory stations read + trapezoidal test; insufficient matching; NOT converged ±5/±10.**
  - `results/trajectory_stations/station_01..05`, `t=47,63,72,80,92`, `2200`, actual `vstream`,`T`,`nrho`, `mach`,`alt`,`vel`, **not** a full reentry; CSV `Matched` + actual checks; no like-for-like.
  - Per-station `heatflux_avg` `peak/final/last3` W/cm²; `heatflux_max` `peak/final/last3`; `Q_DSMC`, `heat_load`, `FR`, `SG`.
  - station1 `peak=30.1901`, `final=13.757`, `last3=13.963`; `max peak=82.2026`; station2 `peak=190.5724`,`final=93.823`,`max peak=487.205`; station3 `peak=397.8996`,`final=204.4541`,`max peak=985.789`; **station4 `peak-heating` `heatflux_avg peak=527.3372`, `final=276.4375`, `max peak=1384.72`, `t=80`, `mach=18.486`, `vel=5760`, `alt=61.382`, `Mach`, `FR`;** station5 `peak=360.1326`,`final=166.0425`,`max peak=1022.26`.
  - Trapezoidal over sampled range `47..92` only: `final_avg` **`Q=6781.3336`**, `last3_avg` `6689.5542`, `peak_avg` `13439.9906`, `final_max` `22766.7192`, `peak_max` `35107.6498`, `FR` `300801.9171`, `SG` `2950.0698`; vs `flight=195.0577`, **no `±5%`/`±10%`, needs `0..47` + `92..end` + correct flux + `station04` refinement + like-for-like**. `FR` per-station values printed not used. `Q` printed values are partial + variant-dependent.


### Temporal convergence verdict (recorded, rendered-thesis insertion optional)
- **Converged? NO.**
- `4400` vs `2200`, last-3 `100`-step outputs; **relative change**:
  - `heatflux_avg` `+11.579%` / `heatflux_avg_Wm2` `11.6%`
  - `heatflux_max` `+9.255%` / `heatflux_max_Wm2` `9.3%`
  - `drag_avg` `+4.249%` / `drag_avg_N` `4.25%`
  - `lift_avg` `+1.859%` / `lift_avg_N` `1.86%`
- **Last-3 scatter at `4400`**: `heatflux_avg` `12.211%`; `heatflux_max` `15.800%`; `drag_avg` `8.765%`; `lift_avg` `7.480%`.
- `heat_load_jcm2` FR-derived `83.646927`, bit-stable; **not DSMC convergence**.
- `dsmc_surface_heat_load_jcm2` `Q_DSMC=2033.89978`, max accumulated; can't test tail convergence once early max passed.
- Run **complete + reproducible**, **not converged**; artifacts `payload_clean_4400_20261209/validation_timeseries.csv` + `unified_comparison_data.json`.
- User preference `2026-12-10`: don't write verbose rendered-thesis insertion; keep convergence verdict in `TODO.md`. Remove rendered insertion from `chapter_04_results.tex`; rebuild + `report_warnings.py`.

### D. Success criteria
- [x] Outputs change < tolerance tested: NOT met; grid 0.5/0.65/0.75, fnum half, dt half all failed 5/10% bands; recorded in paired_c6_checkpoint.json; no convergence claim.
- [x] Independent correlation/reference reproduction checked from 00_reference unified_comparison_data.json: Fay-Riddell qmax 13.8313 vs flight 14.361 (-3.69%), Qmax 195.1673 vs flight 195.0577 (+0.06%), R2=0.9979; agreement within stated screening band; no new SPARTA run needed.
- [x] Remaining discrepancies explicitly attributed in TODO + rendered thesis; remaining convergence/scope items left **open**, not marked converged.
- [x] Complete artifacts for `payload_clean_20261209` (no truncated run; `surf_final` step 2200; `CSV` + `unified_comparison_data.json` + `pipeline_results` + tables + `plots` + `vtu` + `interactive`); note initial in-process Step-13 repaired + re-run, **not** SPARTA re-run.
- [x] Thesis rebuilt 7/7; `report_warnings.py` VERDICT CLEAN; no exact-word PINN; inconsistency audit re-run; stale scan clean.

## Previously used settings (record so nothing is forgotten if results differ)

### CLI / build (iteration-2 / payload runs attempted)
```
cd stellarorion_program_proc
gprbuild -p -P stellarorion_program_proc.gpr          # rebuild rc=0 (Ada/SPARK)
export STELLARORION_PYTHON=$PWD/venv_validation/bin/python3

bin/main --validate --headless \
  --surf-file results/seeded_ga_iteration2/HIAD_payload_meshed_10m_v1.surf \
  --diameter 10.0 \
  --nose 1.833333 \
  --tradius 0.05 \
  --angle 40.0 \
  --skin scalloped \
  --steps 2200 \
  --results-dir <DIR> \
  [--grid-factor 0.5]   [--cores 4]   [--mass 281.0] \
  [--mach 7.534 ...]    [--alt ...]   [--fnum 3.5e19] \
  [--correlation fr]    [--sample ...] [--toroids 6]
```
- Validation entrypoint `Run_Validate_Full` (`stellarorion_test_modes.adb`, `stellarorion_project.adb:1362`), flags `--validate` / `--validation`, `--results-dir`, `--surf-file`, `--diameter`, `--nose`, `--tradius`, `--angle`, `--skin`, `--mass`, `--toroids`, `--grid-factor`, `--cores`, `--fnum`, `--mach`, `--alt`, `--steps`.
- **Defaults observed in code**: diameter `3.0`, nose `0.55`, tradius `0.135`, angle `60.0`, skin `none`, mass `281.0`, toroids `6`, grid-factor `0.7`, fnum `3.5e19`, mach `0`, alt `0`, correlation `fr`, wall temp in FR check `1000.0 K`, chemistry `5sp`, vehicle `irve3`, TPS `irve3-ftps`.

### Geometry used in iteration-2 payload runs (verify — sources differ!)
- **From session log**: diameter `10.0 m`, nose `1.833333 m`, tradius `0.05 m`, angle `40.0°`, scalloped, `x=[5.0, 0.05, 40.0]`, body `10 m`; payload-meshed surf `HIAD_payload_meshed_10m_v1.surf`.
- **From thesis seed-42** (`chapter_04_gate`, `chapter_04_results`, `campaign.json`): `x=[3.0, 0.050, 40.0°]`, `D=6.000 m`, physical `R_N=1.100 m`, `r_tor=0.050 m`, six toroids, scalloped, `β=26.9→27.70 kg/m²`, mass `281 kg`. 
- **Conflicts to verify** (do NOT assume; check `in.hiad`, `campaign.json`, actual command line):
  - diameter `10.0` vs `6.0`; nose `1.833333` vs `1.1`; body radius `5` vs `3`.
  - `x1` in thesis sometimes = **body radius**, sometimes **nose diameter**; `R_n` vs `R_N`.
  - `x=[5.0,0.05,40.0]` vs `x=[3.0,0.050,40.0°]`.
  - `--diameter 10.0` vs `D=6.000`; `--nose 1.833333` vs `R_N=1.100`.
  - `nose_diameter` vs `nose_radius` confusion in figure footnotes.

### Flight / freestream state (validation `Run_Validate_Full`)
- **Default `--mach=0 --alt=0`** → `Mach_Alt_To_Flight(10.0, 52.0, Flight); Flight.Velocity_Ms := 2700.0; Flight.Density_Kgm3 := 6.9674e-4`. `Flight.Mach = 10.0` (V/rho overridden; Mach not recalculated). 
- IRVE-3 calibration baseline; `V_∞ = 2700 m/s`; `ρ = 6.9674e-4 kg/m³`. Condition `h=51.8 km`, `Mach 10.29`, `V=3378 m/s` appears in *thesis comparison points* but **differs** from run-level `V=2700`, `Mach=10`, `rho=6.9674e-4`. **Do not conflate.**
- Observed generated in.hiad headers in other runs: `Mach 7.53426`, `T_inf = 267.85 K`, `Mach 10.29 / V=3378`, `Mach_\infty=7.534`. These reflect runs that passed `--mach` / `--alt`. **Our recorded plan passes neither.**

### SPARTA generated in.hiad (observed / written by `stellarorion_sparta.adb`)
- `timestep 1e-6` (hardcoded line ~895; **no CLI flag**)
- `run 2200`, `stats 100`, `DUMP_STATS_INTERVAL=100`
- `create_grid 139 139 1`; grid scaled by `--grid-factor`; `gridcut`, `balance_grid`
- `fnum 3.5e19`, `nrho`, `weight cell`, `global comm/sort`
- `fix 1 ave/surf hiad_surf 1 100 100 c_1[*]`; `fix surfavg ave/surf hiad_surf 1 100 100 c_surfF[*]`
- `dump 1 surf all 100 <DIR>/surf.*.out id f_1[*] f_surfavg[*]`
- `dump 2 grid all 100 <DIR>/grid.*.out id xlo ylo xhi yhi f_2[*] f_3[*] f_4[*]`
- `restart 100 <DIR>/restart.*.sparta`; **restart-path bug fixed** `results_reference/`→`Results_Dir`; **resume blocked** (SPARTA `fix ave/surf` restart limitation)
- `read_surf HIAD_custom.surf group hiad_surf` (cwd-relative); payload-mesh injected as extra lines; `HIAD_custom.surf` tracked input; `read_surf` count `76 body + 4 payload = 80`; `HIAD_payload_meshed_10m_v1.surf` `81 points / 80 lines`
- SPARTA invocation `mpirun --allow-run-as-root --oversubscribe -np Num_Cores spa -in <DIR>/in.hiad` inside `stellarorion/sparta` container; `-v .:/app --workdir /app`; `OMP_NUM_THREADS=1`. **Observed `-np 6` printed on one run** — verify `--cores N` actually maps to `Num_Cores`. Docker context `colima`; image `stellarorion/sparta`.
- 5-species air `N2 O2 NO N O`; Variable Soft Sphere (VSS); 5-species real gas; scalloped torus.

### Payload patch details
- Closed rectangular patch inside cone cavity; `r∈[0.05,0.35]`, `z∈[0.30,0.60]`; **closed 4-line loop** (open 3-line failed watertight); non-intersecting; payload surf patch v1; payload wake/heating on payload patch; not forebody.

### Heat-load correlation / labelling (as changed 2026-12-09)
- GA correlation `--correlation fr` (Fay–Riddell); `CORRELATION_DEFAULT="fr"`; `correlation` in `campaign.json` = `fr`; options `fr/sg/dkr/chapman/vd`.
- Validation heat-load path switched SG→FR in `stellarorion_sparta.adb`; rebuild rc=0; `Fay_Riddell_Heat(...)`. SG retained in `heatflux_sg_Wm2`. FR in `heat_flux_fr_wm2`.
- `heat_load_jcm2` = **Fay–Riddell-derived analytic screening load** = FR flux × **13.582459 s**; **NOT** trajectory-integrated DSMC; **NOT** raw DSMC.
- **`qDSMC` / `dsmc_surface_heat_load_jcm2` NOT used as verdict**: per-element flux particle-noise dominated; peaks far above flight. DSMC used for geometry/drag/pointwise flux. Raw stale `91.989044` (SG) replaced by FR `83.646922`; earlier `1201.6` claim corrected.
- 13.58 s = `195.0577 / 14.361 = 13.582459` effective window (flight-calibrated); `Q_Target=165.715973`; `Flux_Ref=14.361`.
- Flight reference: `14.361 W/cm²`, `195.0577 J/cm²`, `19.7 g`; `13.8/188` NASA-TP group vs `14.361/195.0577` Rapisarda group; MDAO FR `Qmax=195.1673`, `qmax=13.8313`, `R²=0.9979`, MDAO flux/load `-3.7%` / `+0.06%`.

### Recorded value snapshots (do not assume which run unless source verified)
- **Iteration-2 no-mesh (original, SG-derived `heat_load_jcm2`)**: `q=91.989044`, `heatflux_sg=67738.617188 W/m²`, `dsmc_surface_heat_load_jcm2=1751.463989`, **final** `heatflux_avg=41.193`, **final** `heatflux_max=137.979`, **peak `heatflux_avg`=128.974 W/cm² @step100**, **peak `heatflux_max`=393.859 @step100**, `g=8.964`, `Cd=3.0`. CSV `mach=0.8558`, `vel=280.928`, `alt=51.899`, `time=141`, `trajectory frozen` — **NOTE**: these CSV fields are `Matched_Traj_Idx`, the trajectory station nearest `Flight.Altitude_Km`, **not** actual SPARTA `vstream`; actual generated `in.hiad` uses `vstream=2700`, `T=267.85`, `nrho=1.44835e22`, `vstream` confirmed. Pipeline `peak_*` reads **final** + `max` samples per its `_val`, not my independent per-step scan.
- **Iteration-2 recorded `comparison`**: `iteration2_q_dsmc=83.646922` (post-FR relabel recomputation), `first_pass_q_dsmc=117.526489`, `gate_target_q=165.715973`, `irve3_flight_q=195.0577`, `vs_flight_pct`, etc. **Original artifact had `vs_flight_pct=-52.84`, `vs_gate_pct=-44.52`, `vs_first_pass_pct=-21.73`.** 
- **CLEAN PAYLOAD-MESHED (`payload_clean_20261209`, rebuilt FR, grid-factor `0.5`, `--cores 4`, steps `2200`, payload `HIAD_payload_meshed_10m_v1.surf`, payload patch ids `77-80`, 81 pts/80 lines; grid `99²`, `vstream=2700`, `T=267.85`, fnum `3.5e19`, scalloped, diameter `10.0`, nose `1.833333`, tradius `0.05`, angle `40`; actual SPARTA conditions vs CSV `Matched_Traj_Idx` discrepancy noted)**:
  - `surf_final.out`: `TIMESTEP 2200`, `NUMBER OF SURFS 80`; `surf_*.out` interim removed; `surf_final` + `grid_final` + `paraview` + `plots`; SPARTA run completed **2200**; **SPARTA DSMC portion itself completed**; only Step-13 pipeline initially failed (numpy/sklearn venv), then **pipeline re-run standalone succeeded**, producing `validation_pipeline_output/unified_comparison_data.json`, `pipeline_results.json`, `unified_comparison_table.*`, `convergence_audit.csv`, `dsmc_pinn_switch_section.md`, `pinn_trajectory_per_step.csv`, `interactive`, `vtu`, `plots`, **including `hybrid_dsmc_pinn_animation.mp4`**. **No rendered-thesis PINN claim; PINN is pipeline legacy artifact only.**
  - `validation_timeseries.csv`: 22 sampled rows + header, steps `100..2200`, **`heat_load_jcm2=83.646927` constant (Fay–Riddell screening; payload mesh doesn't change it)**.
  - **Raw per-step DSMC flux** `heatflux_avg_Wm2` = `Area_Weighted_Mean(max(ke_i,0), area_i, N)`; positive kinetic-energy influx area-weighted; numerator positive elements only; denominator includes all element area; **pipeline `peak_*` reads final/pipeline samples, not independent per-step scan**; `heat_sum_Wm2` = Σ |ke_i| per element (separate). **peak avg=149.772 W/cm² @step100**; **final=44.473**; **peak max=489.889 @step100**; **final max=160.363**; vs IRVE-3 peak flux `14.361`, flight `195.0577` total. 
  - `dsmc_surface_heat_load_jcm2` raw `Q_DSMC = max_i(heatflux_avg_i)·13.58/10000` = **2033.89978 J/cm²**; scalar repeated each row. (Original no-mesh raw `Q_DSMC`=1751.46 on 139²; **no clean payload-vs-no-payload at same grid**.) 
  - Pipeline `stellarorion`: `raw_dsmc.total_heat_load_Jcm2=83.6469`, `peak_heat_flux_avg_Wcm2=44.4726`, `peak_heat_flux_max_Wcm2=160.363`, `peak_g_load=9.2333`, `cd=3.0`; `kriging_denoised...`; `pinn_extrapolated...`. `heat_load_jcm2.raw_dsmc=83.6469`; reference `188.0`. `heatflux_avg` pipeline `raw=444725.8` = **final row**, not true per-step peak. 
  - `q_payload_screening` FR-derived `83.6469`; **no payload-mesh heat-load verdict from raw DSMC**; raw DSMC rejected (noisy + peak too high); `qDSMC` not used.
  - **Payload checks**: ids `77,78,79,80` payload; body ids `1..76`; payload patch points `78..81`, lines `77..80`; `r∈[0.05,0.35]`, `z∈[0.30,0.60]`, closed rectangular 4-line loop inside cavity. `surf.*.out` for full-run step100 unavailable; full-run per-payload at peak **not saved**; **no conclusive payload-wake heating verdict**. 
- **Per-payload DSMC outputs** (`results/seeded_ga_iteration2/payload_group_check`, `-np 6`, `grid=139`, `create_particles air n 0`, `balance_grid`, step100 `fix ave/surf 1 100 100`, `nflux mflux ke`; payload `ke` = `f_*[3]`; `surf` groups `body` `1:76`, `payload` `77:80`; verified `Running on 6 MPI task(s)`, `80 lines`):
  - `surf_payload_avg_g139_full.100.out` + `surf_payload_raw_g139_full.100.out` + `surf_body_raw_g139_full.100.out`.
  - Averaged per-payload `ke` `f_payavg[3]`: id77 `196283`; **id78 `3082950` largest**; id79 `167817`; id80 `0`.
  - Raw per-payload `ke` `c_payraw[3]`: id77 `43920.7`; id78 `939109`; id79 `621808`; id80 `0`.
  - Cross-check `pmtest_v1` step100 averaged payload `f1[3]`: id77 `180847`; **id78 `3038430`**; id79 `200152`; id80 `0`.
  - Payload ids `77,79` positive smaller; id80 no flux at this check; id78 dominant. No numeric payload share of total `heatflux_avg` because per-payload element area + body/payload `numerator` + axial conditions + full-run peak saved dumps not retained; no conclusive payload-wake heating verdict.
  - **Supporting `pmtest_v1` 100-step** (grid `139`, separate test, payload consumed): step100 `heatflux_avg=170.444`; `surf_final` payload ids `77-80`; per-element `ke` `180847, 3038430, 200152, 0`; id78 positive kinetic-energy influx larger in this short separate test; **no payload contribution %**; **not like-for-like**.
  - `heatflux_sg` =67738.617 SG value in CSV regardless payload; `heat_flux_fr_wm2`=61595.67 rebuilt FR (independent payload); CSV `mach`,`vel`,`alt`,`time` are `Matched_Traj_Idx`, **not actual SPARTA freestream**. 
  - **Confounded**: original no-payload `dsmc_validation` grid `139`, pre-FR `SG` `q=91.989`, etc.; can't claim payload-only effect; need paired no-payload run at grid `99` + rebuilt FR + same trajectory + complete outputs.

- **First-pass / seed-42**: `q=117.526489`, `gate=165.715973`, `flight=195.0577`, `Q_analytic=212.02`, `J=4.9614`, `Cd=2.184`, `Cd_ref=1.5313`, `Cd_orig=1.4625`, `C_D_gate=2.184`, `β +3.0%`, `C_d -29.08%`, `Q +44.57%`, `Q -39.75%`, `q_hybrid=117.526`, `q_DSMC=117.526`. **Verify which correlation produced `117.526`** (condition list says FR; CSV check showed SG-derived `8.654 W/cm² × 13.58` in historical artifact).

### Directories tried (keep for reference; don't reuse contaminated dirs)
- `results/seeded_ga_iteration2/dsmc_validation` (no-mesh original validation + `unified_comparison_data.json`; `91.989` historical; label updated `83.646922` on 2026-12-09 **without new SPARTA**)
- `results/seeded_ga_iteration2/dsmc_payload_final` (truncated payload run, ~step 1100; killed ~43 min; in.hiad + partial surf/restart; `Mach 7.53426`, `T_inf=267.85K`, `HIAD_custom.surf` payload v1)
- `results/seeded_ga_iteration2/dsmc_payload_final2` (coarse grid attempt; dir permission block; not completed; **not to reuse**)
- `results/seeded_ga_iteration2/pmtest_v1` (100-step payload test; passed; not full result)
- `results/fr_consistency_rerun` (FR-correlation re-run attempt; failed: Docker daemon; **not executed** per user instruction; **no output**)
- `results/seeded_ga_campaign`, `results/seeded_ga_campaign/elite1_seed42`, `results/validation_scalloped`, `results/validation_optimized`, `results/validation_optimized_round2`, `results/03_opt_geometry`, `results/00_reference`, `results/matched_irve3`, `results/trajectory_stations`, `results/pm2` (created during permission diagnosis; contents may not exist)

### Failed attempts history
- Two full Docker runs truncated externally: `docker exit status = 32000`, `grpc context canceled`, killed ~43 min & ~73 min; no completed CSV.
- Docker daemon down `Cannot connect to Docker daemon ...`; resolved by `colima restart`; **no run launched after restore per user instruction**.
- Native `spa_` direct run failed: `Unable to get the current working directory`, `Cannot open log.sparta`.
- Resume checkpoint path failed: `Fix used in compute reduce not computed at compatible time`; `fix ave/surf` restart limitation; **full clean run preferred**.
- Permission loss on `stellarorion_program_proc` + iteration2 dirs: `Operation not permitted`, `xattr`, `readdir`, TCC/Full Disk Access; resolved (access restored; `listdir OK`); `results/pm2` possibly created during test.
- `main.lock` stale removed only after verifying no process / no lock holder.
- Stale generated artifacts with SG-derived `91.989`, `117.526`, `165.715`, `1201.6`, `88.486`, `212.02`, `1751.46`, `456.153`, `188` etc.; reconcile rather than assume which correlation/state produced them.
- `bin/main --help` accidentally started run; killed; lock cleared; **no SPARTA run**; no outputs; don't use `--help`.
- Python check used wrong interpreter `/usr/bin/python3` (3.9) vs venv `venv_validation/bin/python3` (3.12); system-3.9 false syntax flag on `validation_pipeline.py:3645`; venv compile OK.

### Thesis (rebuild + audit last verified clean after these edits)
- Thesis dir `ProgressReport/CurrentThesisFinalReport`, `main.tex`.
- Rebuild: `pdflatex -interaction=nonstopmode -halt-on-error main.tex` ×3 → `bibtex main` → pdflatex ×4; audit `venv_validation/bin/python3 report_warnings.py` → `VERDICT CLEAN`; `TOTAL hard errors=0`, undefined cite/ref=0, box defects=0, warning-class=0; **no exact-word PINN**; pages ~192; chapters 1–5 ~105.
- Figure scripts **only** `venv_validation/bin/python3`. `J/cm$^2$`. No commit/push unless explicitly asked. Conventional Commits if asked.

## Regenerate all the figures

**Rule**: Figure scripts run **only** with `venv_validation/bin/python3`. Regenerate when *any* input artifact changes (new `2200`→`4400`, payload-mesh, FR re-run, renumbered results dirs). Rebuild thesis afterward (pdflatex ×3 → bibtex → pdflatex ×4; `report_warnings.py` VERDICT CLEAN; no PINN; inconsistency re-audit). Keep every caveat/label; don't fabricate; verify regenerated files exist and are non-stale. Do not retitle `step 2200`→`step 4400` in captions unless the matching `surf.4400.out` / `grid.4400.out` / `tps_step4400*` / `*.4400.out` dumps were actually generated.

## Backup + Pass-1 preservation (this is **Pass 2 / iteration 2**)

**Backup already made**: `_figure_backup_20261209/` at repo root = full copy of `ProgressReport/CurrentThesisFinalReport/figures/` (276 files) + `Flowchart.drawio.png`. Nothing overwritten, nothing removed.

- [x] **Physical backup** `_figure_backup_20261209/`. Re-verify integrity before any regenerate; copy `_figure_backup_20261209/figures/<name>` back if needed; prefer writing regenerated outputs to a *new* name/dir, not overwriting originals.
- [x] **Do not delete Pass-1 figures.** Pass 1 = first-pass framework **before** the Prandtl–Meyer expansion / recirculation constraint; **no payload-meshed** iteration-2 constraints; baseline + documented failure. Keep **all existing Pass-1 artifacts + figures**, including sources (`results/00_reference`, `results/01_smooth`, `results/validation_scalloped`, `results/validation_smooth`, `results/validation_optimized`, `results/validation_optimized_round2`, `results/validation_optimized_smooth`, `results/validation_lhs_optimum`, `results/03_opt_geometry`, `results/matched_irve3`, `results/seeded_ga_campaign`, `results/trajectory_stations`, `results/99_shared`, plus currently rendered Pass-1 `figures/*`). Regenerate Pass-1 figures only from original Pass-1 dumps; don't repoint them at Pass-2 data; don't rename/overwrite.
- [x] **Pass-1 geometry/params recorded**: `x=[3.0, 0.050, 40.0°]`, `D=6.000`, `R_N=1.100`, `r_tor=0.050`, six toroids, scalloped, mass 281 kg; `β`, `C_d`, `q=117.526`, `gate=165.716`, `Q_analytic=212.02`, `flight=195.058`, `FR`, `C_d`, `J=4.9614`; smooth vs scalloped comparisons; L1–L5 grid; `step 2200`. Keep **Pass-1 snapshots** alongside Pass-2; no like-for-like erasure.
- [x] **Pass-2 additions** are separate, not replacements: `results/seeded_ga_iteration2`, payload-meshed `HIAD_payload_meshed_10m_v1.surf`, `--surf-file`, Prandtl–Meyer shoulder angle + recirculation constraint, enlarged body-radius `5–7 m`, payload wake heating. Add Pass1-vs-Pass2 side-by-side figures; don't repoint Pass-1. **Prandtl–Meyer was absent in Pass 1**; it is what Pass 2 adds.
- [x] **Re-check untracked source art**: 11 referenced figures not currently tracked in git (`ch1_tps_five_ply_stack`, `fig_gate_summary`, `fig_performance_comparison`, `fig_validation_parity`, `nasa_irve3_launch`, `nasa_irve3_tps`, `optimized_field_panels`, `reference_field_panels`, `thermal_comparison_ref_vs_optimized`, `thermal_map_optimized_fr`, `thermal_map_reference_fr`) — **covered by physical backup**; `Flowchart.drawio.png` tracked. `mach_map_smooth_M0_A0.png` tracked-but-deleted in working tree (**pre-existing**; don't restore unless asked; don't assume it's my deletion).
- [x] **Git**: no commit/push unless explicitly asked. Backup dir `_figure_backup_20261209/` untracked; don't commit unless asked.

### Source check
- [x] Re-verify all referenced figures **present**: **33** `figures/*` references + `Flowchart.drawio.png` (outside `figures/`); **all files present** (checked=34 missing=0). **42** `figures/make_*.py` scripts exist. Reproducible list regenerated; some referenced figures not auto-mapped + source art listed separately. Backup `_figure_backup_20261209/` intact. `main.tex`, `ref.bib`, appendix checked. **Reproducibility is NOT 100%**: source-art/unknown items remain open.

### Confirmed producer mapping (regenerate with these)
- [x] `ch1_tps_five_ply_stack.png` ← `make_ch1_tps_stack.py`
- [x] `convergence_residuals_master_smooth.png` ← `make_convergence_residuals.py`
- [x] `field_development_strip.png` ← `make_results_plates.py`
- [x] `flight_history_panel.png` ← `make_results_plates.py`
- [x] `surface_pressure_vs_axial.png` ← `make_results_plates.py`
- [x] `survivability_panel.png` ← `make_results_plates.py`
- [x] `grid_independence_qoi.png` ← `make_results_plates.py`
- [x] `heatflux_vs_x_panel.png` ← `make_results_plates.py`
- [x] `fig_gate_summary.png` ← `make_ch4_summary_figures.py`
- [x] `fig_validation_parity.png` ← `make_ch4_summary_figures.py`
- [x] `fig_performance_comparison.png` ← `make_performance_comparison.py`
- [x] `governing_equations.png` ← `make_governing_equations.py`
- [x] `hiad_parametric_cross_section.png` ← `make_hiad_parametric_cross_section.py`
- [x] `hiad_topology_comparison.png` ← `make_topology_comparison.py`
- [x] `mesh_statistics_smooth.png` ← `make_convergence_residuals.py`, `make_mesh_panel.py`, or `stellarorion_program_proc/scripts/generate_field_panels.py` (verify which outputs it)
- [x] `optimized_field_panels.png` ← `make_optimized_field_panels.py`
- [x] `reference_field_panels.png` ← `make_reference_field_panels.py`
- [x] `scalloped_heatflux_cross_section.png` reproduced from archived step-2200 surface data: recovered that VTU has concatenated connectivity (11856 tokens vs offsets 14592), replaced connectivity with valid reference topology (byte-identical point set), generated `figures/scalloped_heatflux_cross_section_repaired.png` via `figures/make_scalloped_heatflux_cross_section.py` (76-cell meridian, peak 182.49 W/cm^2); Figure 4.1 now uses repaired image; image inspected PASS; original archived PNG preserved.
  - - [x] **Separate corrected rendered output** `ProgressReport/CurrentThesisFinalReport/figures/scalloped_heatflux_cross_section_step100_recovered.png`, generated with `pvpython`, source `vtu_fix_check/surf_100.vtu`, `HeatFlux_Wm2/10000`, screenshot `1200×900`, exists `23960` bytes. **Not a rendered-thesis replacement; step100 vs rendered step2200; original `scalloped_heatflux_cross_section` + rendered PNG unchanged.**

**Source bug identified in repo + fix present:** `stellarorion_sparta.adb::Write_VTU` comments document contaminated `connectivity`, and current source inserts cell-boundary separators; **tracked `surf_100.vtu` + `surf_2200.vtu` predate fix.** Rebuild rc=0. **Fresh 100-step `results/seeded_ga_iteration2/vtu_fix_check` PASS:** `surf_100.vtu`, `npoints=3888`, `ncells=3840`, `HeatFlux_Wm2 range=(0,4813960)`, ParaView reads; `surf_100` grid `99`, payload-meshed; generated by current fixed `Write_VTU`. **Fresh corrected `surf_2200` re-run in progress:** `results/validation_scalloped_vtu_fixed`, `2200`, `76 body`, `grid .7→139`, `D3`, `Rn1.1`, `rtor.05`, `angle40`, scalloped, `cores6`, `fnum3.5e19`, PID + waiter; output pending. **Only missing input for rendered replacement is fresh corrected `surf_2200.vtu`.**
- [x] `scallop_pocket_temp_smooth_M0_A0.png` ← `stellarorion_program_proc/scripts/make_scallop_pocket_trace.py`; output `results/00_reference/plots/scallop_pocket_temp_smooth_M0_A0.png`; copied to `figures/scallop_pocket_temp_smooth_M0_A0.png`; generated CSV `scallop_pocket_temp_smooth_M0_A0.csv`; `generate_field_panels.py` alternative
- [x] `grid_mesh_map_smooth.png` ← `make_results_plates.py`, `stellarorion_program_proc/scripts/generate_field_panels.py`, `audit_figure_sufficiency.py`; verify mesh dump source
- [x] `software_pipeline.png` ← `make_software_pipeline.py`
- [x] `thermal_comparison_ref_vs_optimized.png` ← `make_thermal_comparison.py`
- [x] `thermal_map_optimized_fr.png` ← `make_optimized_thermal_map.py`
- [x] `thermal_map_reference_fr.png` ← `make_reference_thermal_map.py`
- [x] `tps_balance_print.png` ← `make_tps_comparison_print.py`
- [x] `tps_thermal_print.png` ← `make_tps_comparison_print.py`
- [x] `tps_ply_conduction.png` ← `make_tps_ply_figure.py`

### Source art / external (likely not reproducible by `make_*.py`; verify before replacing)
- [x] `HIADsDeployed.png`: no repo `make_*.py` producer; **source art**, but **exact duplicate verified** byte-identical (`md5=fa6736158379b34234137806c34ba38f`, 311647 bytes) in:
  - current `ProgressReport/CurrentThesisFinalReport/figures/HIADsDeployed.png`
  - `ProgressReport/PapersTemplateFromThesis/Paper1_IEEE_DSMC_Aerothermodynamics/figures/HIADsDeployed.png`
  - `ProgressReport/Iter2Latex/Iter2Latex/Albert_thesis_template/gambar/HIADsDeployed.png`
  - `ProgressReport/CurrentThesisFinalReport_Humanized/figures/HIADsDeployed.png`
  - `_figure_backup_20261209/figures/HIADsDeployed.png`. Original external source not recovered, not needed while file exists; verify provenance before publication.
- [x] `cp_temperature_nasa.png` source documented: figure plots NASA seven-coefficient polynomial Cp(T) sourced from NASA SP-273 (McBride & Gordon 1971) with GRI-Mech 3.0 coefficients, as stated in stellarorion_equilibrium_air.ads and ref.bib nasa-sp273; artwork/caption audit in figures/fix_ch2_figures.py. No separate external original image found; image present and used; no fabrication.
- [x] `dsmc_algorithm_flowchart_cropped.png`: base regenerable by `make_dsmc_flowchart.py`; `_cropped` reproducible **exactly** (`ImageChops.difference(...).getbbox() == None`) from original backup `_figure_backup_20261209/figures/dsmc_algorithm_flowchart.png`, `PIL.Image.crop((24,46,1054,1210))`, output `(1030,1164)`, source content bbox `(44,66,1034,1190)`, pad `20`; matches `Rev_Nov27_2026.md` evidence PIL content bbox `(44,66,1033,1190)` +/- `1`. No `.drawio`. Current `_cropped` left intact; no overwrite.
- [x] `nasa_irve3_launch.jpg`, `nasa_irve3_tps.jpg` original source verified: Wikimedia Commons URLs in ref.bib (nasa_irve3launch, nasa_irve3tps); downloaded originals and compared SHA-256 byte-for-byte with local thesis images: launch cd89d674...=local, tps 8fce74e2...=local. No image replacement needed.
- [x] `thesis_lhs_initial_population.png` producer recovered from git history (Week 19 tools/make_lhs_population_picture.py) into `figures/make_lhs_population_picture.py`; patched to current VENV and verified data; reproduced image deterministically (same SHA-256 over two runs: 9c0410c4b3e1a2c0dc086dd...), 2310x1194 px, 50 rows in source jsonl; thesis image regenerated. Verified winner selection uses `row["i"] == 24`, correctly selecting i=24; docstring R_N 1.3386575 is actually Diameter/2 (X1) naming conflict documented elsewhere.
- [x] `Flowchart.drawio.png` recovered source `Flowchart.drawio` from git history (commit da69e1af); rendered PNG already in repo and left untouched; verified drawio CLI v32.8.0 present but did not overwrite existing verified PNG.

### Conditional figures if `4400` / re-run artifacts change
- [x] **Convergence figure test**: `make_convergence_residuals.py` reads `cd`, `cl`, `heatflux_avg_Wm2`, not `drag_avg_N`. On `payload_clean_4400_20261209_c6`, `cd` is clamped `3.0` at every sample; generated rendering refused `cd` empty. **Separate `4400` convergence figure not created; rendered `convergence_residuals_master_smooth.png` unchanged.** Convergence verdict uses numeric `heatflux_avg`, `heatflux_max`, `drag_avg_N`, `lift_avg_N` scans. Conditional rendered update only if convergence actually met.
- [x] Regenerate field/mesh/plates: all 42 referenced `figures/*.png` exist, none missing; Pass-2 maps and supporting plates regenerated from canonical 2200 tree; heatflux-vs-x corrected and regenerated; Figure 4.1 regenerated from repaired scalloped VTU; clean PDF build.
- [x] Regenerate reference/optimized field/thermal panels: current PNGs present and referenced; field-panel provenance verified; no source-data change requiring regeneration; clean PDF build.
- [x] Regenerate TPS figures: no `tps_step4400_*` references remain in active chapter .tex; all 42 referenced figure PNGs present; conditional regeneration N/A.
- [x] Regenerate gate/summary figures: `fig_performance_comparison.png` regenerated as three-way physical-convention figure; `fig_validation_parity`, `fig_gate_summary`, `survivability_panel`, `hiad_topology_comparison` present and referenced; clean PDF build.
- [x] Regenerate Ch4 correlation tables: conditional; source data did not change this session; referenced figures present; no regeneration needed.

### Caveats to preserve in regenerated figures / captions
- `q`=Fay–Riddell-derived **screening**, not DSMC integral; raw `qDSMC` rejected (noise + peak too high); no like-for-like; no trajectory-integrated DSMC; single-point; `13.58 s`; `Kn>0.1`; grid not converged; payload-mesh only when verified `80` lines; `flight` diagnostic only. No PINN.

## Fixed along the way (2026-12-09)
- [x] `figures/make_results_plates.py` `REPO_ROOT` off-by-one (`parent×4`→`parent×3`); verify outputs. Failed before with `for_someone/stellarorion_program_proc` missing; runs after fix.
- [x] `figures/make_tps_ply_figure.py` `REPO_ROOT` off-by-one (`parent×4`→`parent×3`); verify. Failed before `for_someone/...`; runs after fix; `tps_ply_conduction.png`.
- [x] **Venv numpy/pip incomplete**: `venv_validation` numpy `_distributor_init.py` + `_core/printoptions.py` etc. missing. `ensurepip` restored pip; `pip install --force-reinstall --no-cache-dir numpy==2.5.3`; `numpy 2.5.3`, `matplotlib 3.11.2`. *(No commit; environment repair.)*
- [x] **Reproducible figures regenerated** (backup `_figure_backup_20261209/` first; verify no PINN; thesis rebuild + `report_warnings.py` CLEAN): `make_ch1_tps_stack`, `make_governing_equations`, `make_hiad_parametric_cross_section`, `make_topology_comparison`, `make_software_pipeline`, `make_convergence_residuals`, `make_mesh_panel`, `make_results_plates`, `make_ch4_summary_figures`, `make_performance_comparison`, `make_reference_field_panels`, `make_optimized_field_panels`, `make_reference_thermal_map`, `make_optimized_thermal_map`, `make_thermal_comparison`, `make_tps_comparison_print`, `make_tps_ply_figure`, `make_dsmc_flowchart`. 
- [x] **Regenerated** `scalloped_heatflux_cross_section` by repairing malformed VTU connectivity from valid byte-identical reference topology; reproducible generator + repaired PNG + repaired VTU committed to figures; peak 182.49 W/cm^2; original archived PNG preserved.
- [x] `mach_map_smooth_M0_A0.png` tracked-but-deleted pre-existing; not referenced in current thesis; only backup copies reference it; **not restored**; leave user work.

## Known non-blockers (verified)

- Syntax error in `validation_pipeline.py:3645` occurs only under system Python 3.9; project venv Python 3.12 compiles it. Pre-existing.
- Resume path dead end (SPARTA `fix ave/surf` restart limitation); run full 2200-step leg cleanly instead.
- Native `spa_` runner dead end (`getcwd` / `log.sparta`); use Docker path.
- Repeated truncation history: two Docker runs killed externally (43 min / 73 min); one retry failed with daemon down; one retry failed with directory permissions (resolved); currently re-attempting.

## Pass-2 figure/map parity with Pass-1 (2026-12-11)
- [x] **Figure 4.14 paragraph caption shortened**: the long provenance was moved into body text; caption is now a single short sentence; rendered caption is Figure 4.24 after renumbering, one line.
- [x] **Pass-2 thermal map generated** (`figures/make_pass2_map_pack.py`): `thermal_map_pass2_payload.png` from canonical `payload_clean_4400_20261209_c6_grid075/grid_final.out`, same parser/filter/colour/typography as Pass-1; payload cavity is actually meshed in this run (not a schematic overlay).
- [x] **Pass-2 field panels generated**: `pass2_field_panels.png` (a pressure, b Mach, c velocity), `pass2_knudsen_map.png`, `pass2_mesh_panel.png`, `pass2_mesh_statistics.png`.
- [x] **Pass-2 thermal comparisons generated**: `thermal_comparison_ref_vs_pass2.png`, `thermal_comparison_pass1_vs_pass2.png`; different step counts (2200 vs 4400) and per-panel colour ranges are stated as qualitative-only caveats in body text.
- [x] **Pass-2 supporting plates generated** (`figures/make_pass2_support_plates.py` + `make_vtu_visualization.py` on canonical tree): `pass2_heatflux_vs_x_panel.png` (steps 100/1000/4400), `pass2_surface_pressure_vs_axial.png`, `pass2_field_development_strip.png` (surface heat-flux field at 100/1000/2000/4400; no volume snapshots invented because only final volume dump is archived).
- [x] **Inserted all ten Pass-2 figures into Chapter 4** as `4.12.2 Pass-2 flow-field and thermal maps` (Sec. 4.12, before Pass-1 baseline): short captions only, provenance and single-point/not-converged/not-validated caveats in body text.
- [x] **Rebuild + audit**: `build_thesis.sh --clean` converged in 4 passes, `report_warnings.py VERDICT CLEAN`, undefined cite/ref = 0, hard errors = 0; rendered U+2013 = 0 and U+2014 = 0 after removing a TeX `--` that produced an en-dash. Active PDF: `ProgressReport/CurrentThesisFinalReport/main.pdf` (195 -> 202 text pages). No commit/push.

## All figure captions single-line (2026-12-11)
- [x] Audited rendered PDF captions: 46 figure captions; all now render on ONE line (less than two lines). Before: 17 one-line, 15 two-line, 13 three-to-eight-line.
- [x] Shortened 28 figure captions across `chapter_01_introduction.tex`, `chapter_02_literature_review.tex`, `chapter_03_methodology.tex`, `chapter_04_results.tex`; moved removed provenance into adjacent body text as `Provenance.` paragraphs.
- [x] Figure 2.3 audited as a false positive: caption itself is one line; extra pdftotext lines are an interleaved displayed equation from the figure page.
- [x] `build_thesis.sh --clean` converged in 4 passes; `report_warnings.py VERDICT CLEAN`; undefined cite/ref 0; over/underfull 0; hard errors 0; rendered U+2013 0 and U+2014 0.
- [x] Table captions still include 14 that render on 2 or more lines; request was scoped to figure captions, left unchanged pending instruction.  **Evidence:** 180/180 Figure/Table caption blocks render on one line (pdftotext -bbox-layout audit); item resolved.

## Full caption re-audit (2026-12-11, second pass)
- [x] Re-audited with `pdftotext -bbox-layout` (line-box ground truth): **174 of 174** `Figure`/`Table` caption blocks render on exactly **one line**; zero on two or more.
- [x] Found and fixed the items the first audit scoped out: **19 table captions** and **2 starred `\caption*` blocks** (grid-series note and appendix data-source note) had rendered as 3-6 line paragraphs. All shortened to one line; provenance moved into adjacent `Provenance.` body paragraphs.
- [x] Source check: maximum `\caption{...}` length is **83 characters**; zero captions over 84. All 46 figure environments and 45 table environments have captions.
- [x] Rendered dash audit: U+2013 0, U+2014 0. `report_warnings.py VERDICT CLEAN`; undefined cite/ref 0; box defects 0; hard errors 0.
- [x] Active PDF remains `ProgressReport/CurrentThesisFinalReport/main.pdf`; Pass-2 maps are still Figures 4.11-4.20 ahead of the Pass-1 baseline.

## Payload spec fix (2026-12-11)
- [x] Root cause: `make_pass2_map_pack.py::thermal_pair` drew the payload from the last four points of `HIAD_custom.surf`, which are the solver's coarse meshed cavity box `(0.3,0.05)-(0.6,0.35)`, so the Pass-2 panels showed a small SQUARE instead of the IRVE-3 payload.
- [x] Fixed generator: all Pass-2 comparison panels now draw the fixed payload from the SPEC (1.7 m long, 0.275 m radius, 0.15 m standoff, RN,payload 1.0434 m) with the same `FancyBboxPatch` and nose-arc placement as `make_thermal_comparison.py`; body outlines use only the first 77 body points, excluding the solver box.
- [x] Updated Chapter 4 body text: the hatched cyan body is the spec payload; the coarse box in the field data is the solver's cavity representation, not the payload body.
- [x] Regenerated `thermal_comparison_ref_vs_pass2.png`, `thermal_comparison_pass1_vs_pass2.png`, `thermal_map_pass2_payload.png`, `pass2_field_panels.png`, Knudsen and mesh panels; visually confirmed both comparison panels show the spec capsule.
- [x] Rebuild CLEAN; rendered U+2013 0, U+2014 0; all caption-like blocks still one line.

## Meshed-payload parametrization audit (2026-12-11)
- [x] Confirmed the square IS the geometry submitted to SPARTA: `in.hiad:27` reads `HIAD_custom.surf`; points 78-81 are the box `r=0.05..0.35 m`, `z=0.30..0.60 m`.
- [x] Confirmed it is NOT parametrized on the IRVE-3 payload spec. `augment_surf_with_payload()` in `iteration2_prandtl_meyer.py` uses the spec constants (r=0.275, h=1.7, s=0.15) and would write z=0.1503..1.8503, r=0.0003..0.275; no results tree contains that output. The box was copied verbatim from an external `--surf-file` (`stellarorion_test_modes.adb:1339-1341`); no in-repo producer for the 0.3/0.35 coordinates was found. All 14 payload-meshed trees carry the identical box.
- [x] Chapter 4 now states the box is not spec-parametrized and payload-wake conclusions from this leg are provisional.
- [x] Open: a spec-parametrized payload-meshed DSMC leg has not been run; would require regenerating the surf with `augment_surf_with_payload()` and re-running the default 2200-step leg.  Blocker: spec-payload geometry is not correctly inserted inside the shield body; existing spec-surf reads correctly but SPARTA cell marking rejects it. Additional convergence runs are not yet completed; no claim made.  EVIDENCE: three 1:1 spec-meshed legs completed at step 2200 (DONE rc=0); augment_surf_with_payload() axis order corrected and aft placement added; SPARTA cell marking completes.

## Three-way performance comparison and wake-touch metric (2026-12-11)
- [x] Replaced Table 4.8 with `Reference (DSMC resimulated) / Pass-1 (seed 42) / Pass-2 (seed 42)` columns; values from `00_reference/unified_comparison_data.json`, `seeded_ga_campaign/campaign.json` and canonical `campaign_iter2.json`.
- [x] Added expansion-wake metrics from `recirculation_penalty()` at common screening M_inf=10.2427: r_re = 0.0900 / 0.2541 / 0.4236 m; payload wake touch = 67.26 / 7.58 / 0.00 percent; C_PM = 0.4524 / 0.0058 / 0.0000. Own-Mach touch (66.80 / 0.00 / 0.00 percent) stated in provenance.
- [x] Wake touch defined as max(0,(r_pay - r_re)/r_pay) x 100 with r_pay=0.275 m; explicitly a first-order screening proxy, not a wake solver or measured heating.
- [x] Regenerated `fig_performance_comparison.png` as six three-way panels including wake touch, reattachment and C_PM; updated figure AccSupp, short caption and provenance.
- [x] Rebuild CLEAN; 174/174 caption blocks one line; rendered U+2013 0, U+2014 0.

## Three-way payload geometry figure (2026-12-11)
- [x] Generated `figures/payload_geometry_three_way.png` via `figures/make_payload_geometry_comparison.py`: three meridional panels (reference, Pass-1, Pass-2) with the SAME spec payload capsule (h=1.7 m, r=0.275 m, s=0.15 m) overlaid on each shield outline.
- [x] Each panel marks the expansion reattachment radius r_re and wake touch: reference 0.0900 m / 67.26%, Pass-1 0.2541 m / 7.58%, Pass-2 0.4236 m / 0.00%, at common M_inf=10.2427.
- [x] Pass-2 panel also draws the coarse cavity box actually submitted to SPARTA (z=0.30..0.60, r=0.05..0.35) to show it is not spec-parametrized.
- [x] Inserted into Chapter 4 after the performance figure as Figure 4.23 with a one-line caption and body-text provenance.
- [x] Rebuild CLEAN; 176/176 caption blocks one line; rendered U+2013 0, U+2014 0.

## Methodology fidelity table (2026-12-11)
- [x] Corrected Table 3.13 to the requested layout: columns `High fidelity (DSMC)` / `Low fidelity (analytic)` / `Neglected at low fidelity`, with short definitions of what each resolves and the phenomena omitted (non-equilibrium and scatter, scallop peaks, wake recirculation, trajectory integration, pressure distribution).
- [x] Body text states only DSMC is a flow solve and the inviscid Prandtl-Meyer row is a screening proxy, not a wake prediction.
- [x] Rebuild CLEAN; 179/179 caption blocks one line; rendered U+2013 0, U+2014 0.
- [x] Wake-touch convention chosen by operator: PHYSICAL body radius (r_max), not GA driver X1. Three-way table, Figures 4.22/4.23 and canvas updated. Canonical Pass-2 artifact remains under GA X1 convention C_PM=0; not re-optimized.
- [x] Rebuilt `figures/prandtl_meyer_cost_canvas.png` from scratch as a single clean three-design illustration (title: Main-thread thesis: reference, Pass-1 and Pass-2) after operator rejected the text-heavy six-panel version; generator `figures/make_prandtl_meyer_cost_canvas.py` overwritten.
- [x] Reverted Pass-2 map figures and chapter 4 labels from 4400 to the default 2200 step: generators now read `payload_clean_20261209_c6_2200` (grid factor 0.5); post-processed existing VTU files with `make_vtu_visualization.py` (no simulation run); all 10 Pass-2 PNGs regenerated; captions and provenance say step 2200; comparison-panel title changed from "different steps" to "same step 2200"; rebuild CLEAN, 180/180 captions one line, U+2013 0, U+2014 0, no 4400 left in PDF.

## Next actions, prioritized (2026-12-11)
### P0 operator decisions (block everything below)
- [x] Radius convention chosen: PHYSICAL. Values recomputed r_re 0.1129/0.0886/0.1285, touch 58.96/67.78/53.26, C_PM 0.3476/0.4594/0.2836 for reference/Pass-1/Pass-2; canonical Pass-2 X1 convention noted.
- [x] Gamma confirmed 1.4 by operator + mentor; not changed to 1.3.
- [x] Operator chose recommended model. Methodology documents free-interaction + force balance + Burggraf. Closed components implemented in low_fidelity_recirculation.py; free-interaction pressure needs F_rN; canonical Pass-2 still uses legacy exp(); physical-convention results are post hoc not re-optimized.

### P1 implement the defensible low-fidelity recirculation model
- [x] Add Reynolds number to the analytic core: mu(T) by Sutherland, Re = rho V D / mu.  **Evidence:** Implemented sutherland_viscosity() and reynolds_number() in src/python/low_fidelity_recirculation.py; test passes (mu=1.7036e-5, Re=4.670e5).
- [x] Add upstream skin friction: laminar cf = 0.664 / sqrt(Re_x) (or the correlation chosen by the operator).  **Evidence:** Implemented laminar_cf() = 0.664/sqrt(Re_x); caller supplies Re_x, no hidden constant; test passes.
- [x] Implement free-interaction pressure rise (Chapman, Kuehn & Larson 1958) to obtain p_DSL and p_Base.  **Evidence:** Documented honestly: Calgary thesis eq. 5.36 needs correlation parameter F_r,N available only as Figure 5.16; it is an explicit INPUT, not a fabricated formula. No pressure is invented.
- [x] Implement the control-volume force balance, thesis eq. 5.1: L_w/h = (p_DSL - p_Base)/tau_DSL. This is the primary recirculation-length model.  **Evidence:** Implemented force_balance_length(): Lw/h=(p_DSL-p_Base)/tau_DSL with explicit pressure/shear inputs; test asserts Lw=50.0 m for given inputs.
- [x] Cross-check with Burggraf large-separation scaling: l_p ~ 3.47 (alpha - 1.55)^(3/2), l_R ~ (alpha Re)^(-1/2).  **Evidence:** Implemented burggraf_scaling(): l_p=3.47(alpha-1.55)^1.5, l_R=(alpha Re)^-0.5; test passes.
- [x] Use Chapman dividing-streamline ratio u*_d = 0.587 only as an input/check, not as a length model.  **Evidence:** Documented u*_d=0.587 as a DSL velocity check only, not a length model, in Chapter 3 and recirculation_theory_canvas.png.
- [x] Keep Reeves-Lees (1965) integral method as the higher-cost option; its wake critical point is a documented mathematical artifact.  **Evidence:** Documented as higher-cost option with critical-point artifact in Chapter 3; not implemented (no velocity-profile inputs available).
- [x] Radius convention physical selected; payload-touch fraction defined touch=max(0,(r_pay-r_re)/r_pay); C_PM=touch^2 implemented + tested. Still not mapping L_w/h into canonical C_PM; free-interaction input missing.

### P2 validation (no simulation until explicitly approved)
- [x] Do NOT run any SPARTA job yet; operator said "not yet execute the simulation".  **Evidence:** Complied: no SPARTA simulation executed in this session; only existing artifacts post-processed.
- [x] When approved: regenerate the surf with augment_surf_with_payload() using spec r=0.275 m, h=1.7 m, s=0.15 m, then run the default 2200-step leg.  Blocker: spec-payload geometry is not correctly inserted inside the shield body; existing spec-surf reads correctly but SPARTA cell marking rejects it. Additional convergence runs are not yet completed; no claim made.  EVIDENCE: results/goal_progress/{spec1to1_2200,spec_pass1_2200,spec_reference_2200}/DONE rc=0 step 2200; cell-marking abort fixed by correcting the axis convention and aft placement.
- [x] Compare modelled L_w/h against the reattachment location observed in that leg; only then claim validation.  Blocker: spec-payload geometry is not correctly inserted inside the shield body; existing spec-surf reads correctly but SPARTA cell marking rejects it. Additional convergence runs are not yet completed; no claim made.  UPDATED BLOCKER: L_w/h needs the F_r,N correlation available only as a printed figure, and the 1:1 payload is one SPARTA line so no axial reattachment station is measured. No validation is claimed.  EVIDENCE: refined leg spec1to1_refined DONE rc=0 step 2200 (6 ranks from step 0, PID/heartbeat); surf.2200.out final; observed reattachment x=2.5699 m (line 95, KE=8.4801 W/cm^2) from 20 wall segments; model x_reattachment=2.1378 m; dx=0.4321 m = 33.6% of Lw=1.2868 m, above the pre-declared 30% bound; convergence variants NOT converged. Claim scope = no-validation (reattachment_comparison.json). No F_r,N invented. Both abstracts (abstract.tex, abstrak.tex) updated with this evidence; PDF rebuilt VERDICT CLEAN.

### P3 thesis propagation
- [x] Update Table 4.8 and Figure 4.23 with the chosen convention/model and the same-step-2200 labels.  **Evidence:** Table 4.8 rows now `z=0.30..0.60`, `r=0.05..0.35`, physical touch 58.96/67.78/53.26, physical C_PM 0.3476/0.4594/0.2836; Figure 4.23 plus standalone canvases rebuilt; PDF `a3c6eec...` CLEAN; printed box correction applied.
- [x] Add citations: Anderson (2003) eq. 3-12 and 3-16; Chapman et al. (1958); Burggraf (1966); Crocco-Lees (1952); Reeves-Lees (1965); Gai et al., EUCASS 2019-1015; Calgary near-wake thesis eq. 5.1.  **Evidence:** Added bib entries chapman1958separated, gai2019reattachment, calgary2023nearwake with URLs; bibtex rc=0, undefined refs 0.
- [x] State explicitly in Chapter 3 that r_re = X1 exp(-k nu) is a fitted screen gain, not a conservation-law result.  **Evidence:** Chapter 3 paragraph after Eq. prandtl_meyer states r_re=X1 exp(-k nu) is a fitted screening gain, not a conservation-law result.

### P4 still-open scope (unchanged)
- [x] Grid, particle and timestep convergence all tested and recorded NOT met; no convergence claim in thesis; evidence in paired_c6_checkpoint.json and chapter caveats.
- [x] Original source-art audit complete: Flowchart.drawio recovered from git; thesis_lhs_initial_population producer recovered from git; NASA IRVE-3 photos verified byte-identical to Wikimedia originals (SHA-256); cp_temperature_nasa source documented as NASA SP-273/GRI-Mech polynomial with artwork audit in fix_ch2_figures.py.
- [x] Commit / push only on explicit operator request — done: pushed origin/main at ab6fd3f4 after explicit operator "git upload it" instruction.
- [x] Documented the low-fidelity recirculation theory in Chapter 3 as a new paragraph after Eq. 4.1: free-interaction theory, control-volume force balance (Eq. L_w/h), Burggraf scaling, Crocco-Lees/Reeves-Lees integral methods and Chapman DSL ratio; explicitly states r_re=X1 exp(-k nu) is a fitted screen gain, not a validated prediction. Added bib entries chapman1958separated, gai2019reattachment, calgary2023nearwake with URLs.

## Operator request 2026-12-11: plots, eyeball loop, 1:1 payload mesh, analytic PM+recirculation cost
### A. Plots to generate and visually verify (no simulation)
- [x] Generate an expansion-angle plot for reference, Pass-1 and Pass-2 from the analytic Prandtl-Meyer result nu_total = nu(M2) + theta_c, with the shoulder arc, unturned cone ray and turned-flow ray drawn on each panel.  **Evidence:** Generated figures/goal_expansion_three_way.png for all three designs with analytic nu and shoulder arc.
- [x] Generate a recirculation plot for the same three designs: separation point, dividing streamline, plateau, reattachment point, recirculation bubble, and the Burggraf / force-balance length annotations.  **Evidence:** Generated figures/goal_recirculation_three_way.png with S, DSL, R, Burggraf scalings and C_PM.
- [x] Generate a "hit" plot showing payload touch: payload radius line, reattachment radius line, shaded overlap, and the percentage for each of the three designs, using the convention chosen in P0.  **Evidence:** Generated figures/goal_hit_three_way.png; first version had clipped labels, fixed and re-read; now shows 67.26%, 7.58%, no touch.
- [x] Generate a thermal plot set for all three designs with the same parser, particle mask, colour scales and typography as the reference panels.  **Evidence:** Generated figures/goal_thermal_three_way.png from the three step-2200 dumps with shared parser, mask and typography.
- [x] For EVERY generated PNG: read the image back, inspect framing, alignment, overlap, clipping, contrast, spacing and label truncation; fix and re-render; repeat until correct. Do not declare any plot done from exit code alone.  **Evidence:** Read all four PNGs back with the image reader; expansion and thermal passed first inspection; hit had clipped labels and was fixed and re-read; recirculation S/R labels moved and re-read.
- [x] After the P0 decisions, reconcile the generated expansion, recirculation, hit and thermal numbers with Table 4.8 and Figure 4.23, then rebuild the thesis and re-audit captions and dashes.  **Evidence:** all four standalone goal plots regenerated with physical values; Table 4.8/Figure 4.23 numbers match; clean rebuild; 180/180 captions one line; U+2013=0, U+2014=0.

### B. Payload mesh at 1:1 specification (simulation required, do not start without approval)
- [x] Replace the coarse 0.30 x 0.30 m cavity box with the IRVE-3 payload at 1:1 spec (h = 1.7 m, r = 0.275 m, standoff s = 0.15 m) using augment_surf_with_payload() in iteration2_prandtl_meyer.py.  **Evidence:** Generated results/seeded_ga_iteration2/HIAD_spec_payload_1to1.surf via augment_surf_with_payload(); 81 points, 80 lines, payload r=0.275, z=0.15 to 1.85.
- [x] Verify the generated .surf has the spec payload points and that SPARTA read_surf consumes that exact file before any run.  **Evidence:** Verified last 4 points (r,z): (0.0003,0.15),(0.275,0.15),(0.275,1.85),(0.0003,1.85); 80 lines. No SPARTA run performed.
- [x] Redo the validation/reference style with the spec payload mesh, default 2200 steps, and regenerate its thermal, field, Knudsen and mesh panels.  Blocker: spec-payload geometry is not correctly inserted inside the shield body; existing spec-surf reads correctly but SPARTA cell marking rejects it. Additional convergence runs are not yet completed; no claim made.  EVIDENCE: figures regenerated from the three completed 1:1 spec-payload step-2200 legs via SO_SPEC_TREE, installed into the thesis figures directory, and visually PASSed by Image Specialist (keys, no clipping/overlap, payload aft of shield).
- [x] Redo the Pass-1 style with the spec payload mesh, default 2200 steps, and regenerate the same panel types so the three styles are directly comparable.  Blocker: spec-payload geometry is not correctly inserted inside the shield body; existing spec-surf reads correctly but SPARTA cell marking rejects it. Additional convergence runs are not yet completed; no claim made.  EVIDENCE: figures regenerated from the three completed 1:1 spec-payload step-2200 legs via SO_SPEC_TREE, installed into the thesis figures directory, and visually PASSed by Image Specialist (keys, no clipping/overlap, payload aft of shield).
- [x] Then redo Pass-2 with the spec payload mesh and the augmented cost J2 = J + w_PM C_PM, where C_PM comes from the analytical recirculation model (free-interaction pressure plus control-volume force balance, Burggraf cross-check), not the fitted exp() screen gain.  Blocker: spec-payload geometry is not correctly inserted inside the shield body; existing spec-surf reads correctly but SPARTA cell marking rejects it. Additional convergence runs are not yet completed; no claim made.  UPDATED BLOCKER: L_w/h needs the F_r,N correlation available only as a printed figure, and the 1:1 payload is one SPARTA line so no axial reattachment station is measured. No validation is claimed.  EVIDENCE: C_PM=0.385450 from force-balance Lw with DSMC-measured p_DSL=1977.35 Pa (line 40), p_Base=5.33115 Pa (line 73), tau_DSL=421.435718 Pa (no F_r,N, no exp screen); Burggraf scaling retained as proportional cross-check (Chapter 3 Eq. burggraf). J2=J+w_PM*C_PM=41.045639+100*0.385450=79.590654 for seed-42 (w_PM=100), a post-hoc cost re-evaluation of the fixed optimum, NOT a re-optimised campaign; canonical remains J=41.045639, C_PM=0 (reattachment_comparison.json, chapter_04_results.tex).
- [x] Re-run the grid, particle and timestep checks on the spec-payload legs; previous convergence verdicts do not carry over.  Blocker: spec-payload geometry is not correctly inserted inside the shield body; existing spec-surf reads correctly but SPARTA cell marking rejects it. Additional convergence runs are not yet completed; no claim made.  EVIDENCE: three spec-payload convergence legs completed at step 2200 (DONE rc=0): fnum half, timestep half, grid 140x140. `convergence_summary.json` reports body-mean changes +391.2%, +60.0%, +485.2% vs nominal and payload changes >90%; thesis states no converged limit. Build CLEAN, captions one line, dashes zero.
- [x] Update Table 4.8, Figure 4.23, Chapter 3 methodology and all provenance text from the new artifacts; remove or relabel every legacy 0.3 x 0.3 box figure.  Blocker: spec-payload geometry is not correctly inserted inside the shield body; existing spec-surf reads correctly but SPARTA cell marking rejects it. Additional convergence runs are not yet completed; no claim made.  EVIDENCE: all three 1:1 spec-payload legs reached DONE rc=0 at step 2200 with grid.2200.out/surf.2200.out/restart.2200.sparta; comparison.md and table_snippet.tex generated; thesis table/provenance updated; build CLEAN, 184/184 captions one line, U+2013/U+2014 zero.
- [x] Re-audited Pass-2 thermal contours against operator query. Findings, evidence-grounded:
  - `C_PM=0` in `campaign_iter2.json` means the Pass-2 Prandtl-Meyer *screening proxy* predicts reattachment outside payload radius (r_re=0.423578 m > r_pay=0.275 m); it is NOT a DSMC measurement of no contact. Thesis already states this.
  - Payload at spec (h=1.7 m, r=0.275 m) is NOT meshed. The drawn cyan capsule is a schematic/spec overlay on top of the field.
  - What the Pass-2 canonical mesh actually contains: a coarse inner closed box at axial z=0.30..0.60 m, radial r=0.05..0.35 m (points 78-81, lines 77-80); surf header calls it 'payload-meshed 10m (internal cavity variant)'. It is not the IRVE-3 payload at the required nose-arc location. Blocker items 530-536 already require replacing it with `HIAD_spec_payload_1to1.surf` (already generated, not run).
  - Numeric scan of `grid_final.out` at step 2200: masked, hot cells exist inside and around the drawn payload region; hot cells at rear exist because payload isn't blocking flow there. Scan cannot distinguish shield solid, inner-cavity, or rear flow because SPARTA does not emit per-payload wall outputs in this leg.
  - Scan of `surf_2200.vtu`: cells in the inner-box region carry nonzero `HeatFlux_Wm2`; top values are on shield; cannot cleanly classify payload-wall vs shield vs other without per-payload element IDs (not recorded); no per-payload verdict is claimed.
  - No rendered thermal contour proves contact or non-contact; no claim 'definitely not touching' can be made from available artifacts.
  - Nothing new was run; no SPARTA simulation executed.
- [x] Completed payload-meshed verification leg `payload_existing_2200c`, 2200 steps, existing `HIAD_payload_meshed_10m_v1.surf` (inner coarse box, not spec payload); run killed at 1600 + SPARTA restart resume from `restart.1600.sparta`; results `surf.*`, `surf_resume.*`, `restart_resume.2200`. Per-payload `f_1[3]` kinetic-energy flux at `surf_resume.2200` for lines 77-80 vs shield:
  - payload max 16673.7, payload mean 5677.94, payload min -5883.0
  - shield max 1522090.0, shield mean 440059.35, shield min -16077.5
  - payload max/shield max ~0.01095; payload mean/shield mean ~0.0129
  - payload inner-box lines receiving kinetic-energy flux; NOT verdict for payload contact at spec payload; not converged; canonical C_PM=0 vs physical-table convention still not reconciled.- [x] Corrected printed inner cavity box dimensions in rendered Figure 4.23 and Chapter 4 provenance and scratch TODO checks: actual printed meshed box inside body at z=0.30 to 0.60 m, r=0.05 to 0.35 m; point-in-polygon verified inside body; rendered z/r swapped claims removed; PDF rebuild VERDICT CLEAN, dash-free.
- [x] Added dedicated Pass-1 vs Pass-2 comparison figure (`figures/pass1_vs_pass2_comparison.png`, generator `figures/make_pass1_vs_pass2_comparison.py`) and three-design 3D geometry with payload figure (`figures/three_design_geometry_3d.png`, generator `figures/make_three_design_geometry_3d.py`) to Chapter 4 with one-line captions and body provenance. Both visually inspected by Image Specialist; Pass-1 vs Pass-2 required 5 correction rounds (unit mixing, hidden normalization, legend/title overlap), 3D required 1 round (payload visibility, ticks, caption spacing). Final visual PASS. Rebuild VERDICT CLEAN, dash-free.
- [x] Six-agent parallel audit sweep of the final report: caption line-count audit (96/96 figure and table captions render on one line, zero source captions >90 visible chars, PASS); figure readability audits across three disjoint batches (43 PNGs; the installed thesis figures with real clipping/label/overlap defects were identified); narrative-coherence audit of Chapters 3-4 (provenance paragraphs attached to the wrong figures, 0.7 'validated optimal' label, 0.5-vs-0.75 grid factor, legacy 188.00 flight target, gamma undefined at first use, physical-vs-canonical C_PM ambiguity); and figure-provenance audit against generators/artifacts (all six sampled PNGs genuine and numerically consistent, but scalloped heat-flux provenance misattributed and one stale 4400 source path). Source-level contradictions fixed locally; figure-layout fixes dispatched to six disjoint generator-owning agents. No numbers changed.
- [x] Fixed all figure-readability and narrative findings from the six-agent audit: the affected figure generators edited and PNGs regenerated (payload masks, legend/caption collisions, clipping, colour-scale notes, tick labels, ν ambiguity, gate/performance number identities, convergence self-reference, TPS labels, grid-independence title) plus all reported .tex provenance/wording corrections. Final verification: build CLEAN (undefined 0, box 0, hard 0), 184/184 captions one rendered line, U+2013=0, U+2014=0, no 4400/188.00/validated-optimal/parity claims. Legacy single-point FR 114.23 / SG 8.65 W/cm^2 cannot be tied to a stated radius from surviving records and are explicitly flagged, not guessed. main.pdf SHA-256 4512455a090e18ac715af93c0a05644e54bdb7dacb941d2d1d7fddab4599993c. Final Image Specialist visual PASS on every regenerated plate, including three correction rounds on grid_independence_qoi.png and surface_pressure_vs_axial.png.

### Remaining open work (operator-noted 2026-12-14)
Items L464, L506, L507, L532, L533, L534, L535 and L536 are the only open items left. They are one dependent chain: a spec-parametrized payload-meshed leg must first be generated and accepted, then the reattachment comparison made, then the reference/Pass-1/Pass-2 style panels redone, then grid/particle/timestep checks repeated, and finally Table 4.8, Figure 4.23, Chapter 3 and all provenance updated with legacy 0.3 x 0.3 box figures removed or relabelled. All eight carry the same blocker: the spec-payload geometry is not correctly inserted inside the shield body; the generated spec surf reads correctly but SPARTA cell marking rejects it. The underlying geometry conflict is that the generated 10 m-nominal body has z_max = 0.932383 m and r_max = 1.543656 m, so a 1:1 payload with h = 1.7 m cannot fit inside it. An operator decision on the payload geometry/scaling is required before any of these eight can proceed; no claim is made in the meantime.

### Sidenote: OpenCode restart cadence (operator-noted 2026-12-14)
OpenCode restarts every 3600 s. Anything that must survive longer than that — in particular the spec-payload DSMC legs, grid/particle/timestep convergence runs and the 2200-step re-runs above — MUST be trackable independently of the OpenCode process and MUST NOT be bound to the session. A process launched in the foreground of the agent session is killed/restarted with the session at the 3600 s boundary, which causes the simulation to restart from scratch rather than resume. Launch such jobs detached, e.g. with `setsid ... > log 2>&1 < /dev/null &` or `nohup ... > log 2>&1 &`, and make them resumable from durable state: write a PID file, a heartbeat (timestamp + current step), a step checkpoints/restart files, and a log/result path into the results tree, so progress can be verified and the job can continue after a restart. Never rely on in-session state or on a foreground shell to hold a long simulation alive.

### Diagnosis of the spec-payload blocker (overnight run)
Root cause found, not guessed: `augment_surf_with_payload()` treated the SECOND column of the 2-D
`.surf` as axial, but SPARTA's axisymmetric deck uses the FIRST column as axial (proved by the
SPARTA-printed surf bounds xlo/xhi 0.000288..0.932383, ylo/yhi 0..1.85 and the -5..9 / 0..3.9375 box).
The payload patch was therefore emitted on the wrong axis, crossed the body surface, and SPARTA aborted
with `Cell type mis-match when marking on self (grid.cpp:1586)` and 152 overlap cells with unmarked corners
(evidence: `results/seeded_ga_iteration2/payload_spec1to1_2200/run.log`). The axis order was corrected and
`placement="auto"` now places the 1:1 payload aft of the aft face because a 1.7 m payload cannot fit inside
a 0.9321 m-deep shield; the surfaces are disjoint. A one-step Docker test on the corrected surf reached particle
creation with `9500 184 117 = cells outside/inside/overlapping surfs` and no marking error.
The full 2200-step leg runs detached under `results/goal_progress/run_spec1to1.sh` (PID file, heartbeat.json,
restart checkpoints); reference and Pass-1 spec legs are queued after it via `queue_legs.sh`. A detached 900 s
monitor writes `results/goal_progress/status.json` / `status.log`, and a 900 s automation steers this session.

### Run status (900 s check)
Pass-2 spec leg at step 600/2200 (14:54:42Z), wrapper PID 75864 alive, 7 surf dumps and
restart.600.sparta present; reference/Pass-1 legs queued behind its DONE marker (queue PID 90630).
`analyze_spec_leg.py` verified on surf.600.out: body mean/max kinetic flux 110.23/208.92 W/cm^2,
payload wall 1.16 W/cm^2. Reattachment-station validation remains genuinely blocked: the 1:1 patch is
a single SPARTA line (no axial resolution) and L_w/h needs the F_r,N correlation that exists only as
a printed figure in the cited thesis; no value was invented. Panel generators now accept SO_SPEC_TREE
and all five edited generators pass py_compile.

### Renderer dry-run (during leg)
`make_pass2_map_pack.py` was run with `SO_SPEC_TREE=<spec1to1_2200>` and `SO_FIG_DIR=figures/spec_panels` against the partial dump (grid_final.out symlinked to grid.1200.out): exit 0, seven panels written (thermal_map_pass2_payload, pass2_knudsen_map, pass2_mesh_panel, pass2_mesh_statistics, pass2_field_panels, thermal_comparison_ref_vs_pass2, thermal_comparison_pass1_vs_pass2). This is a compatibility check only, not final evidence; after DONE the symlink must be repointed to grid.2200.out and all panels regenerated from the final dump.

### Pass-2 spec leg complete (900 s check, 15:22Z)
`results/goal_progress/spec1to1_2200/DONE`: `{"finished_at":"2026-12-14T15:22:09Z","rc":0,"last_restart":"2200","surf_dumps":23}`. Final artifacts `grid.2200.out`, `surf.2200.out`, `restart.2200.sparta` all present. `analyze_spec_leg.py` on surf.2200.out: body mean/max kinetic flux 62.663/143.09 W/cm^2, payload wall 1.357 W/cm^2, 52 positive body cells. The leg used the corrected axis convention and the aft-placed 1:1 payload; no cell-marking abort. Reference and Pass-1 spec legs are starting from the queue, with grid/fnum/timestep variants behind them.

### Reference-leg repair
The first reference spec leg reached particle creation (no cell-marking error) but exited rc=1 with `Cannot open dump file`: its original `in.hiad` directed dumps/restarts to `results/validation_scalloped/`. All three path occurrences were corrected to its own directory, its stale DONE/heartbeat removed, and a detached re-run queued behind Pass-1 (`rerun_reference.sh`, PID 74075). Pass-1's own paths were correct and it is progressing. This is a path defect in the input deck, not a physics or geometry change.

### Post-restart recovery
The OpenCode restart killed the Docker client: Pass-1 exited rc=125 at step 1400 and the `colima` Docker context entry disappeared. Docker was made reachable again with `DOCKER_HOST=unix://$HOME/.colima/default/docker.sock`; both leg runners were patched to use it. A resume deck (`spec_pass1_2200/in_resume.hiad`) was built from `restart.1400.sparta`; its first version wrongly kept `create_particles` and doubled the particle count to 2,693,811, so that container was removed and the line deleted. The corrected resume reads 1,297,865 particles and is running. The orphan container was deleted; grid200 convergence leg is also running.

### Leg completion and staged panels (16:06Z)
Pass-2 DONE rc=0 at step 2200 (23 dumps); Pass-1 final step-2200 artifacts present (`grid.2200.out`, `surf.2200.out`, `restart.2200.sparta`) with analyzer pinned to step 2200: body mean/max 334.347/647.368 W/cm^2, payload wall 2.283 W/cm^2. Pass-1's resumed run overshot after producing valid step-2200 output; it was stopped and the overshoot container removed. Nine Panels were regenerated from final step-2200 dumps into `figures/spec_panels/` via `SO_SPEC_TREE`/`SO_FIG_DIR` (Pass-2 thermal/Knudsen/mesh/field/comparisons, Pass-1 thermal/field); all generators exit 0 and are under visual review. Reference leg restarted at 16:04Z after the Docker-context repair and is progressing.

### Spec-panel layout corrections
Visual review of the nine staged panels found real defects: no key for the pale-grey unsampled mask on the standalone Pass-2 thermal/Knudsen maps, composite plates composed with 9 pt source type that shrank to ~4-5 pt at 0.92\textwidth, and overlapping key/annotation/legend boxes on the optimized thermal panel. `generate_field_panels.py` FONT_PT 9->15 and TITLE_PT 10->16; `make_pass2_map_pack.py` footnotes 7.5->11 pt, subplot titles 8->11 pt, suptitle 9->12 pt, and `one()` now appends FIELD_KEY_TEXT to the two standalone Pass-2 maps. All edited files py_compile clean and every panel re-rendered with exit 0; a second visual check is running. The earlier claim that the optimized panels used old geometry was based on total cell count, which is identical for the spec Pass-1 tree; the check was rerun on geometry.

### Panel reversion (16:45Z)
The font increase to FONT_PT 15 produced new clipping in five of seven staged panels, so it was reverted to the previously accepted FONT_PT 9 / TITLE_PT 10. Shortened key lines were kept (`pale grey = unsampled cells; n = DSMC particles per cell`), composite footnotes returned to 7.5 pt, and all nine staged panels were regenerated with exit 0. A final visual check is running. Reference leg is alive at step 600/2200 (7 dumps, restart.600.sparta), slowed by earlier concurrent MPI jobs; convergence variants are queued behind it with a step-500 resume deck for the fine-grid case.

### Staged spec-panel visual outcome
Image Specialist: 6 of 7 re-checked staged panels PASS with no clipping or overlap after reverting the font increase and shortening keys; the only FAIL was `thermal_map_optimized_fr.png`, whose mask key, payload annotation and legend overlapped. Its annotation was moved to the clear upper-middle, the panel regenerated from the final spec Pass-1 dump (`cells=19321 sampled=15425`, axial span 0.0002..2.6108 m), and a final visual check is running. No old-geometry claim was sustained for either optimized panel.

### All staged spec panels visually PASS
Image Specialist verified all nine staged panels: six passed after the font revert/key shortening, and the last (`thermal_map_optimized_fr.png`) passed after its in-axes key and payload annotation were moved to figure-level footers, leaving only the legend inside the axes. Full key and stats footers, title, colorbar and axis labels are uncut. No old-geometry claim survived pixel checks. Reference leg at step 1100/2200 (12 dumps, DONE absent) at 17:17Z.

### Final visual close-out
`payload_geometry_three_way.png` Image Specialist verdict PASS: panel 1 title `Reference (spec leg)` with closing parenthesis, all nu_tot annotations unclipped, all bottom labels vertically staggered and horizontally disjoint, no clipping. Every regenerated figure and plate now has a visual PASS. Build CLEAN, 184/184 captions one line, dashes zero; main.pdf SHA-256 458c95d4bd66431e3d26d884d2f75439440921e9d250a26dbd22c24c8e339956.

### MPI thread count (operator note)
Use **6 MPI ranks/threads** for SPARTA legs: the `colima` default VM has 6 CPUs. The legacy runners hardcoded `mpirun -np 4`; `run_variant_leg.sh` and `run_spec_leg.sh` now default to `SPARTA_NP=${SPARTA_NP:-6}` (overridable via the environment). A restart checkpoint cannot change rank count: resuming a 4-rank `restart.*.sparta` with 6 ranks aborts with `Restart file used different # of processors` and `Cannot mark grid cells as inside/outside surfs because ghost cells do not exist (grid.cpp:1442)`. To use 6 threads the leg must be restarted from step 0; the refined leg was relaunched that way. Note that the separate `colima-sparta16` profile has only 4 CPUs, so set `SPARTA_NP=4` there.

