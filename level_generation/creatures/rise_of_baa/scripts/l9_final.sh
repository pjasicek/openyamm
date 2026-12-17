#!/usr/bin/env bash
# Lane L9: final build and gates of an R family candidate (the troll's work/final_build.sh + final_gates.sh made
# generic). Run through heavyslot.sh 16. Logs in <project>/review/gates/final/ and <project>/work/final.log.
#   l9_final.sh <family> <L side token> <R side token> [<tier>=<prop glb> ...]
#   e.g. l9_final.sh wraith _L_ _R_ a=export/rob_wraith_dagger.glb b=... c=...
# Steps: pre-repair copy of export/rob_<family>.glb, far-LOD repair (lod_repair_claude/scripts/repair.py, fallback
# ladder), fix_variant_maps.py --all, export, viewer, winding, texture_quality, lod_check, reduction_uv_audit and
# arm_hand_gate (candidate and base), shared gates (candidate and base), check_viewer.
# SKIP_REPAIR=1: gates only, on the current export (a far-LOD fix made by hand).
# REPAIR_ONLY=1: the far-LOD repair and export only, no gates.
set -u
fam=$1; LT=$2; RT=$3; shift 3
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures
P=$C/rob_${fam}_claude
L=$C/lod_repair_claude
G=$P/review/gates/final
mkdir -p $G $P/work/before
BASE=$P/base/$(python3 -c "import json;print(json.load(open('$P/rob.json'))['base_stem'])").glb
if [[ -z "${SKIP_REPAIR:-}" ]]; then
cp $P/export/rob_${fam}.glb $P/work/before/rob_${fam}_pre_lodrepair.glb
export LOD_REPAIR_RUN=rob_${fam}_$(date +%Y%m%d_%H%M%S)
export LOD_REPAIR_PYTHON=$L/venv/bin/python
echo "RUN $LOD_REPAIR_RUN"
python3 $L/scripts/repair.py --source $P/work/before/rob_${fam}_pre_lodrepair.glb rob_${fam} | tail -2
D=$L/work/$LOD_REPAIR_RUN/rob_${fam}
STEP=$(python3 -c "import json;r=json.load(open('$D/result.json'));print(r['chosen'])")
echo "STEP $STEP"
$L/venv/bin/python $L/scripts/fix_variant_maps.py $D/$STEP.glb $P/work/rob_${fam}_lodfix.glb --all \
    --param $D/$STEP.built.glb > $P/work/fix_variant_maps.log 2>&1 || { tail -20 $P/work/fix_variant_maps.log; exit 1; }
tail -1 $P/work/fix_variant_maps.log | cut -c1-200
if [[ -f $P/scripts/corpse_fix.sh ]]; then   # audit lane F2: Death/Dead corpse keys after the repair
    bash $P/scripts/corpse_fix.sh $P/work/rob_${fam}_lodfix.glb $P/export/rob_${fam}.glb
else
    cp $P/work/rob_${fam}_lodfix.glb $P/export/rob_${fam}.glb
fi
else echo "SKIP_REPAIR: gates on the current export"; fi
if [[ -n "${REPAIR_ONLY:-}" ]]; then echo "REPAIR_ONLY: export written, no gates"; exit 0; fi
sha256sum $P/export/*.glb > $G/sha256.txt
cd $P
python3 scripts/viewer_rob.py export/rob_${fam}.glb "$@" > $G/viewer.log 2>&1
echo "viewer rc $?"
W=$R/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py
: > $G/winding.log
for g in export/*.glb; do python3 $W $g >> $G/winding.log 2>&1; done
python3 ../claude_shared/texture_quality.py export/rob_${fam}.glb --json $G/texq.json > $G/texq.log 2>&1
timeout 1200 python3 scripts/lod_check.py export/rob_${fam}.glb > $G/lod_check.log 2>&1
timeout 1500 python3 ../claude_shared/reduction_uv_audit.py export/rob_${fam}.glb export/rob_${fam}.glb \
    --json $G/reduction_uv.json > $G/reduction_uv.log 2>&1
timeout 1500 python3 ../claude_shared/reduction_uv_audit.py $BASE $BASE > $G/reduction_uv_base.log 2>&1
timeout 1500 python3 scripts/arm_hand_gate.py export/rob_${fam}.glb $G/arm_hand.json --side "L=$LT" --side "R=$RT" \
    > $G/arm_hand.log 2>&1
timeout 1500 python3 scripts/arm_hand_gate.py $BASE $G/arm_hand_base.json --side "L=$LT" --side "R=$RT" \
    > $G/arm_hand_base.log 2>&1
echo "checks done"
cd $R
level_generation/creatures/claude_shared/gates/run_gates.sh $P/export/rob_${fam}.glb --config $P/gates.json \
    --out $G/shared > $G/shared.log 2>&1
level_generation/creatures/claude_shared/gates/run_gates.sh $BASE --config $P/gates.json \
    --out $G/shared_base > $G/shared_base.log 2>&1
echo "shared gates done"
timeout 600 node level_generation/creatures/claude_shared/check_viewer.mjs \
    http://127.0.0.1:8912/level_generation/creatures/rob_${fam}_claude/review/viewer/ 300 > $G/check_viewer.log 2>&1
echo "viewer check rc $?"
