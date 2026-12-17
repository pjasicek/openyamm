#!/usr/bin/env bash
# One spider runtime GLB (candidate; install is not part of this script):
# textured export with clips -> prepare -> LODs -> shadow fix -> tier ramps -> material classes (ORM) -> tiers
# (A plain / C own base) -> winding fix and check -> far LOD ladder (LOD2/LOD3 own unwrap) -> bone audit.
# Usage: build_runtime.sh <model> <anim tag> <ramps json>   (gutter fill of the shared textures: gutter.sh, once)
#   rob_spider        v11 spider_ramps_a.json    (A: the masters' small abdomen)
#   rob_spider_widow  w1  spider_ramps_bc.json   (B, C: big abdomen; ABD=<spec> must match the anim's)
set -euo pipefail
M=$1; ANIM=$2; RAMPS=$3
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/n
repo=/home/pjasicek/github/OpenYAMM
CS=$repo/level_generation/creatures/claude_shared
G=$CS/gltf_venv/bin/python
T=$n/textures
Q() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning" ; }
bash "$n/scripts/B.sh" export_spider.py v1 "$n/work/${M}_tex.glb" "$ANIM" | grep "ABDOMEN\|EXPORTED" | cut -c1-120
Q "$G" "$repo/tools/prepare_actor_glb.py" "$n/work/${M}_tex.glb" "$n/export/${M}_runtime_lod0.glb" | tail -1 | cut -c1-160
if [[ $M == rob_spider_widow && $ANIM == w6 ]]; then
    mv "$n/export/${M}_runtime_lod0.glb" "$n/work/${M}_w6_lod0.glb"
    "$G" "$n/scripts/tuck_waist.py" "$n/work/${M}_w6_lod0.glb" "$n/export/${M}_runtime_lod0.glb"
fi
SEAM_WEIGHTS=${SEAM_WEIGHTS:-0,0.3,0.6} CAP=12 bash "$n/scripts/B.sh" build_actor_lods.py "$n/export/${M}_runtime_lod0.glb" \
  "$n/export/${M}_lods.glb" --mesh-node Spider --max-influences 4
Q "$G" "$n/scripts/shrink_shadow_lods.py" "$n/export/${M}_lods.glb" "$n/export/${M}_lods_shadowfix.glb" Spider | tail -1 | cut -c1-160
Q "$G" "$CS/region_variants.py" "$n/export/${M}_lods_shadowfix.glb" "$n/work/${M}_tiers0.glb" "$T/$RAMPS" | tail -1 | cut -c1-160
Q "$G" "$CS/material_classes_to_orm.py" "$n/work/${M}_tiers0.glb" "$n/work/${M}_tiers1.glb" --classes "$T/spider_material_classes.png" \
  --report "$n/work/orm_$M.json" --maps-dir "$n/work/orm_maps_$M" | tail -2 | cut -c1-200
Q "$G" "$n/scripts/tier_finish.py" "$n/work/${M}_tiers1.glb" "$n/work/${M}_tiers.glb" "$T/spider_c_basecolor.png" | tail -1
Q "$G" "$n/scripts/fix_winding.py" "$n/work/${M}_tiers.glb" "$n/export/$M.glb" | tail -1 | cut -c1-120
"$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$n/export/$M.glb" 2>&1 | tail -1
bash "$n/scripts/lods_ladder.sh" "$M"
python3 "$CS/bone_length_audit.py" "$n/export/$M.glb" | tail -2 | cut -c1-160
ls -la "$n/export/$M.glb"
