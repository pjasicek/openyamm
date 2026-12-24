#!/bin/bash
# everything STOP A needs once work/clips.npz is written: clay GLBs, check_glb, see-through, gait gates, head turns, boards
P=$(cd "$(dirname "$0")/.." && pwd); C=$(dirname "$P"); V=$C/claude_shared/gltf_venv/bin/python; cd "$P"; L=$P/work/logs; export TMPDIR=$P/work/tmp T=3
./py export_clay.py > $L/export.log 2>&1; ./py export_clay.py work/clay_body.glb >> $L/export.log 2>&1
$V -W ignore $C/opus_wave/check_glb.py $P/work/clay_body.glb > $L/check_glb.log 2>&1 &
bash scripts/see_glb.sh > $L/see_glb.log 2>&1 & bash scripts/gait.sh > $L/gait.log 2>&1 & ./py look.py review/stopA2/9_head_turns.png > $L/look.log 2>&1 & ./py clash.py clips all > $L/clash.log 2>&1 &
wait
for b in turn attack film traj hitdeath gaits; do T=2 ./py boards.py $b > $L/b_$b.log 2>&1 & done; wait; bash scripts/boards2.sh; echo STOPA DONE
