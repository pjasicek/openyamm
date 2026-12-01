#!/usr/bin/env bash
# The creature project's cloth gates (remake_c: cloth_clearance.py, seam_check.py, fine_floor.py over every clip),
# plus this project's same_check.py and cape_eval.py, on the installed source and a candidate.
#   scripts/gates.sh <label> <glb> [attach glb@node ...]      -> review/gates/<label>_*.txt
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
rc="$repo/level_generation/creatures/xeen_tiers_claude/remake_c"
label=$1; glb=$(realpath "$2"); shift 2
att=(); for a in "$@"; do att+=(--attach "$a"); done
out="$here/review/gates"; mkdir -p "$out"
cd "$rc"
python3 cloth_clearance.py "$glb" "${att[@]}" > "$out/${label}_clearance.txt"
python3 seam_check.py "$glb" > "$out/${label}_keys.txt"
clips=$(python3 -c "import scene_lib as s; print(' '.join(s.Model('$glb').clip_names()))")
python3 fine_floor.py "$glb" $clips > "$out/${label}_floor.txt"
echo "gates $label done"
