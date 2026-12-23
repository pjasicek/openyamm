#!/usr/bin/env bash
# look.sh: compose, tier textures, and the four standing previews (all tiers; three-quarter close; back close; feet and hands)
P=$(dirname "$(dirname "$(readlink -f "$0")")"); C=$P/../claude_shared; export TMPDIR=$P/work/tmp OMP_NUM_THREADS=4
$C/gltf_venv/bin/python $P/scripts/compose.py > $P/work/logs/compose.log 2>&1 || { tail -5 $P/work/logs/compose.log; exit 1; }; $C/gltf_venv/bin/python -B $P/scripts/patch_head.py
for s in 0:m400 1:m400_head; do python3 -B $C/tier_textures.py $P/work/maps/${s#*:}_basecolor.png $P/work/maps/${s#*:}_region_mask.png $P/work/maps/ramps.json $P/work/maps/tier_${s#*:} ${s%%:*} > $P/work/logs/tier_${s#*:}.log 2>&1 & done; wait; ls $P/work/maps | tr '\n' ' '
bash $P/scripts/shots.sh
