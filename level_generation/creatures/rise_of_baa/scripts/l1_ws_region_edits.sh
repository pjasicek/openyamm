#!/bin/bash
# Lane L1, 2026-12-11: Codex repaints of the conform gaps left by the water spirit's arm re-conform (l1_ws_arms.sh):
# A 04 and B 03 behind the moved arm; C 04 behind the hand and the strip under the tail (coordinator item 2).
set -u
C=level_generation/creatures
S=/home/pjasicek/github/OpenYAMM/$C/rise_of_baa/scripts
W=$C/rob_water_spirit_claude/references_hd
bash $S/l1_region_edit.sh rob_water_spirit_claude . fix1 $W/00_three_quarter.png \
  "04_right.png|where the arm used to be before it was moved forward: along the back edge of the upper arm and behind the hand resting on the hip; paint the pale sea-green scaled skin of the torso and the scaled tail side continuing the neighbouring paint (no second arm, no hand)." \
  > /dev/null 2>&1 &
bash $S/l1_region_edit.sh rob_water_spirit_claude tier_b fix1 $W/tier_b/00_three_quarter.png \
  "03_left.png|small slivers along the back edge of the arm and behind the hand on the hip; continue the blue scaled skin with its lightning veins (no second arm, no hand)." \
  > /dev/null 2>&1 &
bash $S/l1_region_edit.sh rob_water_spirit_claude tier_c fix1 $W/tier_c/03_left.png \
  "04_right.png|(1) the long strip along the UNDERSIDE of the horizontal tail: the tail's belly, painted as the continuation of the tail's lower edge just above it (dark teal-blue scales grading into the violet belly herringbone with its glowing violet centre vein, as on the underside of the tail in the reference, which is the other side view); no flat band, no straight seam along the strip; (2) the small area behind the hand on the hip: the white sash cloth and the teal scaled skin continuing the neighbours (no second hand)." \
  > /dev/null 2>&1 &
wait
echo "region edits done"
