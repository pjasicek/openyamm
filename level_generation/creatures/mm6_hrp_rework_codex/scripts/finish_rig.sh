#!/usr/bin/env bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
cd "$repo"
if ! python3 -c "import json;r=json.load(open('$p/work/geometry-trial.json'));assert max(q['max_mm'] for q in r)<=34"; then
    for attempt in 1 2; do
        A10_WING_RATIO=.832 python3 "$p/scripts/geometry.py"
        python3 "$p/scripts/extreme_lock.py"
        A10_WING_RATIO=.832 python3 "$p/scripts/geometry.py"
        python3 "$p/scripts/lod_checks.py" --geometry-only
        cp "$p/work/geometry-trial.json" "$p/work/locked-$attempt.json"
        if python3 -c "import json;r=json.load(open('$p/work/geometry-trial.json'));assert max(q['max_mm'] for q in r)<=34 and max(q['p99_mm'] for q in r)<=6.8"; then break; fi
    done
fi
tools/run_creature_blender.sh level_generation/creatures/mm6_hrp_rework_codex/scripts/charts.py 0 2 3 finish
python3 "$p/scripts/paint.py"
python3 "$p/scripts/fit.py" "$p/work/repainted.glb" --uncorrected
python3 "$p/scripts/clearance.py"
python3 "$p/scripts/fit.py" "$p/work/repainted.glb"
python3 "$p/scripts/continuity.py"
python3 "$p/../claude_shared/motion_audit.py" "$p/export/mm6_hrp.glb" --out "$p/review/motion/after"
python3 "$p/scripts/arm_hand_gate.py" "$p/export/mm6_hrp.glb" "$p/review/motion/arms.json" --side L=L --side R=R --forearm ForeArm --arm-names Shoulder,Arm,Hand,Finger --exact
