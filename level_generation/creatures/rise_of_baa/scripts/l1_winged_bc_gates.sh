#!/bin/bash
# Lane L1, 2026-12-10: gates after the winged priests B/C round-2 and round-3 fixes: alpha below 8 -> 0 (RGB zeroed), holes,
# gate sheets with the fit row (tiers B and C), the banner-crescent prop sheets, and the masters' hashes.
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
W=$C/rob_winged_priest_claude/references_hd
P=$W/prop_banner_crescent
views() { for v in 00_three_quarter 01_front 02_back 03_left 04_right; do echo "$1/$v.png"; done; }
ALL=($(views $W/tier_b) $(views $W/tier_c) $P/0*.png $P/tier_c/0*.png)
python3 $S/l1_devil_whip_grade.py "${ALL[@]}" | tail -1
python3 $S/alpha_holes.py "${ALL[@]}" | grep -v "^  " | sed "s|$W/||"
python3 $S/gate_sheet.py --masters $W/tier_b --native $C/rise_of_baa/native/xm1017/standing_views.png \
    --base $C/mm6_cle_claude/references_hd --fit \
    --title "tier B Harbinger (round 4: all views band-warped and conformed; 02 rebuilt on the base folds)" | grep "fit "
python3 $S/gate_sheet.py --masters $W/tier_c --native $C/rise_of_baa/native/xm1018/standing_views.png \
    --base $C/mm6_cle_claude/references_hd --fit \
    --title "tier C Ritualist (round 4: all views conformed, indigo; 02 rebuilt, gold mantle)" | grep "fit "
python3 $S/prop_sheet.py $P/gate_sheet.png --native $C/rise_of_baa/native/xm1017/standing_views.png \
    --masters $P/0*.png --h 520 | tail -1
python3 $S/prop_sheet.py $P/tier_c/gate_sheet.png --native $C/rise_of_baa/native/xm1018/standing_views.png \
    --masters $P/tier_c/0*.png --h 520 | tail -1
python3 $S/l1_record_masters.py $C/rob_winged_priest_claude tier_b=tier_b tier_c=tier_c \
    prop_banner_crescent_b=prop_banner_crescent prop_banner_crescent_c=prop_banner_crescent/tier_c > /dev/null
sha256sum "${ALL[@]}" | sed "s|$W/||" | cut -c1-8,65-
