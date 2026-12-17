#!/bin/bash
# Lane L1 batch 2, 2026-12-10: select RUN 3 corrective drafts against the previous selections (by fitted IoU), then
# re-run the finish gate. The Prophet is fitted and measured below the head band (v window 0.16: the crown rays
# are removed from the mesh and the halo is an attachment, so the head outline differs by design).
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
python3 $S/l1_r_select_run3.py brute_goblin . 01_front 02_back 03_left 04_right
python3 $S/l1_r_finish.py brute_goblin . xm1073
python3 $S/l1_r_select_run3.py brute_goblin tier_b 03_left 04_right
python3 $S/l1_r_finish.py brute_goblin tier_b xm1074
python3 $S/l1_r_select_run3.py recruit . 01_front 02_back 03_left 04_right
python3 $S/l1_r_finish.py recruit . xm1059
python3 $S/l1_r_select_run3.py devotee . 04_right
python3 $S/l1_r_finish.py devotee . xm1019
# Prophet: restore the unfitted 01/03/04, select 02, then fit all four in the window below the head
P=$C/rob_prophet_claude/references_hd
for v in 01_front 03_left 04_right; do
    cp "$P/raw/prefit/$v.png" "$P/$v.png"
done
python3 $S/l1_r_select_run3.py prophet . 02_back --v-from 0.16
python3 $S/zero_clear_rgb.py $P/0*.png > /dev/null
python3 $S/outline_fit.py --masters $P --base $C/mm7_m174_claude/references_hd --kind v --v-from 0.16 --apply \
    --views 01_front.png 02_back.png 03_left.png 04_right.png --overlay $P/raw/outline_fit_overlay.png | grep -E "IoU|fitted"
python3 $S/gate_sheet.py --masters $P --native $C/rise_of_baa/native/xm1021/standing_views.png \
    --base $C/mm7_m174_claude/references_hd --fit --title "rob_prophet (fit below the head band, v 0.16)" > /dev/null
echo "prophet sheet $P/gate_sheet.png"
