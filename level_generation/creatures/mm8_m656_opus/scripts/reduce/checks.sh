#!/usr/bin/env bash
# checks.sh <tag>: the checks of the final mix against the installed model (tag old): switch film of both, shadows at quality 3 (colour LOD0 for all, so only the shadow mesh differs), see-through of LOD1, hair from behind
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m656_opus; T=$P/scripts/reduce; W=$P/work/reduce; t=$1; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"
for x in old $t; do python3 -B $T/switch_film.py $W/film/switch_$x $W/mount/$x/cooked mm8_m656; done
for h in 08:00 15:30; do for x in old $t; do if [[ $x == old ]]; then D=$W/before/plain; else D=$W/cand/$x; fi
  $PY $T/film.py mm8_m656 s3${x}_${h%%:*} $D/mm8_m656.glb weapon=$D/mm8_m656_sword.glb weapon=$D/mm8_m656_scabbard.glb views=sf,sb,ss,rn,at,ab shots=0:1200,0:550,0:300 shadows=1 set=video.shadows=true set=video.model_shadow_quality=3 time=$h; done; done
for h in 08 15; do for px in 1200 550 300; do echo "== sun $h, $px px"; python3 -B $T/s3sheet.py mm8_m656 s3old_$h s3${t}_$h $px 0 $W/sheets/shadow_${h}_$px.png; done; done
