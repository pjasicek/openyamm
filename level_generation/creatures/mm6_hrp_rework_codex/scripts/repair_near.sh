#!/usr/bin/env bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
cd "$repo"
for attempt in 1 2; do
    A10_WING_RATIO=.832 python3 "$p/scripts/geometry.py"
    python3 "$p/scripts/extreme_lock.py"
    A10_WING_RATIO=.832 python3 "$p/scripts/geometry.py"
    python3 "$p/scripts/lod_checks.py" --geometry-only
    cp "$p/work/geometry-trial.json" "$p/work/locked-$attempt.json"
    if python3 -c "import json;r=json.load(open('$p/work/geometry-trial.json'));assert max(q['max_mm'] for q in r)<=34 and max(q['p99_mm'] for q in r)<=6.8"; then break; fi
done
tools/run_creature_blender.sh level_generation/creatures/mm6_hrp_rework_codex/scripts/charts.py 0 finish
if ! python3 "$p/scripts/wing_frag.py"; then
    cp "$p/work/chart2_2.npy" "$p/work/wing2-previous.npy"
    cp "$p/review/chart2_2.json" "$p/work/wing2-previous.json"
    ok=false
    for variant in wing1 wing2; do
        tools/run_creature_blender.sh level_generation/creatures/mm6_hrp_rework_codex/scripts/charts.py 2 "$variant"
        if python3 "$p/scripts/wing_frag.py"; then ok=true; break; fi
    done
    if ! $ok; then
        cp "$p/work/wing2-previous.npy" "$p/work/chart2_2.npy"
        cp "$p/work/wing2-previous.json" "$p/review/chart2_2.json"
    fi
fi
