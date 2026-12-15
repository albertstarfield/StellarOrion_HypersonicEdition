#!/bin/bash
# Resume paired cores-6 checkpoint from disk. Does NOT kill another run.
set -u
REPO=/Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition/stellarorion_program_proc
cd "$REPO"
export DOCKER_HOST=unix:///Users/albertstarfield/.colima/default/docker.sock
export DOCKER_CONTEXT=colima
export STELLARORION_PYTHON=$PWD/venv_validation/bin/python3
SURF=results/seeded_ga_iteration2/HIAD_payload_meshed_10m_v1.surf
D1=results/seeded_ga_iteration2/payload_clean_20261209_c6_2200
D2=results/seeded_ga_iteration2/payload_clean_4400_20261209_c6

say(){ echo "[resume_paired_c6] $*"; }

if ps aux | grep -E 'bin/main|spa_' | grep -v grep >/dev/null 2>&1; then
  say "another simulation appears to be running; not launching"; ps aux | grep -E 'bin/main|spa_' | grep -v grep | head -5; exit 2
fi
if [ -f main.lock ]; then
  if command -v lsof >/dev/null 2>&1 && lsof main.lock >/dev/null 2>&1; then
    say "main.lock held; not launching"; lsof main.lock; exit 2
  fi
  say "removing stale main.lock (no process check failed / no lsof match)"; rm -f main.lock
fi

mkdir -p "$D1" "$D2"

if [ ! -s "$D1/validation_timeseries.csv" ] || [ ! -s "$D1/validation_pipeline_output/unified_comparison_data.json" ]; then
  say "running D1 2200"
  bin/main --validate --headless --surf-file "$SURF" \
    --diameter 10.0 --nose 1.833333 --tradius 0.05 --angle 40.0 --skin scalloped \
    --steps 2200 --grid-factor 0.5 --cores 6 --fnum 3.5e19 \
    --results-dir "$D1" > "$D1/run.log" 2>&1
fi

if [ ! -s "$D2/validation_timeseries.csv" ] || [ ! -s "$D2/validation_pipeline_output/unified_comparison_data.json" ]; then
  say "running D2 4400"
  bin/main --validate --headless --surf-file "$SURF" \
    --diameter 10.0 --nose 1.833333 --tradius 0.05 --angle 40.0 --skin scalloped \
    --steps 4400 --grid-factor 0.5 --cores 6 --fnum 3.5e19 \
    --results-dir "$D2" > "$D2/run.log" 2>&1
fi

say "both outputs present? verifying"
ls -la "$D1/validation_timeseries.csv" "$D1/validation_pipeline_output/unified_comparison_data.json" "$D2/validation_timeseries.csv" "$D2/validation_pipeline_output/unified_comparison_data.json"
