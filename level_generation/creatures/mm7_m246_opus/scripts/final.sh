#!/usr/bin/env bash
# final.sh [maps]: everything after an edit of tune.json, compose.py or clips.py -> export/mm7_m246.glb and export/mm7_m246_sword.glb. With "maps" the clips, gates and lining stay as they are, with "mesh" the textures too.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m246_opus; W=$P/../opus_wave; C=$P/../claude_shared; PY=$C/gltf_venv/bin/python; F=$P/../lod_repair_claude; L=$P/work/logs; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=4
blend() { local c=0; CAP=6 $W/on_server.sh /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 "$@" || c=$?; [[ $c == 75 ]] && { c=0; $W/heavy3.sh 8 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 "$@" || c=$?; }; return $c; }
( [[ ${1:-} == mesh ]] || { $PY -W ignore $P/scripts/compose.py > $L/compose.txt; $PY $P/scripts/tiers.py; } ) & a=$!
( [[ ${1:-} == maps || ${1:-} == mesh ]] || { bash $P/scripts/gates.sh > $L/gates_run.txt 2>&1; $PY $P/scripts/see.py line=70 > $L/lining.txt; grep LINING $L/lining.txt | cut -c1-60; } ) & b=$!
( [[ -f $P/work/sword_lods.npz ]] || blend --python $P/scripts/sword_lods.py > $L/sword_lods.txt 2>&1 ) & s=$!
wait $a; wait $b; wait $s; mkdir -p $P/work/lod $P/export
NOLINE=1 $PY $P/scripts/export.py $P/work/lod0_base.glb $P/work/maps | tail -4; mv $P/work/lod0_base_sword.glb $P/work/lod0_sword.glb; cp $P/work/lod0_sword.glb $P/export/mm7_m246_sword.glb
$PY $C/region_variants.py $P/work/lod0_base.glb $P/work/lod0.glb $P/work/maps/ramps.json | tail -1; $PY $W/check_glb.py $P/work/lod0.glb $P/work/lod0_sword.glb
$W/heavy3.sh 8 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python $R/tools/build_actor_lods.py -- $P/work/lod0.glb $P/work/lod/lods.glb --mesh-node M246 > $L/lods.txt 2>&1; grep "LOD tri" $L/lods.txt
$PY $P/scripts/lod_variants.py $P/work/lod/lods.glb
bash $P/scripts/lods.sh
