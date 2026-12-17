#!/usr/bin/env bash
# Checks of the tiers B and C runtime export (run_checks.sh for export/rob_winged_priest_bc.glb): shared gates
# (gates_bc.json: the banner crescent as the prop, its rob_b copy) and the difference from the base Cleric's own run,
# motion audit against the base, texture quality, reduction UV audit, banner crescent against the floor, Socket_Back
# following the torso, banners against the floor (banner_check.py) and through the body (banner_cross.py), crescent
# clearance. Usage: scripts/run_checks_bc.sh <rev>
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_winged_priest_claude
repo=/home/pjasicek/github/OpenYAMM
if [[ ${1:-} != --in-slot ]]; then
  exec "$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 16 bash "$0" --in-slot "$@"
fi
shift
G="$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python"
F() { grep -v "Unexpected value\|frozen site\|RuntimeWarning" ; }
rev=$1
E="$here/export"
head_args=()
[[ ${CAP_C:-0} == 1 ]] && head_args=(--headdress "$E/rob_winged_priest_bc.glb")
python3 "$here/scripts/viewer_variant.py" "$E/rob_winged_priest_bc_crescent.glb" rob_b "$E/rob_winged_priest_bc_crescent_b.glb"
(cd "$repo" && level_generation/creatures/claude_shared/gates/run_gates.sh \
  level_generation/creatures/rob_winged_priest_claude/export/rob_winged_priest_bc.glb \
  --config level_generation/creatures/rob_winged_priest_claude/gates_bc.json \
  --out "level_generation/creatures/rob_winged_priest_claude/review/gates/run_$rev" > "$here/work/f3/shared_$rev.log" 2>&1 || grep -q '^GATES FAIL:' "$here/work/f3/shared_$rev.log")
sed -n 3p "$here/review/gates/run_$rev/gates.md"
python3 "$here/scripts/gates_diff2.py" "$here/review/gates/base_cleric/gates.json" "$here/review/gates/run_$rev/gates.json" \
  | grep -v "row fields"
"$G" "$here/../claude_shared/motion_audit.py" "$here/work/base/mm6_cle.glb" "$E/rob_winged_priest_bc.glb" \
  --out "$here/review/gates/motion" 2>&1 | F
python3 "$here/scripts/motion_compare.py" "$here/review/gates/motion/mm6_cle.json" \
  "$here/review/gates/motion/rob_winged_priest_bc.json"
"$G" "$here/../claude_shared/texture_quality.py" "$E/rob_winged_priest_bc.glb" 2>&1 | F
"$G" "$here/../claude_shared/reduction_uv_audit.py" "$E/rob_winged_priest_bc.glb" "$E/rob_winged_priest_bc_runtime_lod0.glb" \
  --json "$here/review/gates/reduction_uv_audit_$rev.json" 2>&1 | grep "LOD"
"$G" "$here/scripts/crescent_floor.py" "$E/rob_winged_priest_bc.glb" "$E/rob_winged_priest_bc_crescent.glb" \
  --json "$here/review/gates/crescent_floor_$rev.json" 2>&1 | F
"$G" "$here/scripts/socket_follow.py" "$E/rob_winged_priest_bc.glb" 2>&1 | F
"$G" "$here/scripts/banner_check.py" "$E/rob_winged_priest_bc.glb" --json "$here/review/gates/banner_check_$rev.json" 2>&1 | F
"$G" "$here/scripts/banner_cross.py" "$E/rob_winged_priest_bc.glb" --json "$here/review/gates/banner_cross_$rev.json" 2>&1 | F
# crescent clearance on the final file (report only: worst depth of arms and head behind the banner crescent's face)
"$G" "$here/scripts/fan_clear.py" "$E/rob_winged_priest_bc.glb" "$here/work/bc/clearance_report.glb" "$here/work/bc/contour.json" \
  "$here/work/bc/crescent_info.json" --report-only --skip none "${head_args[@]}" 2>&1 | F | cut -c1-200
cp "$here/work/bc/clearance_report.glb.fanclear.json" "$here/review/gates/crescent_clearance_$rev.json"
# graft seam (audit lane F3, 2026-12-12): open edges, covered stubs, cuff gap and stretch at both wrists, every clip
"$G" "$repo/level_generation/creatures/rise_of_baa/scripts/graft_seam_gate.py" "$E/rob_winged_priest_bc.glb" \
  --zone L_forearm:LeftForeArm,LeftHand --zone R_forearm:RightForeArm,RightHand \
  --json "$here/review/gates/graft_seam_bc_$rev.json" 2>&1 | F | tee "$here/review/gates/graft_seam_bc_$rev.txt" | grep -v "^    "
