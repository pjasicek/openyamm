#!/usr/bin/env bash
# One lead F slot and six GB total. No more than four foreground checks at once.
set -euo pipefail
S=$(dirname "$0")
P=$(dirname "$S")
C=$(dirname "$P")
D=$P/review/stopB2
G=$P/export/mm7_m470.glb
case "${1:-}" in
    holes?) timeout 600 /snap/bin/blender --background --factory-startup --threads 1 --python-exit-code 1 --python "$C/opus_wave/see_through.py" -- "$G" "LOD${1#holes}" >"$D/$1.txt" ;;
    mesh) bash "$S/run.sh" check live ;;
    metrics) bash "$S/run.sh" measure study collar scan trace settle ;;
    levels) bash "$S/run.sh" levels sample ;;
    materials) bash "$S/candidate.sh" wax ;;
    strips) bash "$S/run.sh" boards ;;
    gait) bash "$S/run.sh" gait ;;
    "") printf '%s\n' mesh metrics gait strips holes0 holes1 holes2 holes3 levels materials | xargs -P 4 -n 1 bash "$S/verify.sh"
        cat "$D/holes0.txt" "$D/holes1.txt" "$D/holes2.txt" "$D/holes3.txt" >"$D/holes.txt"
        bash "$S/run.sh" look ;;
esac
