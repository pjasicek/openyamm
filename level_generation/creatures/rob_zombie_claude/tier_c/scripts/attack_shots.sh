#!/usr/bin/env bash
# Shots of the chop Attack (wind-up 0.45 s, top of swing 0.8 s, blow 1.10 s, recovery 1.5 s) at 315/0/90 with the
# pickaxe, framed taller than clip_shots.sh so the raised pickaxe stays in view: review/shots/chop_<phase>_*.png and
# review/shots/chop_sheet.png. Usage: attack_shots.sh <glb> <pickaxe glb>
set -euo pipefail
C="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
glb="$1"; pick="$2"
for pt in windup:0.45 top:0.8 blow:1.10 recovery:1.5; do
  p=${pt%%:*}; t=${pt##*:}
  python3 "$C/scripts/pose_static.py" "$glb" Attack "$t" "$C/work/shot_chop_$p.glb" "$pick" Sword_R >/dev/null
  bash "$C/scripts/blend.sh" render_glb.py "$C/work/shot_chop_$p.glb" "$C/review/shots/chop_$p" -0.05 1.1 0 2.75 315,0,90 5 700 >/dev/null
done
s=$C/review/shots
python3 "$C/scripts/sheet.py" "$s/chop_sheet.png" 3 $s/chop_windup_315.png $s/chop_windup_0.png $s/chop_windup_90.png \
  $s/chop_top_315.png $s/chop_top_0.png $s/chop_top_90.png $s/chop_blow_315.png $s/chop_blow_0.png $s/chop_blow_90.png \
  $s/chop_recovery_315.png $s/chop_recovery_0.png $s/chop_recovery_90.png
echo "$s/chop_sheet.png"
