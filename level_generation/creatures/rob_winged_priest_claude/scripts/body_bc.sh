#!/usr/bin/env bash
# Tiers B and C body (hair kept): uv_v1 -> restore_hair (base hair and scalp back, locked UVs) -> swap_left_hand
# (open left hand, as tier A) -> export (work/body_bc_v2.glb), the Meshy upload (texturing/body_upload_bc_v2.glb)
# and the AO bake (textures/ao_body_bc_v2.png).
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_winged_priest_claude
repo=/home/pjasicek/github/OpenYAMM
T="$(cat /home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_winged_priest_claude/work/token)"
B="$repo/tools/run_creature_blender.sh --token $T"
S=level_generation/creatures/rob_winged_priest_claude/scripts
log() { grep -E "$1" "$(ls -t /tmp/openyamm-creature-blender-*.log | head -1)" || true; }
$B $S/restore_hair.py "$here/work/base/mm6_cle.glb" "$here/work/uv_v1.blend" "$here/work/uv_bc1.blend" > /dev/null 2>&1
log "WELD|MOVED|moved z|RESTORED|Error|assert"
$B $S/swap_left_hand.py "$here/work/uv_bc1.blend" "$here/work/uv_bc2.blend" "$here/review/hands_bc" > /dev/null 2>&1
log "FIT|ICP|rms|DONE|SAVED|Error|swap"
$B $S/export_body.py "$here/work/uv_bc2.blend" "$here/work/body_bc_v2.glb" > /dev/null 2>&1
log "EXPORTED|Error"
$B $S/export_upload.py "$here/work/uv_bc2.blend" "$here/texturing/body_upload_bc_v2.glb" > /dev/null 2>&1
log "UPLOAD|Error"
"$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 16 $B $S/open_and_run.py \
  "$here/work/uv_bc2.blend" "$repo/level_generation/creatures/claude_shared/bake_creature_ao.py" Body \
  "$here/textures/ao_body_bc_v2.png" 0.04 2048 > /dev/null 2>&1
ls -la "$here/work/body_bc_v2.glb" "$here/texturing/body_upload_bc_v2.glb" "$here/textures/ao_body_bc_v2.png"
