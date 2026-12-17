#!/usr/bin/env bash
# T2R face graft: the head-penetration gate at every key of every clip, in three parallel parts, merged into
# review/face_graft/gate_clips.json (log gate_clips.log). Pure numpy (no Blender).
# Usage: face_gate_all.sh [lod1]   (lod1: the LOD1 face against Monk_LOD1, into gate_clips_lod1.json/.log)
set -uo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude
S=$P/scripts
R=$P/review/face_graft
W=/tmp/claude-1000/s/074003788723/scratchpad
X=()
SUF=
if [ "${1:-}" = lod1 ]; then
    X=($P/work/face_graft_lod1.npz --mesh 1 --labels $P/work/face_piece_labels_lod1.npy)
    SUF=_lod1
fi
timeout 3600 python3 $S/face_gate.py "${X[@]}" --clip Death --clip Fidget --clip Hit \
    --out $W/gate${SUF}_p1.json > $W/gate${SUF}_p1.log 2>&1 &
p1=$!
timeout 3600 python3 $S/face_gate.py "${X[@]}" --no-bind --clip Standing --clip Attack --clip Run2 --clip Dead \
    --out $W/gate${SUF}_p2.json > $W/gate${SUF}_p2.log 2>&1 &
p2=$!
timeout 3600 python3 $S/face_gate.py "${X[@]}" --no-bind --clip Cast --clip Running --clip Walking --clip Walk2 \
    --out $W/gate${SUF}_p3.json > $W/gate${SUF}_p3.log 2>&1 &
p3=$!
wait $p1 $p2 $p3
cat $W/gate${SUF}_p1.log $W/gate${SUF}_p2.log $W/gate${SUF}_p3.log > $R/gate_clips${SUF}.log
python3 $S/face_gate_merge.py $R/gate_clips${SUF}.json $W/gate${SUF}_p1.json $W/gate${SUF}_p2.json \
    $W/gate${SUF}_p3.json | tee -a $R/gate_clips${SUF}.log
