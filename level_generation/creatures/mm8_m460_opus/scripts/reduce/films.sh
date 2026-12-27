#!/usr/bin/env bash
# films.sh <tag>...: films work/reduce/cand/<tag> (body and staff) -> work/reduce/film/<tag>/; film.py options in FILM
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m460_opus; W=$P/work/reduce; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"
for t in "$@"; do D=$W/cand/$t; $PY $P/scripts/reduce/film.py mm8_m460 ${AS:-$t} $D/mm8_m460.glb weapon=$D/mm8_m460_staff_opus.glb ${FILM:-}; done
