#!/bin/bash
# Wait for the Pass-2 spec leg, then run reference and Pass-1 spec legs sequentially.
set -u
HERE=/Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition/stellarorion_program_proc/results/goal_progress
while [ ! -f "$HERE/spec1to1_2200/DONE" ]; do
  sleep 60
done
"$HERE/run_spec_leg.sh" reference \
  "$HERE/HIAD_spec_payload_1to1_reference.surf" \
  /Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition/stellarorion_program_proc/results/00_reference
"$HERE/run_spec_leg.sh" pass1 \
  "$HERE/HIAD_spec_payload_1to1_pass1.surf" \
  /Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition/stellarorion_program_proc/results/seeded_ga_campaign/elite1_seed42
echo done > "$HERE/QUEUE_DONE"
