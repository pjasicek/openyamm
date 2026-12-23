#!/usr/bin/env bash
# final_liz.sh <out.glb>: the reduction candidate of 2026-12-23 from the model before it (work/reduce/before). LOD0 stays as it was; LOD1 = the old one without the triangles that no picture shows.
# LOD2-3: build_far.py (rings, claws, feathers from chosen rings) with the budgets of l0.json, fitted back onto LOD0. Shadows: 0 = LOD1 of l1.json, 1 = the new LOD2, 2 and 3 = l3.json; doubles joined.
# CAREFUL: work/lod/lods.glb still has the OLD Walk, Run and Sprint. Never install the output of build_far.py or liz_far.sh itself: only its meshes go onto the installed file (graft.py), which keeps the clips.
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_lizardman_peasant_opus; S=$P/../mm8_m464_opus/scripts/reduce; H=$P/scripts/reduce; Z=$P/work/reduce; W=$Z/build; B=$Z/before/source/mm8_lizardman_peasant.glb; PY=$P/../claude_shared/gltf_venv/bin/python; mkdir -p $W; export OPENBLAS_NUM_THREADS=2
python3 -B $S/openness.py $B $W/open.npz; mkdir -p $Z/lod0; $PY -B $H/parts.py > /dev/null; $PY -B $H/hold.py $W/open.npz $Z/lod0/parts.npz
for n in l0 l1 l3; do bash $H/liz_far.sh $W/v_$n.glb $H/$n.json | grep BUILT; done
python3 -B $S/graft.py $B $W/g0.glb 2=$W/v_l0.glb 3=$W/v_l0.glb > /dev/null; $PY -B $S/fit.py $W/g0.glb $W/f0.glb $W/open.npz 2:5 3:8 | grep FIT; python3 -B $S/unseen.py $W/f0.glb $W/c.glb --levels 1,2,3 --all --threads 4
python3 -B $S/graft.py $B $W/g1.glb 1=$W/v_l1.glb 2=$W/v_l1.glb 3=$W/v_l1.glb > /dev/null; $PY -B $S/fit.py $W/g1.glb $W/f1.glb $W/open.npz 1:3 | grep FIT
python3 -B $S/graft.py $B $W/g3.glb 2=$W/v_l3.glb 3=$W/v_l3.glb > /dev/null; $PY -B $S/fit.py $W/g3.glb $W/f3.glb $W/open.npz 2:5 3:8 | grep FIT
python3 -B $S/graft.py $W/c.glb $W/raw.glb s0=$W/f1.glb:c1 s1=$W/c.glb:c2 s2=$W/f3.glb:c2 s3=$W/f3.glb:c3; python3 -B $S/weld.py $W/raw.glb "$1" --shadows
