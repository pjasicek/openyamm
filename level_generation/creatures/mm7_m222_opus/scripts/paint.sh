#!/usr/bin/env bash
# paint.sh views|project [set ...]|merge: the steps round the painted pictures on the frozen UVs (M222_FROZEN=<folder> for a trial). views: raster, bake and renders; project: painted views -> texels, then merge. Logs in work/logs/.
P=$(dirname "$(dirname "$(realpath "$0")")"); V="$P/../claude_shared/gltf_venv/bin/python -W ignore"; L=$P/work/logs; export OMP_NUM_THREADS=${T:-4} TMPDIR=$P/work/tmp; a=$1; shift
S=("$@"); [[ ${#S[@]} == 0 ]] && S=(face helmet trunk leather scabbard hands hips tassets legs)
[[ $a == views ]] && { for w in Head Body; do { $V "$P/scripts/raster.py" $w && $V "$P/scripts/bake.py" $w; } > "$L/bake_$w.txt" 2>&1 & done; wait; cat "$L/bake_Head.txt" "$L/bake_Body.txt"; $V "$P/scripts/sets.py"; $V "$P/scripts/repaint_views.py" "${S[@]}"; }
[[ $a == project ]] && { for x in "${S[@]}"; do $V "$P/scripts/project.py" "$x" > "$L/project_$x.txt" 2>&1 & done; wait; for x in "${S[@]}"; do cat "$L/project_$x.txt"; done; }
[[ $a == project || $a == merge ]] && { for w in Head Body; do $V "$P/scripts/merge.py" $w > "$L/merge_$w.txt" 2>&1 & done; wait; cat "$L/merge_Head.txt" "$L/merge_Body.txt"; }
