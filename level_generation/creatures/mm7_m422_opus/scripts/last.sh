#!/bin/bash
# last.sh: far levels, candidate, every gate on the exported GLB, then the game pictures (run name: final)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m422_opus; H=$P/../opus_wave/heavy3.sh; V=$P/../claude_shared/gltf_venv/bin/python; L=$P/work/logs; G=$P/export/mm7_m422.glb
[[ $1 == far ]] && $H 10 bash $P/scripts/build.sh far | tail -1; bash $P/scripts/candidate.sh | head -1 | cut -c1-140
for l in LOD0 LOD1 LOD2 LOD3; do $H 5 /snap/bin/blender --background --factory-startup --python $P/../opus_wave/see_through.py -- $G $l > $L/see_$l.log 2>&1 & done
for l in 1 2 3; do $V $P/scripts/farcheck.py $l pic > $L/far_$l.log 2>&1 & done
bash $P/scripts/gates.sh $G > $L/gates_all.log 2>&1 &
$V $P/scripts/verify_glb.py $G > $L/verify.log 2>&1 &
bash $P/scripts/gate.sh > $L/gate_last.log 2>&1 &
python3 $P/../claude_shared/reduction_uv_audit.py $P/work/lod0.glb $G > $L/uv_audit.log 2>&1 &
wait
sha256sum $G | cut -c1-16; grep -hE "^RESULT|^  M422(_LOD.)?:" $L/g1.log; grep -hE "PASSED|FAILED| ok$|HOLES total" $L/g[2-6].log; grep -h "^SEE M422" $L/see_LOD?.log; tail -12 $L/verify.log; cat $L/gate_last.log | cut -c1-200; tail -4 $L/uv_audit.log | cut -c1-200
for l in 1 2 3; do grep -h LOD $L/far_$l.log | sort -t'(' -k2 -rn | head -1 | cut -c1-150; done
bash $P/scripts/validate.sh | tail -2; bash $P/scripts/shoot.sh final | grep -c "exit 0"
python3 -B $P/scripts/ingame.py $P final_lod1 --world mm7 --cand --ids 415,416,417 --lod 1 2>&1 | tail -1 &
python3 -B $P/scripts/ingame.py $P final_m406 --world mm7 --cand --ids 404,416,405 2>&1 | tail -1 &
python3 -B $P/scripts/ingame.py $P final_hands --world mm7 --cand --ids 415,416,417 --faces 125 --pitch -.55 2>&1 | tail -1 &
wait
bash $P/scripts/stop_b.sh | tail -1; bash $P/scripts/moving.sh mv2
