#!/usr/bin/env bash
# films.sh <tag>...: films work/reduce/before (tag old) or cand/<tag> with sword and scabbard -> work/reduce/film/<tag>/; film options in FILM
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m656_opus; W=$P/work/reduce; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"
for t in "$@"; do
  if [[ $t == old ]]; then mkdir -p $W/before/plain; for m in "" _sword _scabbard; do cp $W/before/source_mm8_m656$m.glb $W/before/plain/mm8_m656$m.glb; done; D=$W/before/plain; else D=$W/cand/$t; fi
  $PY $P/scripts/reduce/film.py mm8_m656 $t $D/mm8_m656.glb weapon=$D/mm8_m656_sword.glb weapon=$D/mm8_m656_scabbard.glb ${FILM:-}
done
