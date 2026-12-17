#!/bin/bash
# Lane M2, 2026-12-12: earth elemental tier C (Magma) touch-up after review: Maestro xm1039 shows broad molten
# patches (22-31 % of the figure), ours thin seams (13-16 %). A Codex edit per view widens some seams on the chest,
# belly, thighs and back into broad patches (l1_fix_edit.sh); Claude composites the torso and thighs back,
# alpha untouched (m2_earthc_lava.py).
set -u
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
N=level_generation/creatures/rise_of_baa/native/xm1039/standing_views.png
LAVA="This is a magma elemental: dark basalt rock plates with glowing lava between them. Make the lava BROADER, like Maestro's reference (the last input), where molten rock covers about a quarter to a third of the body: on the CHEST, the BELLY, the upper THIGHS and the BACK, widen several of the thin glowing seams into BROAD MOLTEN PATCHES and wide rivers of lava (red-orange, bright yellow-orange in the hottest centres, darker red at the edges), so that some rock plates there become smaller islands of dark basalt floating in the lava. Keep the lava inside the body: no glow, sparks, haze, smoke or particles outside the figure, no light cast on the background. Do NOT change the outline, the pose or any body part. Keep the head and its glowing eyes, the arms, the fists, the lower legs and the feet exactly as they are (thin seams there are fine). Keep the dark basalt plates elsewhere."
exec bash $S/l1_fix_edit.sh rob_earth_elemental_claude tier_c lava "$N" \
    "00_three_quarter.png|$LAVA Do this view FIRST; the other four views must put the broad patches on the same body areas as this one." \
    "01_front.png|$LAVA Front view: broad molten patches on the chest, the belly and the fronts of the upper thighs, placed as in the edited 00_three_quarter." \
    "02_back.png|$LAVA Back view: broad molten patches on the upper back, along the spine, the lower back and the backs of the upper thighs, matching the edited 00_three_quarter's style." \
    "03_left.png|$LAVA Side view: broad molten patches on the chest and belly side, the flank and the upper thigh, matching the edited 00_three_quarter." \
    "04_right.png|$LAVA Side view: broad molten patches on the chest and belly side, the flank and the upper thigh, matching the edited 00_three_quarter."
