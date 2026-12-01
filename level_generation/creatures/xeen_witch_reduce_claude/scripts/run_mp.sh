#!/usr/bin/env bash
# Pose-aware ladder (mm9_annud_reduce_claude route): mpqem.py (half-edge collapse scored over every clip, exact source vertices)
# -> reduce_ladder.py (exact source weights, two-way error over every 3rd frame of every clip, renders) -> compare_ladder.py.
# Every heavy step through the model-remake slot wrapper. Usage: [SETS=a MP_GROUPS=1:0.6,...] scripts/run_mp.sh <label> <ratios>
set -euo pipefail
label=$1; R=$2; cd "$(dirname "$0")/.."
HS=/home/pjasicek/github/OpenYAMM/output/xeen_model_remake/heavyslot.sh
BL="$HS 8 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1"
G=../claude_shared/gltf_venv/bin/python
export MP_NODE=${MP_NODE:-Witch} MP_TEX_MAX=${MP_TEX_MAX:-100} MP_TEX_MEAN=${MP_TEX_MEAN:-45} MP_AUDIT=${MP_AUDIT:-1} MP_W5=${MP_W5:-4}
GLB=${GLB:-work/before/xeen_witch.glb}
$HS 8 $G -W ignore scripts/mpqem.py $GLB $R > work/mp_$label.log 2>&1; grep -v "^POSES\|OFFSET\|Unexpected" work/mp_$label.log
REA_INFLUENCES=4 REA_METHOD=texture REA_RATIOS=$R REA_PROTECT=${REA_PROTECT:-B_Head} $BL -P scripts/reduce_ladder.py > work/ladder_$label.log 2>&1
REA_HEIGHT_M=${REA_HEIGHT_M:-1.84} $G -W ignore scripts/compare_ladder.py > work/compare_$label.log
cp work/ladder.blend work/ladder_$label.blend; cp work/selection.json work/selection_$label.json
cp review/ladder_sheet.png review/ladder_sheet_$label.png
for r in ${R//,/ }; do t=$(python3 -c "print(int(round($r*100)))"); cp work/mp_r$t.npz work/mp_${label}_r$t.npz; cp work/mesh_r$t.npz work/mesh_${label}_r$t.npz; done
python3 - "$label" <<'PY'
import json, sys; d = json.load(open(f'work/selection_{sys.argv[1]}.json'))
for t, c in d['ladder'].items(): print(' ', t, c['tris'], 'open', c['open_edges'], 'p99', c['p99_mm'], 'max', c['max_mm'], c.get('worst_at'), 'IoU', c['iou_min'], 'SSIM', c['ssim_mean'], 'PASS' if c['pass'] else 'fail')
PY
