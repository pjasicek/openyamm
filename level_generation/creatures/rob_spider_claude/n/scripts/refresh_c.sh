#!/usr/bin/env bash
# r5: re-ramp tiers B and C without a rebuild: compose final (writes spider_ramps_bc.json; textures unchanged) -> gutter fill
# -> patch_c_ramps.py on export/rob_spider_widow.glb -> viewer GLBs of the widow -> check_viewer -> C's shots -> sheets.
set -euo pipefail
tag=r5
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/n
CS=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared
G=$CS/gltf_venv/bin/python
T=$n/textures
URL=http://127.0.0.1:8912/level_generation/creatures/rob_spider_claude/n/review/viewer/
"$G" "$n/scripts/compose_spider.py" --stage final 2>&1 | grep "FINAL\|Error\|Trace"
"$G" "$CS/gutter_fill.py" "$n/texturing/upload_v1.glb" "$T/spider_basecolor.png" "$T/spider_c_basecolor.png" \
  "$T/spider_normal_1k.png" "$T/spider_metal_rough_1k.png" "$T/spider_region_mask.png" --in-place 2>&1 | tail -1 | cut -c1-80
python3 "$n/scripts/patch_c_ramps.py" "$n/export/rob_spider_widow.glb"
"$G" "$n/scripts/viewer_variants.py" "$n/export/rob_spider_widow.glb" "$tag" 2>&1 | grep VIEWER
python3 "$n/scripts/make_viewer_manifest.py" "$tag" \
  "spider_a=A Wolf Spider 734 (Maestro xm1202, cream and violet; rob_spider)=$n/review/viewer/spider_a_$tag.glb" \
  "spider_b=B Dread Spider 733 (xm1203, black, red mark; rob_spider_widow)=$n/review/viewer/spider_b_$tag.glb" \
  "spider_c=C Black Widow 735 (xm1204, grey combed hair; rob_spider_widow)=$n/review/viewer/spider_c_$tag.glb" | cut -c1-80
node "$CS/check_viewer.mjs" "$URL" > "$n/review/check_viewer_$tag.json" 2>&1 && echo "CHECK_VIEWER ok" || echo "CHECK_VIEWER FAILED"
for m in spider_b spider_c; do
node /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m424_claude/scripts/viewer_shots.mjs "${URL}?model=$m" "$n/review/shots_$tag/$m" \
  st_q:Standing:0:quarter:body st_f:Standing:0:front:body st_l:Standing:0:left:body st_b:Standing:0:back:body \
  head_q:Standing:0:quarter:head abd_r:Standing:0:rear:arms fang_f:Standing:0:front:shoulders \
  under:Standing:0:rear:body:0.25,0.04,-0.55:0,0.3,-0.08 far_q:Standing:0:quarter:body:1.6,1.0,2.0:0,0.3,0 \
  att_l:Attack:0.442:left:body die_l:Death:0.71:left:body dead_q:Dead:0:quarter:body run_l:Run2:0.1:left:body | tail -1
done
bash "$n/scripts/sheets.sh" "$tag" | tail -1
