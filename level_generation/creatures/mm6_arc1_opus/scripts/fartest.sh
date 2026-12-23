#!/usr/bin/env bash
# LOD shapes, far maps and their pictures from work/lod0.glb (no colour variants beyond lod_variants.py, no open-face search): fartest.sh <tag>
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_arc1_opus
TAIL=90 CAP=5 bash $P/scripts/bl.sh "lods.py $P/work/lod0.glb $P/work/lod/lods.glb" 2>&1 | grep "LOD\|rror\|File\|line\|drop" | grep -v "Vane_\|Nock_\|Shaft_" | cut -c1-900
python3 -B $P/scripts/lod_variants.py $P/work/lod/lods.glb; bash $P/scripts/far.sh 2>&1 | grep -E "^LOD|rror|left out"; bash $P/scripts/farviews.sh $P/work/lod/baked.glb $1 a 2>&1 | grep "VIEW\|rror"
