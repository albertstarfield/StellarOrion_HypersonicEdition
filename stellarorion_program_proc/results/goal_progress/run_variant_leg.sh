#!/bin/bash
# Run a prepared convergence-variant deck detached: run_variant_leg.sh NAME
set -u
# Match the colima default VM (6 CPUs) unless overridden.
SPARTA_NP="${SPARTA_NP:-6}"
export DOCKER_HOST=unix://${HOME}/.colima/default/docker.sock
ROOT=/Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition
HERE="$ROOT/stellarorion_program_proc/results/goal_progress"
NAME="$1"; DECK="${2:-in.hiad}"; RUN="$HERE/$NAME"
mkdir -p "$RUN"; [ -f "$RUN/DONE" ] && exit 0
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
  -in "stellarorion_program_proc/results/goal_progress/${NAME}/${DECK}" \
  > "$RUN/run.log" 2>&1
RC=$?
kill "$HB" 2>/dev/null
printf '{"finished_at":"%s","rc":%s,"last_restart":"%s","surf_dumps":%s}\n' \
  "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$RC" \
  "$(ls "$RUN"/restart.*.sparta 2>/dev/null | sed 's/.*restart\.//;s/\.sparta//' | sort -n | tail -1)" \
  "$(ls "$RUN"/surf.*.out 2>/dev/null | wc -l | tr -d ' ')" > "$RUN/DONE"
exit "$RC"
