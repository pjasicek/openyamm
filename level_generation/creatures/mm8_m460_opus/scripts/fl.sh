#!/usr/bin/env bash
# fl.sh <out name> <film args ...>: film strip into work/tmp (raw poses with CLIPS=raw)
P=$(dirname "$(dirname "$(realpath "$0")")"); o=$1; shift; $P/../claude_shared/gltf_venv/bin/python $P/scripts/film.py $P/work/tmp/$o.png "$@"
