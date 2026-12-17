#!/usr/bin/env bash
# Lane L6: the servant's before/after hand sheet (world views front, left side, below, back) at Standing 0, Walking
# mid, Attack contact (0.583 s, the bindings' impact) and Death 0: before (pre-fix candidate viewer) over after (the
# rebuilt candidate viewer), per frame. Writes rob_servant_claude/review/gates/grip/servant_hand_before_after.png.
set -euo pipefail
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
P=$C/rob_servant_claude
W=$P/work/grip_fix
pre=$W/pre_viewer.glb
post=$P/review/viewer/rob_servant_a_candidate.glb
args=()
for fr in Standing:0 Walking:0.396 Attack:0.583 Death:0; do
    tag=${fr/:/_}
    python3 "$S/l6_grip_view.py" "$pre" L "$W/ba_pre_$tag.png" --frames "$fr" --frame world --prop-node Staff \
        --size 300 --span 0.3 --radius 0.25 --keep-sleeve --plain --centre-joint B_L_Hand
    python3 "$S/l6_grip_view.py" "$post" L "$W/ba_post_$tag.png" --frames "$fr" --frame world --prop-node Staff \
        --size 300 --span 0.3 --radius 0.25 --keep-sleeve --plain --centre-joint B_L_Hand
    args+=("BEFORE $fr (pre-fix: open hand, no finger weights)" "$W/ba_pre_$tag.png")
    args+=("AFTER $fr (finger rig, hand turned 57.7 deg, fist, sleeve kept on B_L_HandSleeve)" "$W/ba_post_$tag.png")
done
python3 "$S/l6_stack.py" "$P/review/gates/grip/servant_hand_before_after.png" "${args[@]}"
