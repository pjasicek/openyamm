#!/usr/bin/env bash
# paint.sh [project <set ...>|merge|compose]: painted views -> texels -> work/maps, from that step on; the last pictures work/clay/tp_*.png
P=$(dirname "$(dirname "$(realpath "$0")")"); V="$P/../claude_shared/gltf_venv/bin/python -W ignore"; L=$P/work/logs; export OMP_NUM_THREADS=${T:-4}; a=${1:-project}
if [[ $a == project ]]; then shift; s=("$@"); [[ ${#s[@]} == 0 ]] && s=(face torso arms hands legs cloth bracers belt); for x in "${s[@]}"; do $V "$P/scripts/project.py" "$x" > "$L/project_$x.txt" 2>&1 & done; wait; cat "${s[@]/#/$L/project_}" 2>/dev/null; for x in "${s[@]}"; do cat "$L/project_$x.txt"; done; fi
[[ $a != compose ]] && { for w in Head Body; do $V "$P/scripts/merge.py" $w > "$L/merge_$w.txt" 2>&1 & done; wait; cat "$L/merge_Head.txt" "$L/merge_Body.txt"; }
for w in Head Body; do $V "$P/scripts/compose.py" $w > "$L/compose_$w.txt" 2>&1 & done; wait; cat "$L/compose_Head.txt" "$L/compose_Body.txt"
