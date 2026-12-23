#!/usr/bin/env bash
# stand_round.sh: rest.py + calm.py -> gates on every frame -> clips into the accepted GLB (swap_clips.py, everything else byte for byte) -> file gates -> pictures. Installs nothing.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m424_opus; S=$P/scripts; C=$P/..; T=$P/work/tmp; R=$P/review; V="$C/claude_shared/gltf_venv/bin/python -W ignore"; export TMPDIR=$T OMP_NUM_THREADS=3
$V $S/rest.py > $T/rest.log 2>&1 && $V $S/calm.py > $T/calm.log 2>&1 || { tail -3 $T/rest.log $T/calm.log; exit 1; }
W=700 bash $S/any.sh bash $T/g2.sh > $T/g1.log 2>&1; $V $T/cmpclips.py | cut -c1-70
cp $P/work/clips.npz $P/work/frozen/clips.npz; $V $S/swap_clips.py $P/work/before_stand/project/export/mm8_m424.glb $P/export/mm8_m424.glb | tail -1 || exit 1
$V $C/opus_wave/check_glb.py $P/export/mm8_m424.glb | tail -1; $V $S/verify_glb.py $P/export/mm8_m424.glb | tail -8
$V -B $C/claude_shared/postprocess/gait_gate.py --world mm8 --model mm8_m424.glb --candidate $P/export/mm8_m424.glb --set walking=Walking --set run=Running --set scale=110.9 --set stride_length=1.516 --set run_stride_length=2.6896 2>&1 | tail -3 | cut -c1-250
$V $T/bobc.py | grep "inst"; $V $T/arms_c.py | grep "candidate"
z=2.1,1.5,.95; bash $T/gl.sh strip.py $R/rest_attack.png Attack:front:11:0-10 Attack:left:11:0-10 Attack:front:11:32-42 Attack:left:11:32-42 zoom=$z + $R/rest_hit.png Hit:front:12 Hit:left:12 zoom=$z + $R/rest_fidget.png Fidget:front:11:0-15 Fidget:right:11:0-15 Fidget:front:11:43-63 Fidget:right:11:43-63 zoom=2.3,1.4,1.05 + $R/rest_death.png Death:front:11:0-10 Death:left:11:0-10 zoom=2.1,1.7,.95 + $R/rest_back.png Walking:back:10 Running:back:10 Running:q3:10 zoom=2.2,1.2,.98
unset TMPDIR; timeout 290 node $P/work/viewer/shots.mjs $T/vs old,inst 1000x900 $P/work/viewer/s.json; timeout 290 node $P/work/viewer/shots.mjs $T/vg inst,old 1000x900 $P/work/viewer/g.json; $V $P/work/viewer/sheets.py
