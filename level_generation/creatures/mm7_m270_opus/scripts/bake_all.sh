#!/bin/bash
# bake_all.sh: head and staff at once, the body as soon as its UVs are frozen (work/geo_Body.npz is copied when the unwrap of this run is done)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m270_opus; L=$P/work/logs
(CAP=8 TH=4 $P/scripts/blv.sh bake.py Head -- bake.py Staff -- bake.py Head ao -- bake.py Staff ao > $L/bake_hs.txt 2>&1; python3 $P/scripts/bake_join.py Head 1; python3 $P/scripts/bake_join.py Staff 1) &
if [ -f $P/work/frozen/geo_Body.npz ]; then CAP=12 TH=4 $P/scripts/blv.sh bake.py Body 0/3 -- bake.py Body 1/3 -- bake.py Body 2/3 -- bake.py Body ao > $L/bake_b.txt 2>&1; python3 $P/scripts/bake_join.py Body 3; fi
wait; cat $L/bake_hs.txt $L/bake_b.txt; ls -la $P/work/*_normal.png $P/work/*_ao.png
