#!/usr/bin/env bash
# project.sh <set...>: all named sets at the same time -> work/repaint/proj_<set>.npz
S=$(dirname "$(readlink -f "$0")"); export TMPDIR=$S/../work/tmp OMP_NUM_THREADS=3; r=0; p=(); for s in "$@"; do "$S/../../claude_shared/gltf_venv/bin/python" "$S/project.py" "$s" > "$S/../work/logs/proj_$s.log" 2>&1 & p+=($!); done; for i in "${p[@]}"; do wait $i || r=1; done; for s in "$@"; do tail -2 "$S/../work/logs/proj_$s.log"; done; exit $r
