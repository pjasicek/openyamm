#!/usr/bin/env bash
# Lane L6: L7's grip_sheet.py (coordinator's grip gate) on the wave-1 families' review-viewer GLBs (base props kept).
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
GS=$C/rob_crusader_claude/scripts/grip_sheet.py
run() {  # family tier hand finger prop
  mkdir -p $C/rob_$1_claude/review/gates/grip
  echo "== $1 $2 $5"
  timeout 1500 python3 $GS $C/rob_$1_claude/review/viewer/rob_$1_$2_candidate.glb \
      $C/rob_$1_claude/review/gates/grip/grip_sheet_$5 --hand $3 --prop $5 --finger $4 2>&1 | tail -12 | cut -c1-200
}
run servant a B_L_Hand B_L_Finger Staff
run devotee a B_R_Hand B_R_Finger B_Staff
run crossbowman b B_R_Hand B_R_Finger Bow
echo exit
