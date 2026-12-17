#!/usr/bin/env bash
# Copy the generic texpass toolkit (mm7_m258_texpass_claude/scripts, texpass-2) into this project and stage the base.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
src=$repo/level_generation/creatures/mm7_m258_texpass_claude/scripts
p=$repo/level_generation/creatures/rob_soldier_claude
for f in apply.py bake_ao.py dump.py glb.py glb_diff.py layout_check.py lod_check.py normal_carry.py resample.py \
         texlib.py tp.py uv.py; do
    cp -p "$src/$f" "$p/scripts/$f"
done
mkdir -p "$p/work/before_texpass" "$p/texturing" "$p/textures" "$p/meshy" "$p/requests" "$p/export"
cp -p "$p/base/mm6_gua.glb" "$p/work/before_texpass/mm6_gua.glb"
ls "$p/scripts"
