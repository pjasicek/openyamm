#!/usr/bin/env bash
# bakes.sh: normals and AO on the frozen UVs, joined and cleaned, then material maps, flat colours and the renders that are painted over (work/repaint). After freeze.py and uv.py.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m604_opus; cd $P; L=work/logs
if [[ ${1:-} != views ]]; then
( for a in "Body 0/2" "Body 1/2" "Body ao" "Head" "Sword"; do ./bl 14 bake.py $a > "$L/bake_${a//[ \/]/_}.log" 2>&1 & done; wait ) &
( for s in Body Head Sword; do T=6 ./py matcol.py $s > $L/matcol_$s.log 2>&1; done ) & wait
rm -f /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m604_opus/work/{Body,Head,Sword}_normal_raw.png   # else clean_normal.py would go on with the old bake
./py bake_join.py Body 2; for s in Body Head Sword; do ./py clean_normal.py $s; done; grep -h "BAKED\|Error" $L/bake_*.log | cut -c1-200; tail -qn 2 $L/matcol_*.log
fi
for g in "face trunk arms" "hands legs feet" "mantle loin belt chain" "rings knees sword"; do ./bl 8 repaint_views.py $g > "$L/views_${g%% *}.log" 2>&1 & done; wait; grep -h "SET\|Error" $L/views_*.log; ls work/repaint | wc -l
