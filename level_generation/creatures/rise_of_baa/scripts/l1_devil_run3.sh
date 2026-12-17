#!/bin/bash
# Lane L1, 2026-12-10: the coordinator's one targeted run for the devil's 03_left (round 2 review FAIL on 03/04):
# claim the lease again, then one Codex edit of the current 03. 04 is made afterwards by mirroring (l1_devil_mirror.py).
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
out=$(python3 /home/pjasicek/github/OpenYAMM/tools/creature_workspace.py claim --project $C/rob_devil_claude \
    --identity engine:rob_devil --owner rob_L1 2>&1)
token=$(echo "$out" | grep -o '"token": "[^"]*"' | cut -d'"' -f4)
if [ -z "$token" ]; then
    echo "devil claim FAILED: $out"
    exit 1
fi
echo "$token" > $C/rob_devil_claude/scripts/l1_lease_token.txt
D=level_generation/creatures/rob_devil_claude/references_hd
mkdir -p $C/rob_devil_claude/references_hd/raw/round2_03
cp $C/rob_devil_claude/references_hd/03_left.png $C/rob_devil_claude/references_hd/raw/round2_03/03_left.png
cp $C/rob_devil_claude/references_hd/04_right.png $C/rob_devil_claude/references_hd/raw/round2_03/04_right.png
bash $S/l1_codex.sh rob_devil_claude . run3 "Follow the brief in $D/CODEX_BRIEF.md. This is ONE targeted corrective edit of $D/03_left.png only (round 2 review: 03 and 04 failed; 00, 01, 02 pass and are frozen). Input 1 is the current 03_left.png (a copy is kept in raw/round2_03/): EDIT it, keeping the camera (pure left profile, the devil facing IMAGE LEFT), canvas, scale, position, body, legs, feet, tail, wings if any, paint and materials exactly. Change only: (1) the FAR arm (his right arm) is hidden behind the body: no far arm or hand in front of the pelvis or anywhere in front of the torso; (2) the NEAR arm (his left) hangs down and slightly out from the shoulder as in input 3 (01_front), with the open hand seen EDGE-ON: the back of the hand facing forward (toward IMAGE LEFT), the palm toward his thigh, five spread fingers as in 00-02; (3) both horns rise from the temples out-then-up as in inputs 2-4: from this pure side view the NEAR horn is seen END-ON at the temple with its tip pointing straight up, and the FAR horn is hidden behind it (no horn lying back along the scalp, no horn pointing forward over the brow). Inputs 2, 3, 4 are the frozen 00_three_quarter.png, 01_front.png and 02_back.png (the arm, hand and horn authority); input 5 is Maestro's sheet. Use your built-in image generation, ONE draft (no corrective). Keep the image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha. Save the raw return as raw/run3_03_left.png, copy it to $D/03_left.png, append to generation_runs.json, and stop." \
    $D/03_left.png $D/00_three_quarter.png $D/01_front.png $D/02_back.png level_generation/creatures/rise_of_baa/native/xm1023/standing_views.png
