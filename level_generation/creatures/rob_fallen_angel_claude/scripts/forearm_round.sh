#!/usr/bin/env bash
# Forearm fix round: deflate (tube_flush.py on body_v1 -> body_<rev>.glb), paint (forearm_paint.py on paint_fix.py's
# map with the brow guard, work/forearm/rob_fa_basecolor_fix4.png
# -> work/forearm/rob_fa_<rev>_basecolor.png, gutter-filled; metal/rough and normal copied), preview splice and the
# cover gate. Env FLUSH=tube_ring.py picks the ring reshape, RIM="<rim_paint.py args>" adds its paint pass.
# Renders: soft_compare.sh (numpy) or forearm_shots.sh (Blender, heavy slot).
# Usage: forearm_round.sh <rev> "<tube_flush args>" "<forearm_paint args>"
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fallen_angel_claude
cs=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared
G=$cs/gltf_venv/bin/python
rev=$1; flush_args=$2; paint_args=$3
w=$here/work/forearm
# shellcheck disable=SC2086
"$G" "$here/scripts/${FLUSH:-tube_flush.py}" "$here/work/body_v1.glb" "$here/work/body_$rev.glb" $flush_args 2>&1 \
  | grep -E "SIDE|inner|tube:|MOVED|Error|Trace|rim"
# shellcheck disable=SC2086
timeout 900 "$G" "$here/scripts/forearm_paint.py" "$w/rob_fa_basecolor_fix4.png" "$w/texmap.npz" \
  "$w/rob_fa_${rev}_basecolor.png" "$w/paint_${rev}_overlay.png" $paint_args 2>&1 | grep -v "Warn\|frozen"
cp "$here/textures/rob_fa_metal_rough.png" "$w/rob_fa_${rev}_metal_rough.png"
cp "$here/textures/rob_fa_normal.png" "$w/rob_fa_${rev}_normal.png"
if [ -n "${RIM:-}" ]; then
  # rings from tube_ring.py: texel map on the reshaped body, then the paint across the rings (rim_paint.py)
  "$G" "$here/scripts/tube_texmap.py" "$here/work/body_$rev.glb" "$w/rob_fa_${rev}_basecolor.png" \
    "$w/texmap_$rev.npz" "$w/texmap_${rev}_overlay.png" 2>&1 | grep -v "Warn\|frozen" | tail -2
  # shellcheck disable=SC2086
  "$G" "$here/scripts/rim_paint.py" "$w/rob_fa_${rev}_basecolor.png" "$w/texmap_$rev.npz" \
    "$w/rob_fa_${rev}_basecolor.png" --nm "$w/rob_fa_${rev}_normal.png" $RIM 2>&1 | grep -v "Warn\|frozen"
fi
for map in basecolor normal; do
  "$G" "$cs/gutter_fill.py" "$here/work/body_v1.glb" "$w/rob_fa_${rev}_$map.png" --in-place 2>&1 | grep GUTTER
done
bash "$here/scripts/preview_splice.sh" "$rev" "$w/rob_fa_$rev" "$w/preview_$rev.glb" | tail -1 | cut -c1-80
timeout 900 "$G" "$here/scripts/arm_cover_gate.py" "$w/preview_$rev.glb" --ref "$w/preview_v1.glb" 2>&1 \
  | grep -v "Warn\|frozen\|worst vertex" | tee "$w/cover_$rev.txt"
