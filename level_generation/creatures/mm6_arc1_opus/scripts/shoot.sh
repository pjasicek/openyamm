#!/usr/bin/env bash
# Candidate shots in the game: shoot.sh <name> [mode ...] -> review/ingame/<name>_<mode>/; CAND= shoots the installed files; IDS=475,476,403 other monsters. Three at a time.
# modes: day back grass dark fight look dead strike attack (CLIP=name) near (HUD off, own LOD) near0 near2 near3 lod2 lod3
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_arc1_opus; n=$1; shift; export TMPDIR=$P/work/tmp
for m in ${@:-day fight look lod2 lod3}; do
  case $m in day) a=();; back) a=(--turn 160);; grass|dark) a=(--spot $m);; fight|look|dead) a=(--$m);; strike) a=(--strike ${DIST:-600});; attack) a=(--clip ${CLIP:-Attack});; near) a=(--near);; near*) a=(--near --lod ${m#near});; lod*) a=(--lod ${m#lod});; esac
  while (( $(jobs -rp | wc -l) >= 3 )); do sleep 1; done
  (for i in 1 2; do python3 -B $P/scripts/ingame.py $P ${n}_$m --world mm6 --ids ${IDS:-475,476,477} ${CAND---cand} "${a[@]}" 2>&1 | tail -2 | cut -c1-250; ls $P/review/ingame/${n}_$m/*.png > /dev/null 2>&1 && break; done; grep -h "load failed" $P/review/ingame/${n}_$m/game.log) &
done; wait
