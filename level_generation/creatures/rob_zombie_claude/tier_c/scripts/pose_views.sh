#!/usr/bin/env bash
# Posed static renders of a tier C GLB with the pickaxe: pose_views.sh <glb> <pickaxe glb> <clip> <time> <tag>
#   -> review/pose/<tag>_{0,315,90,270}.png and review/pose/<tag>_sheet.png (full body), <tag>_hand_sheet.png (right hand)
set -euo pipefail
C="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
glb="$1"; pick="$2"; clip="$3"; t="$4"; tag="$5"
python3 "$C/scripts/pose_static.py" "$glb" "$clip" "$t" "$C/work/pose_$tag.glb" "$pick" Sword_R
bash "$C/scripts/blend.sh" render_glb.py "$C/work/pose_$tag.glb" "$C/review/pose/$tag" -0.05 0.95 0 2.1 0,315,90,270 5 700 >/dev/null
python3 "$C/scripts/sheet.py" "$C/review/pose/${tag}_sheet.png" 4 "$C/review/pose/${tag}_0.png" "$C/review/pose/${tag}_315.png" \
  "$C/review/pose/${tag}_90.png" "$C/review/pose/${tag}_270.png"
if [[ "${HAND:-0}" == "1" ]]; then
  bash "$C/scripts/blend.sh" render_glb.py "$C/work/pose_$tag.glb" "$C/review/pose/${tag}_hand" -0.4 0.85 0.05 0.4 0,90,270 5 600 >/dev/null
  python3 "$C/scripts/sheet.py" "$C/review/pose/${tag}_hand_sheet.png" 3 "$C/review/pose/${tag}_hand_0.png" \
    "$C/review/pose/${tag}_hand_90.png" "$C/review/pose/${tag}_hand_270.png"
fi
