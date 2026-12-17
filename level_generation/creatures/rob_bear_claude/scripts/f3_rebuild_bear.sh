#!/usr/bin/env bash
# Audit lane F3 (2026-12-12): front wrist taper, right heel slit, armpit paint lift, then the runtime build (with F2's
# corpse fix), the gates, the graft seam gate and the review shots.
# Usage: f3_rebuild_bear.sh <rev>. Inputs stay untouched: work/uv_v1.blend (locked UV blend), work/anim_v6.blend and
# the pre-F3 base colour work/f3/bear_basecolor_pre.png (copied once from textures/ on the first run).
set -uo pipefail
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_bear_claude; repo=/home/pjasicek/github/OpenYAMM
G="$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python"
rev=$1; mkdir -p "$n/work/f3"
[[ -f "$n/work/f3/bear_basecolor_pre.png" ]] || cp "$n/textures/bear_basecolor.png" "$n/work/f3/bear_basecolor_pre.png"
[[ -f "$n/work/f3/rob_bear_pre_f3.glb" ]] || cp "$n/export/rob_bear.glb" "$n/work/f3/rob_bear_pre_f3.glb"
bash "$n/scripts/B.sh" bear_fix_f3.py "$n/work/uv_v1.blend" "$n/work/uv_f3.blend" "$n/work/f3/fix_$rev.json" || exit 1
bash "$n/scripts/B.sh" f3_dump_mesh.py "$n/work/uv_f3.blend" "$n/work/f3/uv_f3.npz" | cut -c1-120
"$G" "$n/scripts/bear_paint_f3.py" "$n/work/f3/uv_f3.npz" "$n/work/f3/bear_basecolor_pre.png" \
  "$n/textures/bear_basecolor.png" || exit 1
timeout 1700 bash "$n/scripts/build_runtime.sh" "$n/work/uv_f3.blend" "$n/work/anim_v6.blend" \
  > "$n/work/build_runtime_$rev.log" 2>&1
echo "BUILD $?"
grep -E "ROUND|LADDER|WINDING|escaping|stretching|CORPSE|corpse" "$n/work/build_runtime_$rev.log" | cut -c1-140
bash "$n/scripts/gates.sh"
"$G" "$repo/level_generation/creatures/rise_of_baa/scripts/graft_seam_gate.py" "$n/export/rob_bear.glb" \
  --zone "L_wrist:ForeArm_L,FrontPaw_L" --zone "R_wrist:ForeArm_R,FrontPaw_R" \
  --zone "L_heel:Shin_L,HindPaw_L" --zone "R_heel:Shin_R,HindPaw_R" > "$n/review/gates/graft_seam.txt" 2>&1
echo "== graft seam (F3)" >> "$n/review/gates/summary.txt"
grep -v "^    " "$n/review/gates/graft_seam.txt" | cut -c1-260 >> "$n/review/gates/summary.txt"
cp "$n/review/gates/summary.txt" "$n/review/gates/summary_$rev.txt"
sha256sum "$n/export/rob_bear.glb"
echo F3_END
