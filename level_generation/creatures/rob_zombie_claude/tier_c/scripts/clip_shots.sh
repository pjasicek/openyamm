#!/usr/bin/env bash
# Shots for every clip of a tier C GLB with the pickaxe (Blender workbench, textured): three-quarter, front, side
# (pose_views.sh) per clip at a representative time, plus head and boot close-ups at Standing; one sheet per clip in
# review/shots/<clip>_sheet.png and the overview review/shots/all_clips.png.
# Usage: clip_shots.sh <glb> <pickaxe glb>
set -euo pipefail
C="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
glb="$1"; pick="$2"
mkdir -p "$C/review/shots"
shot() {   # clip time tag
  python3 "$C/scripts/pose_static.py" "$glb" "$1" "$2" "$C/work/shot_$3.glb" "$pick" Sword_R >/dev/null
  bash "$C/scripts/blend.sh" render_glb.py "$C/work/shot_$3.glb" "$C/review/shots/$3" -0.05 0.92 0 2.15 315,0,90 5 700 >/dev/null
  python3 "$C/scripts/sheet.py" "$C/review/shots/$3_sheet.png" 3 "$C/review/shots/$3_315.png" "$C/review/shots/$3_0.png" \
    "$C/review/shots/$3_90.png"
}
shot Standing 0 standing
shot Walking frac:0.25 walking_a
shot Walking frac:0.75 walking_b
shot Attack 0.95 attack_blow
shot Attack 0.55 attack_wind
shot Hit frac:0.4 hit
shot Death frac:0.5 death_mid
shot Death end death_end
shot Dead 0 dead
shot Fidget frac:0.5 fidget
shot Rise frac:0.6 rise
# close-ups at Standing
python3 "$C/scripts/pose_static.py" "$glb" Standing 0 "$C/work/shot_close.glb" "$pick" Sword_R >/dev/null
bash "$C/scripts/blend.sh" render_glb.py "$C/work/shot_close.glb" "$C/review/shots/head" -0.05 1.58 0 0.42 0,315,90,180 5 600 >/dev/null
bash "$C/scripts/blend.sh" render_glb.py "$C/work/shot_close.glb" "$C/review/shots/boot" 0.15 0.25 0.02 0.6 0,315,90,180 5 600 >/dev/null
bash "$C/scripts/blend.sh" render_glb.py "$C/work/shot_close.glb" "$C/review/shots/hand" -0.42 0.8 0.05 0.45 0,90,270 5 600 >/dev/null
python3 "$C/scripts/sheet.py" "$C/review/shots/closeups_sheet.png" 4 "$C/review/shots/head_0.png" "$C/review/shots/head_315.png" \
  "$C/review/shots/head_90.png" "$C/review/shots/head_180.png" "$C/review/shots/boot_0.png" "$C/review/shots/boot_315.png" \
  "$C/review/shots/boot_90.png" "$C/review/shots/boot_180.png"
ls "$C/review/shots/"*_sheet.png
