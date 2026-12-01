#!/usr/bin/env bash
# Pose-aware ladder (Imp copy, mm9_imp_reduce_claude): mpqem.py (half-edge collapse scored over every clip; every output corner is an
# installed GLB vertex) -> reduce_ladder.py (Blender: exact source weights, error over every 3rd frame of every clip, renders) ->
# compare_ladder.py (stop rule: p99 <= 3 mm and max <= 15 mm per metre of height, IoU >= 0.98, SSIM >= 0.93).
# Heavy steps go through output/xeen_model_remake/heavyslot.sh 8. Usage: [SETS=a MP_GROUPS=1:0.7,... MP_MULT=1] run_mp.sh <label> <ratios>
set -euo pipefail
label=$1; R=$2; cd "$(dirname "$0")/.."
HS=/home/pjasicek/github/OpenYAMM/output/xeen_model_remake/heavyslot.sh
BL="$HS 8 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1"
export MP_CHART=${MP_CHART:-1} MP_SEAM_GROUPS=${MP_SEAM_GROUPS:-0,1,2,3,4,5,6,7} MP_GROUPS=${MP_GROUPS:-1:0.7} MP_TEX_MAX=${MP_TEX_MAX:-100} MP_TEX_MEAN=${MP_TEX_MEAN:-45}
$HS 8 ../claude_shared/gltf_venv/bin/python -W ignore scripts/mpqem.py work/before/xeen_beholderbat.glb $R > work/mp_$label.log 2>&1; grep -v "^POSES\|OFFSET\|Unexpected" work/mp_$label.log
REA_INFLUENCES=4 REA_METHOD=texture REA_RATIOS=$R $BL -P scripts/reduce_ladder.py > work/ladder_$label.log 2>&1
REA_HEIGHT_M=${REA_HEIGHT_M:-0.553} python3 scripts/compare_ladder.py > work/compare_$label.log
cp work/ladder.blend work/ladder_$label.blend; cp work/selection.json work/selection_$label.json
cp review/ladder_sheet.png review/ladder_sheet_$label.png
for r in ${R//,/ }; do t=$(python3 -c "print(int(round($r*100)))"); cp work/mp_r$t.npz work/mp_${label}_r$t.npz; cp work/mp_r$t.json work/mp_${label}_r$t.json; done
python3 - "$label" <<'PY'
import json, sys; d = json.load(open(f'work/selection_{sys.argv[1]}.json'))
for t, c in d['ladder'].items(): print(' ', t, c['tris'], 'open', c['open_edges'], 'p99', c['p99_mm'], 'max', c['max_mm'], c.get('worst_at'), 'IoU', c['iou_min'], 'SSIM', c['ssim_mean'], 'PASS' if c['pass'] else 'fail')
PY
