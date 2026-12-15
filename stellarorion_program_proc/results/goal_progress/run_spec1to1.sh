#!/bin/bash
# Detached spec-payload 1:1 DSMC leg. Never bound to the OpenCode session.
# Restarts are available from restart.*.sparta; status is written to heartbeat.json.
set -u
ROOT=/Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition
HERE="$ROOT/stellarorion_program_proc/results/goal_progress"
RUN="$HERE/spec1to1_2200"
mkdir -p "$RUN"

# Fresh inputs unless a restart checkpoint exists.
if [ ! -f "$RUN/restart.100.sparta" ]; then
  cp "$HERE/HIAD_spec_payload_1to1_fixed.surf" "$RUN/HIAD_custom.surf"
  cp "$ROOT/stellarorion_program_proc/results/grid_independence/level_3/air.species" "$RUN/"
  cp "$ROOT/stellarorion_program_proc/results/grid_independence/level_3/air.vss" "$RUN/"
  cp "$ROOT/stellarorion_program_proc/results/grid_independence/level_3/air.react" "$RUN/"
  "$ROOT/stellarorion_program_proc/venv_validation/bin/python3" - "$RUN" <<'PY'
import sys
from pathlib import Path
src = Path('/Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition/stellarorion_program_proc/results/seeded_ga_iteration2/payload_spec1to1_2200/in.hiad')
run = Path(sys.argv[1])
pre = 'stellarorion_program_proc/results/goal_progress/spec1to1_2200/'
t = src.read_text(errors='replace')
t = t.replace('results/seeded_ga_iteration2/payload_spec1to1_2200/', pre)
for f in ('air.species', 'air.vss', 'air.react', 'HIAD_custom.surf'):
    t = t.replace(f, pre + f)
(run / 'in.hiad').write_text(t)
PY
fi

echo "$$" > "$RUN/pid"
(
  while [ ! -f "$RUN/DONE" ]; do
    step=$(ls "$RUN"/restart.*.sparta 2>/dev/null | sed 's/.*restart\.//;s/\.sparta//' | sort -n | tail -1)
    printf '{"at":"%s","pid":%s,"last_restart":"%s","surf_dumps":%s}\n' \
      "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$$" "${step:-none}" \
      "$(ls "$RUN"/surf.*.out 2>/dev/null | wc -l | tr -d ' ')" > "$RUN/heartbeat.json"
    sleep 60
  done
) &
HB=$!

docker --context colima run --rm --shm-size 2g -v "$ROOT:/app" --workdir /app \
  -e IN_DOCKER=1 -e PYTHONUNBUFFERED=1 -e DOCKER_WORKDIR=/app \
  -e SPARTA_GPU=0 -e OMP_NUM_THREADS=1 stellarorion/sparta \
  mpirun --allow-run-as-root --oversubscribe -np 4 spa \
  -in stellarorion_program_proc/results/goal_progress/spec1to1_2200/in.hiad \
  > "$RUN/run.log" 2>&1
RC=$?
kill "$HB" 2>/dev/null
printf '{"finished_at":"%s","rc":%s,"last_restart":"%s","surf_dumps":%s}\n' \
  "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$RC" \
  "$(ls "$RUN"/restart.*.sparta 2>/dev/null | sed 's/.*restart\.//;s/\.sparta//' | sort -n | tail -1)" \
  "$(ls "$RUN"/surf.*.out 2>/dev/null | wc -l | tr -d ' ')" > "$RUN/DONE"
exit "$RC"
