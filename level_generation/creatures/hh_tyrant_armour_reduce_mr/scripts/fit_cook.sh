#!/usr/bin/env bash
# Fit a candidate's parts (work/cand/<tag>/ty_*.glb; placement from work/before) into work/cand/<tag>/fit/hh_tyrant_*.glb,
# cook them into a scratch root (tools/cook_models.py --source/--output: the runtime the install would write) and
# count the runtime triangles. Usage: scripts/fit_cook.sh <tag>   (work/cook/<tag> must not exist yet)
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
tag=$1
cd "$here"
[[ ! -e "work/cook/$tag" ]] || { echo "work/cook/$tag exists: delete it by hand first"; exit 1; }
python3 scripts/fit_parts.py work/before/fit_tyrant.json "work/cand/$tag" "work/cand/$tag/fit" | grep -c FIT
src="work/cook/$tag/src/worlds/hesper/models"
mkdir -p "$src"
cp work/cand/$tag/fit/hh_tyrant_*.glb "$src/"
(cd "$repo" && tools/heavy.sh 8 python3 tools/cook_models.py --profile desktop \
    --source "$here/work/cook/$tag/src" --output "$here/work/cook/$tag/out" --only 'worlds/hesper/models/hh_tyrant_*' \
    | tail -1)
python3 scripts/count.py work/cook/$tag/out/worlds/hesper/models/hh_tyrant_*.glb
