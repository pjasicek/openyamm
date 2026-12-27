#!/usr/bin/env bash
# clips_only.sh: work/clips.npz into export/mm6_dwa1.glb without touching meshes, LODs or textures, then every gate on it. Starts from the GLB in ready/. Meant for on_server.sh.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_dwa1_opus; source $P/scripts/env.sh; GP="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"; L=$P/work/logs; export OPENBLAS_NUM_THREADS=2
$GP $P/scripts/swapclips.py $P/ready/mm6_dwa1.glb $P/work/clips.npz $P/work/tmp/swapped.glb || exit 1; mv $P/work/tmp/swapped.glb $P/export/mm6_dwa1.glb
$GP $P/scripts/armspin.py > $L/u1_armspin.txt; $GP $P/scripts/clothmove.py $P/export/mm6_dwa1.glb > $L/u1_cloth.txt
bash $P/scripts/final_gates.sh; TAIL=80 B gate.py Attack Death Dead > $L/u1_gate.txt; TAIL=80 B lookgate.py | grep -E "LOOK Attack|rror" > $L/u1_look.txt; $GP $P/scripts/knee.py > $L/u1_knee.txt 2>&1; $GP $P/scripts/stretch.py > $L/u1_stretch.txt 2>&1; echo DONE
