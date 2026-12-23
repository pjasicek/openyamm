#!/usr/bin/env bash
# side_lods.sh <name>: Running and Attack on the installed files with LOD2 and LOD3 forced, one figure at a time seen from the side (tier B, --side) -> review/ingame/<name>_<clip><lod>/
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_arc1_opus; n=$1; export TMPDIR=$P/work/tmp
for l in 2 3; do for c in Running Attack; do
  while (( $(jobs -rp | wc -l) >= 3 )); do sleep 1; done
  (for i in 1 2; do python3 -B $P/scripts/ingame.py $P ${n}_$c$l --world mm6 --ids 476 --clip $c --side 90 --lod $l 2>&1 | tail -1 | cut -c1-200; ls $P/review/ingame/${n}_$c$l/*.png > /dev/null 2>&1 && break; done) &
done; done; wait
