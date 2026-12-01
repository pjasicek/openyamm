#!/usr/bin/env bash
# Pose-aware ladder (Markel copy): mpqem.py (half-edge collapse scored over every clip at 10 Hz, every vertex an installed
# vertex, chart/audit/normal/texture guards) -> reduce_ladder.py (exact source weights, error over every 3rd frame of
# every clip, renders) -> compare_ladder.py (stop rule). One Blender at a time (work/blender.lock).
# Usage: [SETS=a MP_GROUPS=2:0.55,...] run_mp.sh <label> <ratios>    (env MODEL=xeen_orc NODE=Orc HEIGHT=1.55)
set -euo pipefail
label=$1; R=$2; cd "$(dirname "$0")/.."
MODEL=${MODEL:-xeen_orc}; export MP_NODE=${NODE:-Orc}
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
BL="flock ../xeen_orc_reduce_claude/work/blender.lock scripts/cap.sh /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1"
export MP_TEX_MAX=${MP_TEX_MAX:-100} MP_TEX_MEAN=${MP_TEX_MEAN:-45} MP_CHART=${MP_CHART:-1} MP_AUDIT=${MP_AUDIT:-1} MP_NRM=${MP_NRM:-1} MP_W5=${MP_W5:-4}
scripts/cap.sh $G -W ignore scripts/mpqem.py work/before/$MODEL.glb $R > work/mp_$label.log; grep -v "^POSES\|OFFSET" work/mp_$label.log
REA_INFLUENCES=4 REA_METHOD=texture REA_RATIOS=$R $BL -P scripts/reduce_ladder.py > work/ladder_$label.log 2>&1
REA_HEIGHT_M=${HEIGHT:-1.55} python3 scripts/compare_ladder.py > work/compare_$label.log
cp work/ladder.json work/ladder_$label.json; cp work/selection.json work/selection_$label.json
cp review/ladder_sheet.png review/ladder_sheet_$label.png
for r in ${R//,/ }; do t=$(python3 -c "print(int(round($r*100)))"); cp work/mp_r$t.npz work/mp_${label}_r$t.npz; cp work/mp_r$t.json work/mp_${label}_r$t.json; done
python3 - "$label" <<'PY'
import json, sys; d = json.load(open(f'work/selection_{sys.argv[1]}.json'))
for t, c in d['ladder'].items(): print(' ', t, c['tris'], 'open', c['open_edges'], 'p99', c['p99_mm'], 'max', c['max_mm'], c.get('worst_at'), 'IoU', c['iou_min'], 'SSIM', c['ssim_mean'], 'PASS' if c['pass'] else 'fail')
PY
