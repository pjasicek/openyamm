#!/usr/bin/env bash
# Running, Attack and Death (played standing) in the game with LOD1, 2 and 3 forced: lodfilm.sh <name> [lod ...] -> review/ingame/<name>_<clip><lod>/. Three games at a time.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_arc1_opus; n=$1; shift; export TMPDIR=$P/work/tmp
for l in ${@:-1 2 3}; do for c in Running Attack Death; do
  while (( $(jobs -rp | wc -l) >= 3 )); do sleep 1; done
  (for i in 1 2; do python3 -B $P/scripts/ingame.py $P ${n}_$c$l --world mm6 --ids 475,476,477 --cand --clip $c --lod $l 2>&1 | tail -1 | cut -c1-200; ls $P/review/ingame/${n}_$c$l/*.png > /dev/null 2>&1 && break; done) &
done; done; wait
