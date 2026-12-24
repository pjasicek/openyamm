#!/usr/bin/env bash
# films.sh <tag>...: films work/reduce/before (tag old) or cand/<tag> with bow and arrow -> work/reduce/film/<tag>/; film options in FILM
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m154_opus; W=$P/work/reduce; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"
for t in "$@"; do
  if [[ $t == old* ]]; then mkdir -p $W/before/plain; for m in "" _bow_opus _arrow_opus; do cp $W/before/source_mm7_m154$m.glb $W/before/plain/mm7_m154$m.glb; done; D=$W/before/plain; else D=$W/cand/${CAND:-$t}; fi
  $PY $P/scripts/reduce/film.py mm7_m154 $t $D/mm7_m154.glb weapon=$D/mm7_m154_bow_opus.glb weapon=$D/mm7_m154_arrow_opus.glb ${FILM:-}
done
