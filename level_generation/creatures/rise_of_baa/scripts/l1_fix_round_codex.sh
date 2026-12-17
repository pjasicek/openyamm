#!/bin/bash
# Lane L1, 2026-12-11: the coordinator's fix queue, Codex part (one job per master folder, in parallel through the
# shared Codex slots). Script fixes (grades, conforms, warps) are in l1_fix_round_scripts.sh.
set -u
C=level_generation/creatures
R=/home/pjasicek/github/OpenYAMM
S=$R/$C/rise_of_baa/scripts
E=$S/l1_fix_edit.sh
WR=$C/rob_wolf_raider_claude/references_hd
mkdir -p $R/$WR/raw/fix_edit
python3 -c "from PIL import Image; Image.open('$R/$WR/04_right.png').transpose(Image.FLIP_LEFT_RIGHT).save('$R/$WR/raw/fix_edit/ref_04_mirrored.png')"

bash $E rob_wolf_raider_claude . fix1 "$WR/raw/fix_edit/ref_04_mirrored.png;$WR/00_three_quarter.png" \
  "03_left.png|The rider's hands are swapped against every other view. Redraw ONLY the rider's two arms and hands: his NEAR arm (his LEFT arm, nearest the camera, under the visible bronze pauldron) reaches forward and down and his LEFT HAND GRIPS THE RAISED FRONT HORN OF THE SADDLE (as in the reference, which is 04_right mirrored, and as in 00); his FAR RIGHT arm hangs straight down on the far side of his body with a loose fist beside his right thigh, mostly hidden behind his torso and leg. Same bracers, skin and pauldrons. Keep his head, torso, legs, the saddle and the whole wolf unchanged." \
  > /dev/null 2>&1 &

B=$C/mm7_m282_claude/references_hd
WS=$C/rob_water_spirit_claude/references_hd
bash $E rob_water_spirit_claude tier_c fix1 "$WS/tier_c/01_front.png;$WS/tier_b/02_back.png" \
  "02_back.png|This is the figure seen from BEHIND, but the upper back is painted with breast cups (scaled plates on the shoulder blades) and the tail's back with the violet belly herringbone of the front. Repaint the upper back as a plain back in the same blue-black scaled skin with cyan glowing veins as the rest of her body (shoulder blades and spine, no breast shapes), and the back of the tail as plain dark blue dorsal scales with cyan veins: the violet herringbone belongs only to the belly side, which is not visible from behind. Keep the head, hair fins, arms, the white sash, the outline and the tail fin unchanged." \
  > /dev/null 2>&1 &

SW=$C/rob_swordsman_claude/references_hd/tier_b
bash $E rob_swordsman_claude tier_b fix1 "$SW/01_front.png" \
  "03_left.png|The tabard's front panel on this side (his LEFT half, magenta) carries a griffin that belongs only to his RIGHT half (the white half, see the reference front view). Repaint the magenta panel as plain magenta cloth with the same weave, folds and shading, NO griffin or other emblem; keep the rear panel magenta. Keep the armour, belt and outline unchanged." \
  > /dev/null 2>&1 &

GB=$C/rob_brute_goblin_claude/references_hd/tier_b
bash $E rob_brute_goblin_claude tier_b fix1 "$GB/03_left.png;$GB/04_right.png;$GB/01_front.png" \
  "00_three_quarter.png|Make the helmet's dome solid BRONZE metal like the rest of the helmet in references 03_left and 04_right (it is painted green like skin here), and paint his small goatee black, not purple. Nothing else changes." \
  "01_front.png|Three changes, nothing else: (1) the helmet dome solid BRONZE metal as in 03_left/04_right (not green skin); (2) the small goatee black, not purple; (3) the lower legs and feet: paint the spiked brown leather boots of 03_left/04_right (laced leather boots with steel spikes on the shins) over the bare feet, inside the same outline." \
  "02_back.png|Two changes, nothing else: (1) the lower legs and feet seen from behind: the spiked brown leather boots of 03_left/04_right over the bare feet, inside the same outline; (2) the back straps: TWO leather straps crossing in an X between the shoulder blades, matching the X of the front view 01_front (here only one diagonal strap is painted)." \
  "03_left.png|The shoulder pauldron is painted brown leather with steel spikes; repaint it in the BRONZE-GOLD metal with bronze spikes of 01_front, same shape. Nothing else changes." \
  > /dev/null 2>&1 &

PW=$C/rob_plate_woman_claude/references_hd/tier_b
PB=$C/mm7_m230_claude/references_hd
bash $E rob_plate_woman_claude tier_b fix1 "$PW/02_back.png;$PB/01_front.png;$PB/03_left.png" \
  "00_three_quarter.png|The helmet's crest finial (on top of the helmet, in front of the blue plume) must be the small BLUE-STEEL EAGLE of 02_back (wings folded, beak forward), in place of the spire painted here. Keep the plume and everything else unchanged." \
  "01_front.png|The helmet's crest finial on top of the helmet must be the small BLUE-STEEL EAGLE of 02_back seen from the front (wings folded), in place of the spire painted here; it sits where the base model's eagle sits (reference base front 01_front of the mm7_m230 man). Keep the plume and everything else unchanged." \
  "03_left.png|On top of the helmet: paint the crest as the small BLUE-STEEL EAGLE of 02_back seen in profile, facing IMAGE LEFT like the figure, standing where the base model's eagle stands (reference base 03_left of the mm7_m230 man), and the blue horsehair plume behind it inside the base plume's place; no plume fur or spire pieces over the eagle. Keep everything below the helmet top unchanged." \
  "04_right.png|On top of the helmet: paint the crest as the small BLUE-STEEL EAGLE of 02_back seen in profile, facing IMAGE RIGHT like the figure (the mirror of the base 03_left eagle), and the blue horsehair plume behind it; no plume fur or spire pieces over the eagle. Keep everything below the helmet top unchanged." \
  > /dev/null 2>&1 &

RC=$C/rob_recruit_claude/references_hd
bash $E rob_recruit_claude . fix1 "$RC/04_right.png" \
  "03_left.png|A sword hilt is drawn over and behind his blond ponytail at the back of the head. Remove the hilt completely and paint the blond ponytail there as in 04_right (mirrored: here he faces image left, so the ponytail hangs at the back of the head on the image right). Nothing else changes." \
  > /dev/null 2>&1 &
bash $E rob_recruit_claude tier_c fix1 "$RC/tier_c/02_back.png" \
  "03_left.png|At the back of his head under the helmet, paint the hanging leather NECK FLAP of the helmet as in 02_back, in place of the ponytail painted there (same outline). Nothing else changes." \
  "04_right.png|At the back of his head under the helmet, paint the hanging leather NECK FLAP of the helmet as in 02_back, in place of the ponytail painted there (same outline). Nothing else changes." \
  > /dev/null 2>&1 &
wait
echo "fix round codex done"
