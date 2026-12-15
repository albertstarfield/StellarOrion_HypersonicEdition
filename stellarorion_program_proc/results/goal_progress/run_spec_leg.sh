#!/bin/bash
# Detached spec-payload leg: run_spec_leg.sh NAME SURF SOURCE_RUN_DIR
# NAME is a short label; SURF is the augmented surf; SOURCE_RUN_DIR supplies in.hiad.
set -u
# Match the colima default VM (6 CPUs) unless overridden.
SPARTA_NP="${SPARTA_NP:-6}"
export DOCKER_HOST=unix://${HOME}/.colima/default/docker.sock
ROOT=/Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition
HERE="$ROOT/stellarorion_program_proc/results/goal_progress"
NAME="$1"; SURF="$2"; SRC="$3"
RUN="$HERE/spec_${NAME}_2200"
mkdir -p "$RUN"
[ -f "$RUN/DONE" ] && exit 0

cp "$SURF" "$RUN/HIAD_custom.surf"
for f in air.species air.vss air.react; do
  cp "$ROOT/stellarorion_program_proc/results/grid_independence/level_3/$f" "$RUN/"
done
"$ROOT/stellarorion_program_proc/venv_validation/bin/python3" - "$SRC" "$RUN" "$NAME" <<'PY'
import sys
from pathlib import Path
src_run, run, name = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
t = (src_run / 'in.hiad').read_text(errors='replace')
pre = f'stellarorion_program_proc/results/goal_progress/spec_{name}_2200/'
srcdir = str(src_run).split('/stellarorion_program_proc/')[-1] + '/'
t = t.replace(srcdir, pre)
for f in ('air.species', 'air.vss', 'air.react', 'HIAD_custom.surf'):
    t = t.replace(f, pre + f)
(run / 'in.hiad').write_text(t)
PY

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
docker run --rm --shm-size 2g -v "$ROOT:/app" --workdir /app \
  -e IN_DOCKER=1 -e PYTHONUNBUFFERED=1 -e DOCKER_WORKDIR=/app \
  -e SPARTA_GPU=0 -e OMP_NUM_THREADS=1 stellarorion/sparta \
  mpirun --allow-run-as-root --oversubscribe -np "$SPARTA_NP" spa \
  -in "stellarorion_program_proc/results/goal_progress/spec_${NAME}_2200/in.hiad" \
  > "$RUN/run.log" 2>&1
RC=$?
kill "$HB" 2>/dev/null
printf '{"finished_at":"%s","rc":%s,"last_restart":"%s","surf_dumps":%s}\n' \
  "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$RC" \
  "$(ls "$RUN"/restart.*.sparta 2>/dev/null | sed 's/.*restart\.//;s/\.sparta//' | sort -n | tail -1)" \
  "$(ls "$RUN"/surf.*.out 2>/dev/null | wc -l | tr -d ' ')" > "$RUN/DONE"
exit "$RC"
