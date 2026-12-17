#!/bin/bash
# Lane L1, 2026-12-10: conform the R views that failed the outline gate after their one correction (coordinator
# decision 1), then rebuild their gate sheets. Feature notes from Claude's read of l1_conform_view.py sheets
# (rise_of_baa/work_l1/conform_r1.png, conform_r2.png). Re-runs start from raw/preconform/, so they repeat exactly.
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
G=$C/mm6_gua_rebuild_claude/references_hd
python3 $S/conform_to_base.py --masters $C/rob_soldier_claude/references_hd --base $G --views 01_front.png 03_left.png 04_right.png \
    --note 01_front.png="dropped: the gambeson's flared sides at the hips (drawn wider than the base tunic); no named feature" \
    --note 03_left.png="dropped: the gambeson's back edge below the belt; no named feature" \
    --note 04_right.png="dropped: the gambeson's back edge at the waist; no named feature"
python3 $S/conform_to_base.py --masters $C/rob_soldier_claude/references_hd/tier_b --base $G --views 01_front.png \
    --note 01_front.png="added: the outer edges of the sleeves and hands (filled from the sleeve stripes and skin); no feature dropped"
python3 $S/conform_to_base.py --masters $C/rob_brute_goblin_claude/references_hd --base $C/mm7_m246_claude/references_hd --views 04_right.png \
    --note 04_right.png="FEATURE dropped: the front rim and spikes of the shoulder pad over the chest, and loose hair strands behind the neck"
python3 $S/conform_to_base.py --masters $C/rob_brute_goblin_claude/references_hd/tier_b --base $C/mm7_m246_claude/references_hd --views 03_left.png 04_right.png \
    --note 03_left.png="FEATURE dropped: the long hair hanging behind the back (head band piece) and the pauldron's front rim" \
    --note 04_right.png="FEATURE dropped: the pauldron's front spikes over the chest"
python3 $S/conform_to_base.py --masters $C/rob_prophet_claude/references_hd --base $C/mm7_m174_claude/references_hd --views 02_back.png --keep-above 0.16 \
    --note 02_back.png="FEATURE dropped: the outer feather tips of the mantle at the arms; robe hem edge trimmed; head band kept (halo attachment)"
python3 $S/gate_sheet.py --masters $C/rob_soldier_claude/references_hd --native $C/rise_of_baa/native/xm1205/standing_views.png --base $G --fit --title "tier A (round 1, 01/03/04 conformed)" > /dev/null
python3 $S/gate_sheet.py --masters $C/rob_soldier_claude/references_hd/tier_b --native $C/rise_of_baa/native/xm1206/standing_views.png --base $G --fit --title "tier B (round 1, 01 conformed)" > /dev/null
python3 $S/l1_clean_fit_records.py brute_goblin . xm1073 > /dev/null
python3 $S/l1_clean_fit_records.py brute_goblin tier_b xm1074 > /dev/null
python3 $S/l1_clean_fit_records.py prophet . xm1021 --v-from 0.16 > /dev/null
echo sheets rebuilt
