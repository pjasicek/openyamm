#!/usr/bin/env bash
# calm_final.sh: from work/frozen (the clips of STOP B) to the calm cloth: calm.py on every clip, merge, swapped into work/lod/lods.glb -> work/calm/after.glb, every check, film strips. after.glb is for the checks; final.sh makes the game files.
N=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natm_opus; W=$N/work; export T=2; S="$N/scripts"
for c in Walk2 Jog Sprint Attack Cast Hit Fidget Death; do $N/py calm.py $c > $W/logs/calm_$c.out 2>&1 & done; wait
grep -h "round\|Error\|spin" $W/logs/calm_*.out | cut -c1-200
$N/py calm.py merge | tail -1; $N/py swap_clips.py $W/calm/clips.npz $W/lod/lods.glb $W/calm/after.glb; export CL=$W/calm/clips.npz
$N/py verify_glb.py $W/calm/after.glb | tail -12; $N/py trace.py $W/calm/after.glb all > $W/logs/trace1glb.out 2>&1; grep "^[A-Z]" $W/logs/trace1glb.out
$N/py layers.py | grep -v points
