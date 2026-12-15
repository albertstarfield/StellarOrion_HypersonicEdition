#!/bin/bash
# Wait for the nominal legs, then run grid/fnum/timestep variants sequentially.
set -u
HERE=/Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition/stellarorion_program_proc/results/goal_progress
while [ ! -f "$HERE/QUEUE_DONE" ]; do sleep 60; done
for v in spec_grid200 spec_fnum_half spec_dt_half; do
  "$HERE/run_variant_leg.sh" "$v"
done
echo done > "$HERE/CONVERGENCE_DONE"
