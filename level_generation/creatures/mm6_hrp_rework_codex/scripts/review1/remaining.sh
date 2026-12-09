#!/usr/bin/env bash
set -u
d=$(cd "$(dirname "$0")" && pwd); p=$(realpath "$d/../.."); w="$p/work/review1"
run() { name=$1; shift; rc=0; "$@" > "$w/$name.log" 2>&1 || rc=$?; echo "$name $rc" >> "$p/review/review1/live-status.tsv"; }
: > "$p/review/review1/live-status.tsv"
export CREATURE_3D_TOKEN
CREATURE_3D_TOKEN=$(python3 - "$p" <<'PY'
import json,sys
from pathlib import Path
p=Path(sys.argv[1]);local=json.loads((p/'work/lease.json').read_text());lock=json.loads((p.parents[2]/'output/creature_3d_locks/mm6_hrp.json').read_text())
assert local==lock and lock['project']==str(p)
print(local['token'])
PY
)
run reference-grain python3 "$d/fine_score.py" "$w/references"
run final-grain python3 "$d/fine_score.py" "$w/map-audit"
run tier-maps python3 "$d/tiers.py" "$w/param.glb"
run final-poses tools/run_creature_blender.sh level_generation/creatures/mm6_hrp_rework_codex/scripts/review1/poses.py "$w/posed" param
run sheets python3 "$d/score_sheets.py" "$w/signed.glb" "$w/december.glb" "$w/param.glb"
run accepted bash "$d/accepted_checks.sh"
for tier in 556 557 558; do
    run "cross-$tier" python3 "$d/crossings.py" after "$tier" 2 --final
    run "prior-$tier" python3 "$d/crossings.py" before "$tier" 2 --matched
    run "v1-$tier" python3 "$d/crossings.py" signed "$tier" 2 --matched
    for q in 1 3; do run "sun-$tier-$q" python3 "$d/crossings.py" after "$tier" "$q" --shadow --final; done
    run "mobile-$tier" python3 "$d/crossings.py" mobile "$tier" 2 --shadow --final
done
run indoor-confirm python3 "$d/indoor_final.py"
run capture-report python3 "$d/capture_report.py"
run material-final python3 "$d/material_check.py"
run edge-near python3 "$d/crossings.py" after 556 1 --edges near --final
run edge-far python3 "$d/crossings.py" after 556 3 --edges far --final
run capture-final python3 "$d/capture_report.py"
