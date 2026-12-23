#!/usr/bin/env bash
# final_b.sh <name> : LODs, candidate, game pictures (each missing one tried up to three times), LOD sheets, all gates
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus; n=$1; export TMPDIR=$P/work/tmp
bash $P/scripts/to_game.sh $n
again() { for t in 1 2 3; do ls $P/review/ingame/$1/*.png >/dev/null 2>&1 && return; echo "again $1"; python3 -B $P/scripts/ingame.py $P $1 --world mm8 --ids 22,23,24 --cand "${@:2}" 2>&1 | tail -1 | cut -c1-200; done; }
again $n; again ${n}_lod1 --lod 1; again ${n}_lod2 --lod 2; again ${n}_lod3 --lod 3; again ${n}_look --look; again ${n}_fight --fight
python3 $P/scripts/lod_sheet.py $n $P/review/lod
bash $P/scripts/gates_glb.sh $P/export/mm8_m428.glb LOD0 LOD1 LOD2 LOD3 > $P/work/logs/gates_final.txt 2>&1
for l in 0 1 2 3; do grep -h "SEE M" $P/work/logs/see_LOD${l}_[A-Z]*.log | awk -v l=$l '{r+=$4;h+=$6}END{print "LOD"l,"rays",r,"holes",h,NR,"runs"}'; done
grep -i "gate\|RESULT\|FAIL" $P/work/logs/gates_final.txt | cut -c1-220
