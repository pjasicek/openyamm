#!/bin/bash
# Lane L1, 2026-12-10: after the reworked conform (elastic warp + texture copy + named Codex regions): alpha below 8
# -> 0 with RGB zeroed, hole check, gate sheets and the masters' hashes for Soldier A/B, Brute A/B, Prophet,
# winged priest A and the Plague Zombie (body and parts). Soldier (L6) and zombie (L8) progress files are not
# written (their leases cover only references_hd for this lane): their hashes are printed for the report.
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
G=$C/mm6_gua_rebuild_claude/references_hd
SO=$C/rob_soldier_claude/references_hd
BR=$C/rob_brute_goblin_claude/references_hd
PR=$C/rob_prophet_claude/references_hd
WP=$C/rob_winged_priest_claude/references_hd
Z=$C/rob_zombie_claude/references_hd
views() { for v in 00_three_quarter 01_front 02_back 03_left 04_right; do echo "$1/$v.png"; done; }
ALL=($(views $SO) $(views $SO/tier_b) $(views $BR) $(views $BR/tier_b) $(views $PR) $(views $WP) $(views $Z))
python3 $S/l1_devil_whip_grade.py "${ALL[@]}" | tail -3
python3 $S/alpha_holes.py "${ALL[@]}" | grep -v "^  " | sed "s|$C/||"
python3 $S/gate_sheet.py --masters $SO --native $C/rise_of_baa/native/xm1205/standing_views.png --base $G --fit \
    --title "tier A Recruit (round 3: 01 edit; 01/03/04 conformed with the warp)" > /dev/null
python3 $S/gate_sheet.py --masters $SO/tier_b --native $C/rise_of_baa/native/xm1206/standing_views.png --base $G --fit \
    --title "tier B Guard (round 3: 01/02/04 edits; conformed with the warp)" > /dev/null
python3 $S/l1_clean_fit_records.py brute_goblin . xm1073 > /dev/null
python3 $S/l1_clean_fit_records.py brute_goblin tier_b xm1074 > /dev/null
python3 $S/l1_clean_fit_records.py prophet . xm1021 --v-from 0.188 > /dev/null
python3 $S/gate_sheet.py --masters $WP --native $C/rise_of_baa/native/xm1016/standing_views.png \
    --base $C/mm6_cle_claude/references_hd --fit --title "tier A Apostle (02/04 body conformed; crescents in unconformed/)" > /dev/null
python3 $S/gate_sheet.py --masters $Z --native $C/rise_of_baa/native/xm1231/standing_views.png \
    --base $C/mm7_m438_claude/references_hd --fit --title "Plague Zombie body (00-04 conformed; parts in unconformed/)" > /dev/null
bash $S/l1_zombie_parts_gate.sh
python3 $S/l1_record_masters.py $C/rob_brute_goblin_claude tier_a=. tier_b=tier_b > /dev/null
python3 $S/l1_record_masters.py $C/rob_prophet_claude tier_a=. > /dev/null
python3 $S/l1_record_masters.py $C/rob_winged_priest_claude tier_a=. > /dev/null
sha256sum "${ALL[@]}" | sed "s|$C/||" | cut -c1-8,65-
