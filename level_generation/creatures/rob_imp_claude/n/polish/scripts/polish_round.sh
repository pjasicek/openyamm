#!/usr/bin/env bash
# Texture polish round, built into the staging viewer (review/viewer_stage) while the live viewer keeps r9:
# compose final (RICH_JSON, default polish/rich.json) -> build_runtime.sh v4 -> viewer GLB -> staged manifest ->
# check_viewer -> before/after cameras -> contrast numbers.
# Usage: polish_round.sh <tag, e.g. p1> [--skip-build | --preview]
#   --preview: compose + gutter fill, then the textures swapped into the last built GLB (preview_glb.py, no Blender)
set -euo pipefail
tag=$1; skip=${2:-}
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/n
CS=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared
G=$CS/gltf_venv/bin/python
T=$n/textures
V=$n/review/viewer; ST=$n/review/viewer_stage
URL=http://127.0.0.1:8912/level_generation/creatures/rob_imp_claude/n/review/viewer_stage/
glb=$n/export/rob_imp.glb
if [[ "$skip" != "--skip-build" ]]; then
  "$G" "$n/scripts/compose_imp.py" --stage final 2>&1 | grep -v "Unexpected\|RuntimeWarning" | grep "RICH\|NORMAL\|CLASSES\|FIT\|FINAL\|MEDIANS\|HOLE\|Error\|Trace\|line"
fi
if [[ "$skip" == "--preview" ]]; then
  "$G" "$CS/gutter_fill.py" "$n/texturing/body_upload_v1.glb" "$T/imp_basecolor.png" "$T/imp_normal_1k.png" \
    "$T/imp_metal_rough_1k.png" "$T/imp_region_mask.png" --in-place | tail -1 | cut -c1-120
  "$G" "$CS/gutter_fill.py" "$n/texturing/head_upload_v1.glb" "$T/imp_head_basecolor.png" "$T/imp_head_normal_1k.png" \
    "$T/imp_head_metal_rough_1k.png" "$T/imp_head_region_mask.png" --in-place | tail -1 | cut -c1-120
  glb=$n/work/preview_$tag.glb
  "$G" "$n/polish/scripts/preview_glb.py" "$n/export/rob_imp.glb" "$glb"
elif [[ "$skip" != "--skip-build" ]]; then
  bash "$n/scripts/build_runtime.sh" v4 2>&1 | grep "ROUND\|LOD tri\|WINDING\|stretching\|inverted\|Error\|Trace\|FAILED"
fi
"$G" "$n/scripts/viewer_variants.py" "$glb" "$tag" 2>&1 | grep VIEWER
mkdir -p "$ST/feedback"
cp "$V/index.html" "$V/review.js" "$ST/"
cp "$V/feedback/user_feedback.json" "$ST/feedback/" 2>/dev/null || true
VIEWER=viewer_stage python3 "$n/scripts/make_viewer_manifest.py" "$tag" "imp_a=Imp A (dark crimson, Maestro xm1076)=$V/imp_a_$tag.glb" | cut -c1-80
node "$CS/check_viewer.mjs" "$URL" > "$n/review/check_viewer_$tag.json" 2>&1 \
  && echo "CHECK_VIEWER ok" || echo "CHECK_VIEWER FAILED"
bash "$n/polish/scripts/ba_shots.sh" viewer_stage "$n/polish/shots_$tag"
for s in q f; do python3 "$n/polish/scripts/contrast_stats.py" "$n/polish/shots_$tag/$s.png" --label "${tag}_$s"; done
