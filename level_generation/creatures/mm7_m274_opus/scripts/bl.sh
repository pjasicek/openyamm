#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m274_opus/work/tmp
# Run one of this project's Blender scripts: bl.sh <script.py> [args]. Holds the lease token and finds MPFB.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=level_generation/creatures/mm8_m412_opus
export BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions
export CREATURE_3D_TOKEN="$(python3 -c "import json,re;t=open('$R/$P/work/lease.json').read();print(re.search(r'\"token\": *\"([^\"]+)', t).group(1))")"
s=$1; shift
log=$(mktemp); trap 'rm -f "$log"' EXIT
rc=0; "$R/tools/heavy.sh" 16 "$R/tools/run_creature_blender.sh" "$P/scripts/$s" "$@" > "$log" 2>&1 || rc=$?
bl=$(sed -n 's/^Blender log: //p' "$log" | head -1)
[[ -n $bl && -f $bl ]] && grep -v -E '^(Fra:|Saved:|Time:|$)|INFO|DEBUG' "$bl" | tail -${TAIL:-40}
[[ $rc == 0 ]] || { tail -15 "$log"; exit $rc; }
