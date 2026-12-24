#!/usr/bin/env bash
# runs.sh: the final build and all pictures of STOP B (private candidate, nothing installed), then scripts/stop_b.py. Log: work/logs/runs.log
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_thf_opus; I="python3 -B $P/scripts/ingame.py $P"; A="--world mm6 --ids 637,638,639 --cand"; V="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"; export TMPDIR=$P/work/tmp
if [[ ${1:-all} != films ]]; then
  bash $P/scripts/build.sh compose > /dev/null && FAR=1 $V $P/scripts/lods.py > $P/work/logs/lods.log 2>&1 || exit 1
  $V $P/scripts/verify_glb.py $P/export/mm6_thf.glb; bash $P/scripts/candidate.sh || exit 1
  for t in 0 40 90 180; do $I b_t$t $A --turn $t,$t,$t; done
  for t in 0 35; do $I b_f$t $A --turn $t,$t,$t --face 75; done
  $I b_fight $A --fight; $I b_m406 --world mm7 --ids 403,404,405 --turn 0,0,0
fi
export VIEWS=; $V $P/scripts/reduce/film.py mm6_thf bl $P/export/mm6_thf.glb views=sf,sq,sb,at,wk,dd levels=1,2,3
export VIEWS=death; $V $P/scripts/reduce/film.py mm6_thf bd $P/export/mm6_thf.glb levels=0 near=230; $V $P/scripts/reduce/film.py mm6_thf bdt $P/export/mm6_thf.glb levels=0 near=178
for c in Attack Attack2 AttackRanged Hit; do export VIEWS=$c; $V $P/scripts/reduce/film.py mm6_thf b$c $P/export/mm6_thf.glb shots=0:560; done
export VIEWS=dead; $V $P/scripts/reduce/film.py mm6_thf bdead $P/export/mm6_thf.glb levels=0 near=225
export VIEWS=look; $V $P/scripts/look_film.py $P/export/mm6_thf.glb $P/work/tmp/look.glb && $V $P/scripts/reduce/film.py mm6_thf blook $P/work/tmp/look.glb levels=0 near=130 up=70
python3 $P/scripts/stop_b.py
