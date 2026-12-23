#!/usr/bin/env bash
# f.sh <config> <run> <film arguments...>: film.py with the project's Python; the last lines only. On a loaded PC a run now and then ends without a single picture: then it is filmed once more.
H=$(cd "$(dirname "$0")" && pwd); C=$H/../../..
for k in 1 2; do o=$(timeout 900 $C/claude_shared/gltf_venv/bin/python -B $H/film.py $H/$1.json "${@:2}" 2>&1 | cut -c1-400 | tail -8); echo "$o"; [[ $o == *" 0 of "* ]] || break; done
