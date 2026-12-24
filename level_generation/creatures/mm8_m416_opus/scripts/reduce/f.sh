#!/usr/bin/env bash
# f.sh <run> <film arguments...>: film.py with this project's config, once more if a loaded PC gave no picture
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m416_opus
for k in 1 2; do o=$(timeout 900 $P/../claude_shared/gltf_venv/bin/python -B $P/scripts/reduce/film.py $P/scripts/reduce/m416.json "$@" 2>&1 | cut -c1-400 | tail -8); echo "$o"; [[ $o == *" 0 of "* ]] || break; done
