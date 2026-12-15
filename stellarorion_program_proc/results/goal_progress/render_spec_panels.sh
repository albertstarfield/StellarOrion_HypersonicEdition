#!/bin/bash
# Render spec-payload panels into a staging directory; never overwrites thesis figures.
set -u
ROOT=/Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition
HERE="$ROOT/stellarorion_program_proc/results/goal_progress"
V="$ROOT/stellarorion_program_proc/venv_validation/bin/python3"
FIG="$ROOT/ProgressReport/CurrentThesisFinalReport/figures"
STAGE="$FIG/spec_panels"
mkdir -p "$STAGE"

for leg in spec1to1_2200 spec_reference_2200 spec_pass1_2200; do
  [ -f "$HERE/$leg/DONE" ] || { echo "skip $leg: no DONE"; continue; }
  final="$HERE/$leg/grid.2200.out"
  [ -f "$final" ] || { echo "ERROR $leg: no grid.2200.out"; continue; }
  [ -f "$HERE/$leg/grid_final.out" ] || ln -s grid.2200.out "$HERE/$leg/grid_final.out"
done

if [ -f "$HERE/spec_reference_2200/DONE" ]; then
  SO_SPEC_TREE="$HERE/spec_reference_2200" SO_FIG_DIR="$STAGE" \
    "$V" "$FIG/make_reference_thermal_map.py" >> "$HERE/render.log" 2>&1
  SO_SPEC_TREE="$HERE/spec_reference_2200" SO_FIG_DIR="$STAGE" \
    "$V" "$FIG/make_reference_field_panels.py" >> "$HERE/render.log" 2>&1
fi
if [ -f "$HERE/spec_pass1_2200/DONE" ]; then
  SO_SPEC_TREE="$HERE/spec_pass1_2200" SO_FIG_DIR="$STAGE" \
    "$V" "$FIG/make_optimized_thermal_map.py" >> "$HERE/render.log" 2>&1
  SO_SPEC_TREE="$HERE/spec_pass1_2200" SO_FIG_DIR="$STAGE" \
    "$V" "$FIG/make_optimized_field_panels.py" >> "$HERE/render.log" 2>&1
fi
if [ -f "$HERE/spec1to1_2200/DONE" ]; then
  SO_SPEC_TREE="$HERE/spec1to1_2200" SO_FIG_DIR="$STAGE" \
    "$V" "$FIG/make_pass2_map_pack.py" >> "$HERE/render.log" 2>&1
fi
echo "staging complete: $STAGE" >> "$HERE/render.log"
