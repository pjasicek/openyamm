#!/usr/bin/env bash
# T -> R phase, lane B1: quick look at a paint change without the far-LOD repair: t2r_b1_build.sh, t2r_viewer.py and
# review shots of the given specs (name:clip:seconds:view:focus) into review/shots/, then a sheet at <out png>.
# The export is overwritten (run the full t2r_b1_candidate.sh afterwards).
# Usage: t2r_b1_quickcheck.sh <family> "<build args>" <out png> <spec> [<spec> ...]
set -euo pipefail
f=$1; bargs=$2; out=$3; shift 3
R=/home/pjasicek/github/OpenYAMM
S=$R/level_generation/creatures/rise_of_baa/scripts
P=$R/level_generation/creatures/rob_${f}_claude
tok=$(cut -d' ' -f5 "$P/work/before_t2r/lease_t2r.txt")
bash "$S/t2r_b1_build.sh" "$f" $bargs > "$P/work/t2r_quickcheck_build.log" 2>&1
python3 "$S/t2r_viewer.py" "$f" | tail -1
model=$(python3 -c "import json; print(json.load(open('$P/review/viewer/manifest.json'))['models'][0]['id'])")
python3 "$R/tools/run_creature_review.py" --project "$P" --token "$tok" --tier "$model" shots "$@" | tail -1
files=()
for s in "$@"; do files+=("$P/review/shots/${s%%:*}.png"); done
python3 "$S/shots_sheet.py" "$out" "${#files[@]}" 420 "${files[@]}"
