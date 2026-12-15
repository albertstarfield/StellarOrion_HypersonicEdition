#!/bin/bash
set -u
export DOCKER_HOST=unix://${HOME}/.colima/default/docker.sock
HERE=/Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition/stellarorion_program_proc/results/goal_progress
for d in spec_fnum_half spec_dt_half spec_grid200; do rm -f "$HERE/$d/DONE" "$HERE/$d/heartbeat.json"; done
"$HERE/run_variant_leg.sh" spec_fnum_half in_resume.hiad
"$HERE/run_variant_leg.sh" spec_dt_half in.hiad
"$HERE/run_variant_leg.sh" spec_grid200 in_resume.hiad
echo done > "$HERE/CONVERGENCE_DONE2"
