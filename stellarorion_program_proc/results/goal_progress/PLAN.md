# TODO completion plan (overnight run)

Operator objective: finish `TODO.md`, fix issues, check every 900 s.
Commit/push items L55/L517 stay open by explicit operator choice ("Leave it; no push").

| # | Atomic action | Verification | Status |
|---|---|---|---|
| 1 | Launch detached 900 s monitor | `status.json` tick >=1, PID alive via `ps` | DONE |
| 2 | Diagnose why SPARTA rejects the spec-payload surf (cell marking) | `payload_spec1to1_2200/run.log`: `Cell type mis-match when marking on self (grid.cpp:1586)`, 152 overlap cells with unmarked corners | DONE |
| 3 | Fix payload geometry/axis convention so SPARTA accepts it | `augment_surf_with_payload` axis order corrected (first column axial); auto aft placement x=1.0824..2.7824 m, body ends x=0.9321 m; 1-step Docker test reports `9500 184 117 = cells outside/inside/overlapping surfs` and creates 985845 particles | DONE |
| 4 | Run the spec-payload 2200-step legs detached with heartbeat/PID | Pass-2 DONE rc=0 at 15:22:09Z (restart.2200.sparta, surf.2200.out, grid.2200.out); Pass-1 running; reference first attempt rc=1 because its deck's dump paths pointed to results/validation_scalloped, paths corrected and re-run queued behind Pass-1 (PID 74075) | RUNNING |
| 5 | Compare modelled L_w/h with observed reattachment | BLOCKED: payload wall is one SPARTA line (no axial station) and the model needs F_r,N, available only as a printed figure; reported honestly, no validation claimed | BLOCKED |
| 6 | Regenerate reference/Pass-1/Pass-2 thermal, field, Knudsen, mesh panels | generators now accept SO_SPEC_TREE and compile clean; awaits DONE + final dumps | OPEN |
| 7 | Re-run grid, particle, timestep checks on spec legs | check outputs recorded | OPEN |
| 8 | Update Table 4.8, Figure 4.23, Ch3 and provenance; remove/relabel legacy 0.3x0.3 boxes | build CLEAN, captions one line, dashes zero | OPEN |
| 9 | Update `TODO.md` with per-item evidence; leave only operator-blocked items open | counts + evidence lines | OPEN |

Every long job must be launched detached (`nohup`/`setsid`) with PID, heartbeat,
log and restart checkpoints in `results/goal_progress/`, never bound to the session.
