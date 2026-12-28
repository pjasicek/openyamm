#!/bin/bash
set -eu
P=$2
D=$P/review/stop_a
S=$P/scripts
G=$P/export/mm7_7m452.glb
if [[ -n "${FINAL:-}" ]]; then
    D=$P/review/stop_b
    G=$P/ready/mm7_7m452.glb
fi
if [[ "$S/motion.py" -nt "$G" || "$S/shape.py" -nt "$G" ]]; then
    echo "Rebuild the GLB before rendering"
    exit 1
fi
B=(/snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python)
if [[ ${1:-} != look ]]; then
    levels="LOD0"
    if [[ -n "${FINAL:-}" ]]; then levels="LOD0 LOD1 LOD2 LOD3"; fi
    "${B[@]}" "$S/see_through.py" -- "$G" $levels > "$D/checks/holes.txt"
    grep SEE "$D/checks/holes.txt"
fi
out=$P/work/tmp
if [[ -n "${FINAL:-}" ]]; then out=$D; fi
for clip in ${LOOK_CLIPS:-Standing Walking Jog Fidget Hit Attack}; do
    "${B[@]}" "$S/look_check.py" -- "$G" "$out/look$clip.png" --clip "$clip" --turns '45,25;-45,25;45,-25;-45,-25' --size 330 > "$P/work/tmp/look.log"
    tail -4 "$P/work/tmp/look.log"
done
