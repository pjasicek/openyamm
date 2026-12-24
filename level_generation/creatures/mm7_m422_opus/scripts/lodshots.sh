#!/bin/bash
# lodshots.sh <name>: the candidate with LOD0 to LOD3 forced, and review/stop_b/lod_faces.png: head and chest twice enlarged from the game, tiers A and C
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m422_opus; export TMPDIR=$P/work/tmp
for l in 0 1 2 3; do python3 -B $P/scripts/ingame.py $P $1_lod$l --world mm7 --cand --ids 415,416,417 --lod $l 2>&1 | tail -1 & done; wait
$P/../claude_shared/gltf_venv/bin/python $P/scripts/lodfaces.py $1
