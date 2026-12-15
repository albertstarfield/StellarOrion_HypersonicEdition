#!/bin/bash
# Wait for the nominal legs, then analyse final dumps and render final panels.
# Detached from the agent session; every step is logged to finalize.log.
set -u
ROOT=/Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition
HERE="$ROOT/stellarorion_program_proc/results/goal_progress"
V="$ROOT/stellarorion_program_proc/venv_validation/bin/python3"
LOG="$HERE/finalize.log"
: > "$LOG"

while [ ! -f "$HERE/QUEUE_DONE" ]; do
  echo "$(date -u +%FT%TZ) waiting for nominal legs" >> "$LOG"
  sleep 60
done

for leg in spec1to1_2200 spec_reference_2200 spec_pass1_2200; do
  [ -f "$HERE/$leg/grid.2200.out" ] || { echo "ERROR no final grid for $leg" >> "$LOG"; continue; }
  ln -sf grid.2200.out "$HERE/$leg/grid_final.out"
  "$V" "$HERE/analyze_spec_leg.py" "$HERE/$leg" >> "$LOG" 2>&1
done
"$V" "$HERE/compare_spec_legs.py" "$HERE" >> "$LOG" 2>&1
"$HERE/render_spec_panels.sh" >> "$LOG" 2>&1
echo done > "$HERE/FINALIZE_DATA_DONE"
echo "$(date -u +%FT%TZ) finalize data complete" >> "$LOG"
