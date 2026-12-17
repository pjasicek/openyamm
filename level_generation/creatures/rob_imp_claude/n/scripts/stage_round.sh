#!/usr/bin/env bash
# A round built into a staging viewer (review/viewer_stage) while the live viewer stays as it is: runtime build ->
# viewer GLB -> staged manifest -> check_viewer and shots on the staged page. promote_stage.sh swaps it in.
# Usage: stage_round.sh <tag>
set -euo pipefail
tag=$1
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/n
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
V=$n/review/viewer; ST=$n/review/viewer_stage
URL=http://127.0.0.1:8912/level_generation/creatures/rob_imp_claude/n/review/viewer_stage/
bash "$n/scripts/build_runtime.sh" v4 2>&1 | grep "ROUND\|LOD tri\|WINDING\|stretching\|Error\|Trace"
"$G" "$n/scripts/viewer_variants.py" "$n/export/rob_imp.glb" "$tag" 2>&1 | grep VIEWER
mkdir -p "$ST/feedback"
cp "$V/index.html" "$V/review.js" "$ST/"
cp "$V/feedback/user_feedback.json" "$ST/feedback/"
VIEWER=viewer_stage python3 "$n/scripts/make_viewer_manifest.py" "$tag" "imp_a=Imp A (dark crimson, Maestro xm1076)=$V/imp_a_$tag.glb" | cut -c1-80
node /home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/check_viewer.mjs "$URL" > "$n/review/check_viewer_$tag.json" 2>&1 \
  && echo "CHECK_VIEWER ok" || echo "CHECK_VIEWER FAILED"
S=$n/review/shots_$tag; mkdir -p "$S"
node /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m424_claude/scripts/viewer_shots.mjs "$URL" "$S" \
  fid_a:Fidget:0.8:right:arms fid_b:Fidget:0.917:right:arms fid_c:Fidget:0.917:quarter:body fid_d:Fidget:1.0:right:body \
  fid_e:Fidget:0.917:rear:body | tail -1
M=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_horned_demon_claude/scripts/montage.py
python3 "$M" "$n/review/${tag}_fidget.png" "$S/fid_a.png" "$S/fid_b.png" "$S/fid_c.png" "$S/fid_d.png" "$S/fid_e.png"
