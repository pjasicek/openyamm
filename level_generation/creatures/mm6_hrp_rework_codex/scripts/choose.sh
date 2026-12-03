#!/usr/bin/env bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
cd "$p"
for ratio in .832 .88 .925; do
    A10_WING_RATIO=$ratio python3 scripts/geometry.py
    python3 scripts/lod_checks.py --geometry-only
    cp work/geometry-trial.json "work/trial-${ratio}.json"
    if python3 -c "import json;r=json.load(open('work/geometry-trial.json'));assert max(q['p99_mm'] for q in r)<=6.8 and max(q['max_mm'] for q in r)<=34 and min(q['min_iou'] for q in r)>=.98"; then break; fi
done
python3 scripts/frag_limit.py
bash scripts/finish_rig.sh
