#!/usr/bin/env bash
# Candidate shots in the game: shoot.sh <name> [mode ...]; CAND= shoots the installed files; modes: day fight look attack (CLIP=name) dead placed (WORLD=xeen) lod2 lod3 near (HUD off, own LOD) near0 near2 near3
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m620_opus; n=$1; shift; export TMPDIR=$P/work/tmp
for m in ${@:-day fight look lod2 lod3}; do
  case $m in day) a=();; fight|look) a=(--$m);; attack) a=(--clip ${CLIP:-Attack});; dead) a=(--clip Dead);; placed) a=(--placed);; near) a=(--near);; near*) a=(--near --lod ${m#near});; lod*) a=(--lod ${m#lod});; esac
  (python3 -B $P/scripts/ingame.py $P ${n}_$m --world ${WORLD:-mm8} --ids 166,167,168 ${CAND---cand} "${a[@]}" 2>&1 | tail -3 | cut -c1-250; grep -h "load failed" $P/review/ingame/${n}_$m/game.log) &
done; wait
