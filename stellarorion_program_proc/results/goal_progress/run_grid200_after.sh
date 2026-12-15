#!/bin/bash
set -u
HERE=/Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition/stellarorion_program_proc/results/goal_progress
while [ ! -f "$HERE/CONVERGENCE_DONE" ]; do sleep 60; done
rm -f "$HERE/spec_grid200/DONE"
"$HERE/run_variant_leg.sh" spec_grid200 in_resume.hiad
echo done > "$HERE/GRID200_DONE"
