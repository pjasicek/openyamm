#!/usr/bin/env bash
# One tasset_follow.py trial on a tier's legs stage of build <tag>, scored by the skirt gate (gated clips only).
# Usage: scripts/tasset_try.sh <t> <tag> <trial> [tasset_follow args]   -> work/tasset/<t>_<trial>.{glb,json,txt}
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; t="$1"; tag="$2"; trial="$3"; shift 3
O="$here/work/tasset"; mkdir -p "$O"
python3 "$here/scripts/tasset_follow.py" "$here/work/pw${t}_legs_$tag.glb" "$O/${t}_$trial.glb" "$t" "$@" 2>&1 | grep TASSETS
python3 "$here/scripts/skirt_gate_pw.py" "$O/${t}_$trial.glb" "$t" "$O/${t}_$trial.json" > "$O/${t}_$trial.txt" 2>&1
echo "$t $trial [$*]: $(grep -E '^(Standing|Walking|Running|Fidget|AttackMelee|Hit) ' "$O/${t}_$trial.txt" | awk '{printf "%s %s ", $1, $3}') $(grep SKIRTGATE "$O/${t}_$trial.txt")"
