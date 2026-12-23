#!/usr/bin/env bash
# farall.sh <tag>: LOD shapes, maps, open faces, export, check, candidate, see-through, raised arms (per frame and pictures). work/tmp/<tag>*.log
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_arc1_opus; t=$1; W=$P/work/tmp; O=$P/../opus_wave
bash $P/scripts/fartest.sh $t > $W/$t.log 2>&1; grep "triangles:\|rror\|armhole" $W/$t.log; grep -q "rror" $W/$t.log && exit 1
bash $P/scripts/close.sh > $W/$t.close.log 2>&1; grep "COVER\|RESULT\|FAIL\|rror\|Archer" $W/$t.close.log | cut -c1-200
bash $P/scripts/holes.sh > $W/$t.holes.log 2>&1 & bash $P/scripts/armviews.sh $P/export/mm6_arc1.glb $W/w.png &
for l in LOD0 LOD2 LOD3; do ($O/on_server.sh timeout 1500 blender -b --factory-startup --threads 2 -P $P/scripts/arm_holes.py -- $P/export/mm6_arc1.glb $l Attack Cast 2>&1 | grep "ARM\|rror" | cut -c1-420) & done; wait
grep "SEE Archer" $W/$t.holes.log
