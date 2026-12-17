#!/usr/bin/env bash
# One texture round: compose final -> runtime build -> viewer GLB + manifest -> check_viewer -> standard shots.
# Usage: round.sh <tag, e.g. r2>
set -euo pipefail
tag=$1
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/n
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
URL=http://127.0.0.1:8912/level_generation/creatures/rob_imp_claude/n/review/viewer/
"$G" "$n/scripts/compose_imp.py" --stage final 2>&1 | grep -v "Unexpected\|RuntimeWarning" | grep "CLASSES\|FINAL\|MEDIANS\|Error\|Trace\|line"
bash "$n/scripts/build_runtime.sh" v4 2>&1 | grep "LOD tri\|WINDING\|stretching\|Error\|Trace"
"$G" "$n/scripts/viewer_variants.py" "$n/export/rob_imp.glb" "$tag" 2>&1 | grep VIEWER
python3 "$n/scripts/make_viewer_manifest.py" "$tag" "imp_a=Imp A (dark crimson, Maestro xm1076)=$n/review/viewer/imp_a_$tag.glb" | cut -c1-80
node /home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/check_viewer.mjs "$URL" > "$n/review/check_viewer_$tag.json" 2>&1 \
  && echo "CHECK_VIEWER ok" || echo "CHECK_VIEWER FAILED"
mkdir -p "$n/review/shots_$tag"
node /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m424_claude/scripts/viewer_shots.mjs "$URL" "$n/review/shots_$tag" \
  st_q:Standing:0:quarter:body st_f:Standing:0:front:body st_l:Standing:0:left:body st_b:Standing:0:back:body \
  walk_q:Walking:0.4:quarter:body fid_q:Fidget:0.6:quarter:body att_q:AttackMelee:0.45:quarter:body \
  att_l:AttackMelee:0.45:left:body rng_q:AttackRanged:0.5:quarter:body hit_q:Hit2:0.4:quarter:body \
  die_l:Death:1.0:left:body dead_q:Dead:0.5:quarter:body d2_q:Death2:1.9:quarter:body \
  head_f:Standing:0:front:head head_q:Standing:0:quarter:head head_l:Standing:0:left:head head_b:Standing:0:back:head \
  arms_q:Standing:0:quarter:arms feet_q:Standing:0:quarter:feet | tail -1
M=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_horned_demon_claude/scripts/montage.py
S=$n/review/shots_$tag
python3 "$M" "$n/review/${tag}_stand.png" "$S/st_q.png" "$S/st_f.png" "$S/st_l.png" "$S/st_b.png"
python3 "$M" "$n/review/${tag}_head.png" "$S/head_f.png" "$S/head_q.png" "$S/head_l.png" "$S/head_b.png"
python3 "$M" "$n/review/${tag}_clips1.png" "$S/walk_q.png" "$S/fid_q.png" "$S/att_q.png" "$S/att_l.png" "$S/rng_q.png"
python3 "$M" "$n/review/${tag}_clips2.png" "$S/hit_q.png" "$S/die_l.png" "$S/dead_q.png" "$S/d2_q.png" "$S/feet_q.png"
