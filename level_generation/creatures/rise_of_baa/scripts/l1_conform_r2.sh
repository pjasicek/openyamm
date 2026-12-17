#!/bin/bash
# Lane L1, 2026-12-10: re-conform the R and V views with the texture-copy fill (conform_to_base.py, second rule),
# Brute, Prophet and winged priest A. Re-runs start from raw/preconform/. Then look crops per view.
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
W1=$C/rise_of_baa/work_l1
python3 $S/conform_to_base.py --masters $C/rob_brute_goblin_claude/references_hd --base $C/mm7_m246_claude/references_hd --views 04_right.png \
    --note 04_right.png="FEATURE dropped: the front rim and spikes of the shoulder pad over the chest, and loose hair strands behind the neck"
python3 $S/conform_to_base.py --masters $C/rob_brute_goblin_claude/references_hd/tier_b --base $C/mm7_m246_claude/references_hd --views 03_left.png 04_right.png \
    --note 03_left.png="FEATURE dropped: the long hair hanging behind the back (head band piece) and the pauldron's front rim" \
    --note 04_right.png="FEATURE dropped: the pauldron's front spikes over the chest"
python3 $S/conform_to_base.py --masters $C/rob_prophet_claude/references_hd --base $C/mm7_m174_claude/references_hd --views 02_back.png --keep-above 0.188 \
    --note 02_back.png="FEATURE dropped: the outer feather tips of the mantle at the arms; robe hem edge trimmed; head band kept down to the collar top (halo attachment; the base crown rays are cut from the mesh)"
W=$C/rob_winged_priest_claude/references_hd
WB=$C/mm6_cle_claude/references_hd
python3 $S/conform_to_base.py --masters $W --base $WB --views 02_back.png --v --part-box 190,80,830,470,lowsat --part-poly "445,185;555,185;562,260;555,340;445,340;438,260:not" --keep-poly "420,120;590,120;590,342;420,342" --note 02_back.png="head kept as drawn (bald; the production lane replaces the base hair with a bald skull)"
python3 $S/conform_to_base.py --masters $W --base $WB --views 04_right.png --v --part-box 395,130,470,520,lowsat --keep-poly "462,110;640,110;640,348;462,348" --note 04_right.png="head kept as drawn (bald; the production lane replaces the base hair with a bald skull)"
python3 $S/l1_conform_view.py $W1/conform2_r.png 640 $C/rob_brute_goblin_claude/references_hd 04_right.png \
    $C/rob_brute_goblin_claude/references_hd/tier_b 03_left.png $C/rob_brute_goblin_claude/references_hd/tier_b 04_right.png \
    $C/rob_prophet_claude/references_hd 02_back.png $W 02_back.png $W 04_right.png
