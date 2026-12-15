#!/bin/bash
set -u
HERE=/Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition/stellarorion_program_proc/results/goal_progress
while [ ! -f "$HERE/spec_reference_2200/DONE" ]; do sleep 60; done
"$HERE/run_variant_leg.sh" spec_grid200 in_resume.hiad
"$HERE/run_variant_leg.sh" spec_fnum_half in.hiad
"$HERE/run_variant_leg.sh" spec_dt_half in.hiad
echo done > "$HERE/CONVERGENCE_DONE"
