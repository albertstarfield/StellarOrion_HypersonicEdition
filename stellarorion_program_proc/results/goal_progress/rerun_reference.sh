#!/bin/bash
set -u
HERE=/Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition/stellarorion_program_proc/results/goal_progress
while [ ! -f "$HERE/spec_pass1_2200/DONE" ]; do sleep 30; done
rm -f "$HERE/spec_reference_2200/DONE"
"$HERE/run_variant_leg.sh" spec_reference_2200 > "$HERE/rerun_reference.log" 2>&1
