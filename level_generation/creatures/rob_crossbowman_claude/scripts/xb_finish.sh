#!/usr/bin/env bash
# Crossbowman (lane L6b, "helmets + crossbow"): from the gated clip build to the candidate and its review material.
#  1. xb_hide.py (old helmet and string removed, quiver hidden on B and C), xb_compact.py, xb_padpaint.py (C's pads
#     as mail), corpse_fix.sh (audit lane F2: Death and Dead keys) -> export/rob_crossbowman.glb
#     (the previous candidate stays in work/before/rob_crossbowman_pre_xb.glb);
#  2. attachments: xb_attach.py (helmets, plates; paint from references_hd/helmets/*_basecolor.png), xb_shield.py;
#     per-tier review GLBs for the pose renders (work/l6b/view3), the parts-vs-body gate and the winding check;
#  3. the review viewer (rob_review_viewer.py with row.json's crossbow prop, xb_viewer_extra.py for the rest);
#  4. the L6 shots and vs_maestro sheets (l6_shots.sh, l6_vs_maestro.sh), check_viewer.mjs.
# Usage: xb_finish.sh <clip build glb> <lease token>
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM
P=$R/level_generation/creatures/rob_crossbowman_claude
S=$R/level_generation/creatures/rise_of_baa/scripts
IN=$1
TOK=$2
W=$P/work/l6b/build
python3 "$P/scripts/xb_hide.py" "$IN" "$W/final_hidden.glb" | tail -1
python3 "$P/scripts/xb_compact.py" "$W/final_hidden.glb" "$W/final_compact.glb"
python3 "$P/scripts/xb_padpaint.py" "$W/final_compact.glb" "$W/final_paint.glb"
# audit lane F2 (2026-12-12): Death/Dead corpse keys (shield socket, crossbow on the floor, Death above the floor)
bash "$P/scripts/corpse_fix.sh" "$W/final_paint.glb" "$P/export/rob_crossbowman.glb"
sha256sum "$P/export/rob_crossbowman.glb" | tee "$W/final_sha256.txt"
python3 "$P/scripts/xb_attach.py"
python3 "$P/scripts/xb_shield.py"
python3 "$P/scripts/xb_viewer.py" "$P/export/rob_crossbowman.glb" "$P/work/l6b/view3"
python3 "$P/scripts/xb_partgate.py" "$P/export/rob_crossbowman.glb" | tail -1 | tee "$W/partgate.txt"
python3 "$P/scripts/xb_winding.py" "$P"/export/rob_crossbowman_*.glb | tee "$W/winding.txt"
python3 "$S/rob_review_viewer.py" crossbowman | tail -2
python3 "$P/scripts/xb_viewer_extra.py"
bash "$S/l6_shots.sh" crossbowman "$TOK" abc | tail -3
bash "$S/l6_vs_maestro.sh" crossbowman a=xm1004 b=xm1005 c=xm1006
set +e
timeout 400 node "$R/level_generation/creatures/claude_shared/check_viewer.mjs" \
  http://127.0.0.1:8912/level_generation/creatures/rob_crossbowman_claude/review/viewer/ 240 \
  > "$W/check_viewer.log" 2>&1
echo "check_viewer exit $?"
echo "XB_FINISH done"
