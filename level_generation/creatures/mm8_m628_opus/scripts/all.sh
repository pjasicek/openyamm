#!/bin/bash
# Every clip solved, contacts, gates, films of STOP 0b: all.sh -> work/tmp/all.txt
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm8_m628_opus; V=$C/claude_shared/gltf_venv/bin/python; O=$P/work/tmp/all.txt
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4
$V $P/scripts/clips.py > $O; $V $P/scripts/attack.py >> $O; $V $P/scripts/energy.py > /dev/null; bash $P/scripts/gates.sh >> $O
$V $C/claude_shared/postprocess/gait_gate.py --world mm8 --model mm8_m628.glb --candidate $P/work/proxy.glb --set walking=Walk --set run=Run --set stride_length=1.36 --set run_stride_length=1.70 2>&1 | tail -n 26 >> $O
FR=$(seq -s, 0 40)
bash $P/scripts/bl.sh "film.py work/clips.npz review/stop0b/walk_run Walk,Run views=side,front frames=0,3,6,9,12,15,18,21 cell=330x340 zoom=2.35" "film.py work/clips.npz review/stop0b/hit Hit views=side,front frames=0,3,6,9,12,16,20,24 cell=330x340 zoom=2.35" "film.py work/clips.npz review/stop0b/death Death views=side,front,top frames=0,4,8,12,16,24,30,42 cell=330x340 zoom=2.35" "film.py work/clips.npz review/stop0b/stand_fidget Standing,Fidget views=side,front frames=0,10,21,28,35,44,54,62 cell=330x340 zoom=2.35" "film.py work/attack.npz work/tmp/a_all attack views=eyes,side,top frames=$FR cell=330x360 zoom=2.4 mp4=1" "film.py work/attack.npz work/tmp/a_big attack views=eyes frames=2,6,9,11,14,18,25,28 cell=640x720 mp4=0" >> $O 2>&1
python3 $P/scripts/rows.py $P/work/tmp/a_all.png 9 330x360 3 0 $P/review/stop0b/attack_every_frame.png; python3 $P/scripts/rows.py $P/work/tmp/a_big.png 4 640x720 1 0 $P/review/stop0b/attack_eyes_large.png; mv $P/work/tmp/a_all.mp4 $P/review/stop0b/attack.mp4; echo FINISHED >> $O
