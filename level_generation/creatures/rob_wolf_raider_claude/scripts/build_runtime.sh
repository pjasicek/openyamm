#!/usr/bin/env bash
# Runtime GLB of the Wolf Raider (install is not part of this script; after rob_horned_demon_claude build_runtime.sh):
# textured export with the clips -> prepare (normal convention) -> LODs -> shadow LODs tucked in -> winding fix
# -> winding check -> floor audit -> bone audit. One tier: no ramps. The scimitar is the separate prop GLB.
# Usage: scripts/build_runtime.sh [UV master blend, default work/rider_uv_v7b.blend]
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_wolf_raider_claude
repo=/home/pjasicek/github/OpenYAMM
G="$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python"; n=rob_wolf_raider; N=WolfRaider
BL="${1:-$here/work/rider_uv_v7b.blend}"
Q() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning" ; }
bash "$here/scripts/B.sh" export_wr.py "$BL" "$here/work/wr_body_tex.glb" | tail -1
Q "$G" "$repo/tools/prepare_actor_glb.py" "$here/work/wr_body_tex.glb" "$here/export/${n}_runtime_lod0.glb" | tail -1 | cut -c1-160
SEAM_WEIGHTS=${SEAM_WEIGHTS:-0,0.3,0.6} CAP=12 bash "$here/scripts/B.sh" build_actor_lods.py \
  "$here/export/${n}_runtime_lod0.glb" "$here/export/${n}_lods.glb" --mesh-node $N --max-influences 4 | tail -2
Q "$G" "$here/scripts/shrink_shadow_lods.py" "$here/export/${n}_lods.glb" "$here/work/${n}_shadowfix.glb" $N | tail -1 | cut -c1-160
Q "$G" "$here/scripts/fix_winding.py" "$here/work/${n}_shadowfix.glb" "$here/export/${n}.glb" | tail -1 | cut -c1-160
Q "$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$here/export/${n}.glb" | tail -1
python3 "$repo/level_generation/creatures/claude_shared/bone_length_audit.py" "$here/export/${n}.glb" | tail -2 | cut -c1-160
ls -la "$here/export/${n}.glb"
echo RUNTIME_DONE
