#!/usr/bin/env bash
# T -> R phase, lane B1: redo a family's 1K head layout after scripts/head_split.json changed (the old layout's paint
# is then void): the old split, dump, layout, raster, head AO and upload move to work/before/head_<tag>/, then
# l6_head_layout.sh makes them again and texture_quality measures the new upload (review/uv_t2r/texq_uv_head1.txt).
# Usage: t2r_b1_head_redo.sh <family> <old tag>
set -euo pipefail
f=$1; tag=$2
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
P=$C/rob_${f}_claude
tok=$(cut -d' ' -f5 "$P/work/before_t2r/lease_t2r.txt")
stem=$(python3 -c "import json; print(json.load(open('$P/texpass.json'))['targets'][0][1])")
old=$P/work/before/head_$tag
mkdir -p "$old"
for x in work/uv_head1.npz work/uv_head1_report.json work/uv_head1.log work/head_before.npz work/head1_raster1024.npz \
         textures/tp_head_ao_1k.png texturing/uv_head1_body_upload.glb "work/before_texpass/${stem}_headsplit.glb"; do
    if [ -f "$P/$x" ]; then mv "$P/$x" "$old/"; fi
done
bash "$S/l6_head_layout.sh" "$f" "$tok"
python3 "$C/uv_research_20261111/scripts/layout/glb_add_material.py" "$P/texturing/uv_head1_body_upload.glb" \
    "$P/review/uv_t2r/uv_head1_upload_mat.glb" --size 1024 > /dev/null
python3 "$C/claude_shared/texture_quality.py" "$P/review/uv_t2r/uv_head1_upload_mat.glb" \
    --json "$P/review/uv_t2r/texq_uv_head1.json" --heatmap "$P/review/uv_t2r/uv_head1" \
    | tee "$P/review/uv_t2r/texq_uv_head1.txt"
