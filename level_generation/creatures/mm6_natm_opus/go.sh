#!/bin/bash
# go.sh "<build from>" "<clips>" : rebuild (if named), clips, filtered log
N=$(dirname "$(readlink -f "$0")"); [[ -z $1 ]] || "$N/build.sh" "$1" 2>&1 | grep -E "LOW|RIG|Error|finite" | cut -c1-80
shift; "$N/py" clips.py "$@" 2>&1 | tail -${TAIL:-25} | cut -c1-900
