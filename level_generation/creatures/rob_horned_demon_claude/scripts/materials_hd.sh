#!/usr/bin/env bash
# Assemble body tiers, ORM, floor, winding and emission from the completed LOD build.
set -euo pipefail
cd "$(dirname "$(realpath "$0")")/.."
repo=$(realpath ../../..)
G=$(realpath ../claude_shared/gltf_venv/bin/python)
Q() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning" ; }
input=$1
maps=$2
dest=$3
work=$4
Q "$G" ../claude_shared/region_variants.py "$input" "$work"/hd_tiers0.glb "$maps"/hd_ramps.json | tail -1 | cut -c1-160
# per-texel metallic / roughness / specular from the class maps (gold vest and bracers: metal; skin matte; fur no specular)
Q "$G" ../claude_shared/material_classes_to_orm.py "$work"/hd_tiers0.glb "$work"/hd_tiers.glb --classes "$maps"/hd_material_classes.png \
  --head-classes textures/hd_head_material_classes.png --report "$work"/orm.json --maps-dir "$work"/orm_maps | tail -2 | cut -c1-200
Q "$G" ../claude_shared/floor/floor_fix.py "$work"/hd_tiers.glb "$work"/hd_floor.glb $(cat scripts/floor_ops.txt) --ground-death Death Dead | tail -2 | cut -c1-200
Q "$G" scripts/fix_winding.py "$work"/hd_floor.glb "$work"/hd_wound.glb | tail -1 | cut -c1-120
Q "$G" ../claude_shared/emission.py "$work"/hd_wound.glb "$dest" --material HornedDemon_ --mask textures/hd_emission_mask.png \
  --color hd_a=1.0,0.32,0.04 --color hd_b=1.0,0.06,0.03 --color hd_c=0.15,0.55,1.0 --strength ${EMIT:-0.55} --gamma 2.5 | tail -1 | cut -c1-160
Q "$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$dest" | tail -1
python3 ../claude_shared/bone_length_audit.py "$dest" | tail -2 | cut -c1-160
ls -la "$dest"
