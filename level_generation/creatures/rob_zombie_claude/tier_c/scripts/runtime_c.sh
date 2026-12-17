#!/usr/bin/env bash
# Tier C runtime GLBs (0 credits) from build_c.sh's work/<tag>_lod0.glb: Rise (Death reversed, as rob_zombie's build.sh)
# -> prepare_actor_glb (normal convention) -> LOD1 by the seam-keeping collapse (lod1_seam_loop.sh) -> shadow LOD1
# tucked -> far LODs by the LOD playbook ladder (lod_repair_claude/scripts/repair.py) -> shadow feet back above the
# floor -> export/rob_plague_zombie.glb; the pickaxe props/pickaxe_<tag>.glb -> export/rob_plague_zombie_pickaxe.glb;
# winding on both. Usage: runtime_c.sh <tag>    Env: FROM=ladder starts at the ladder (reuses work/<tag>_ladder_src.glb)
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../../.." && pwd)"
tag="$1"
w="$here/work"
G="$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python"
if [[ "${FROM:-all}" != "ladder" ]]; then
  python3 "$repo/level_generation/creatures/rise_of_baa/scripts/reverse_clip.py" "$w/${tag}_lod0.glb" "$w/${tag}_rise.glb" \
    --src Death --name Rise --slow 1.1:2.15:1.8 --hold-end 0.2
  python3 "$repo/tools/prepare_actor_glb.py" "$w/${tag}_rise.glb" "$w/${tag}_runtime_lod0.glb"
  bash "$here/scripts/lod1_seam_loop.sh" "$w/${tag}_runtime_lod0.glb" "$w/${tag}_lods.glb" | grep -E "ROUND|LOD triangles" || true
  "$G" "$here/scripts/shrink_shadow_lods.py" "$w/${tag}_lods.glb" "$w/${tag}_ladder_src.glb" | tail -1 | cut -c1-200
fi
run="rob_plague_zombie_$(date +%Y%m%d_%H%M%S)"
lr="$repo/level_generation/creatures/lod_repair_claude"
(cd "$lr" && LOD_REPAIR_RUN="$run" LOD_REPAIR_PYTHON="$lr/venv/bin/python" LOD_RENDER_CULL=1 \
  "$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 16 python3 "$lr/scripts/repair.py" \
  --source "$w/${tag}_ladder_src.glb" rob_plague_zombie 2>&1 | grep RESULT) || true
step=$(python3 "$here/scripts/ladder_step.py" "$lr/work/$run/rob_plague_zombie/result.json")
echo "LADDER $run $step"
mkdir -p "$here/export"
python3 "$here/scripts/shadow_feet.py" "$lr/work/$run/rob_plague_zombie/$step.glb" "$here/export/rob_plague_zombie.glb" Zombie
cp "$here/props/pickaxe_${tag}.glb" "$here/export/rob_plague_zombie_pickaxe.glb"
for f in rob_plague_zombie rob_plague_zombie_pickaxe; do
  "$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$here/export/$f.glb" | grep WINDING
done
ls -la "$here/export/"
