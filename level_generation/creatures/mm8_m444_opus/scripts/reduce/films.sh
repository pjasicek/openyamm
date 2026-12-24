#!/usr/bin/env bash
# films.sh <tag>...: films work/reduce/before (tag old) or cand/<tag> with the sword -> work/reduce/film/<tag>/; film options in FILM
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m444_opus; W=$P/work/reduce; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"
for t in "$@"; do if [[ $t == old ]]; then D=$W/before/plain; else D=$W/cand/$t; fi; $PY $P/scripts/reduce/film.py mm8_m444 $t $D/mm8_m444.glb weapon=$D/mm8_m444_sword.glb ${FILM:-}; done
