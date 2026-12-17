#!/usr/bin/env bash
# R-route gates for one rob_* project: winding, texture quality, reduction UV audit, shared gates and the arm and hand
# gate on the candidate AND on the installed base (mesh, skin and clips are the base's: rows must match), viewer check.
# Usage: final_gates.sh <project dir> <token> <base glb> <family>. Logs in <project>/review/gates/final/.
P=$1; T=$2; BASE=$3; F=$4
R=/home/pjasicek/github/OpenYAMM
G=$P/review/gates/final
mkdir -p $G/base $G/cand
cd $P
sha256sum export/rob_$F.glb $BASE > $G/sha256.txt
python3 $R/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py export/rob_$F.glb > $G/winding.log 2>&1
echo "winding rc $?"
python3 ../claude_shared/texture_quality.py export/rob_$F.glb --json $G/texq.json > $G/texq.log 2>&1
echo "texq rc $?"
timeout 1500 python3 ../claude_shared/reduction_uv_audit.py export/rob_$F.glb export/rob_$F.glb \
    --json $G/reduction_uv.json > $G/reduction_uv.log 2>&1
echo "reduction_uv rc $?"
timeout 1500 python3 scripts/arm_hand_gate.py export/rob_$F.glb $G/cand/arm_hand.json --side L=_L_ --side R=_R_ \
    > $G/cand/arm_hand.log 2>&1
timeout 1500 python3 scripts/arm_hand_gate.py $BASE $G/base/arm_hand.json --side L=_L_ --side R=_R_ \
    > $G/base/arm_hand.log 2>&1
echo "arm_hand done"
cd $R
for W in cand base; do
    GLB=$P/export/rob_$F.glb; [ $W = base ] && GLB=$BASE
    tools/run_creature_blender.sh --token $T level_generation/creatures/$(basename $P)/scripts/gates_blender.py \
        $GLB --config $P/gates.json --out $G/$W/shared > $G/$W/shared.log 2>&1
    echo "shared $W rc $?"
done
timeout 600 node level_generation/creatures/claude_shared/check_viewer.mjs \
    http://127.0.0.1:8912/level_generation/creatures/$(basename $P)/review/viewer/ 300 > $G/check_viewer.log 2>&1
echo "viewer check rc $?"
