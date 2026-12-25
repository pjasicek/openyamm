#!/usr/bin/env bash
# bake.sh: normals, hit masks and AO of the three sets, then the plain colours and the paint views
N=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natm_opus; H="bash $N/../opus_wave/heavy3.sh"; B="/snap/bin/blender --background --factory-startup --python"; L=$N/work/logs; export TMPDIR=$N/work/tmp
for i in 0 1; do $H 8 $B $N/scripts/bake.py -- Body $i/2 > $L/bake_Body_$i.log 2>&1 & done; wait
for a in "Body ao" "Head" "Gear"; do $H 8 $B $N/scripts/bake.py -- $a > "$L/bake_${a// /_}.log" 2>&1 & done; wait
grep -hE "BAKED|Error|no detailed" $L/bake_*.log | cut -c1-300
$N/py bake_join.py Body 2; for w in Body Head Gear; do $N/py clean_normal.py $w; $N/py matcol.py $w; done
$H 8 $B $N/scripts/repaint_views.py -- > $L/views.log 2>&1; grep -E "^SET|Error" $L/views.log
