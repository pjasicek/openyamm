#!/bin/bash
# Lane L1, 2026-12-11 (coordinator item 17, for L6): one tier's head masters, edits of the base head views prepared by
# l1_head17_prep.py (which also wrote the brief and the head crop). Runs all nine jobs in parallel (codex_slot.sh queues).
#     l1_head17_run.sh
set -u
C=level_generation/creatures
REPO=/home/pjasicek/github/OpenYAMM
S=$REPO/$C/rise_of_baa/scripts
one() {
    local FAM=$1 SUB=$2 SET=$3 BASE=$4
    local B=$C/rob_${FAM}_claude/references_hd HB=$C/rise_of_baa/work_l1/head_bases/$BASE H T HS LAB
    if [ "$SUB" = "." ]; then H=$B/head; T=$B; HS=head; LAB=head_a; else H=$B/head/$SUB; T=$B/$SUB; HS=head/$SUB; LAB=head_${SUB#tier_}; fi
    bash $S/l1_codex.sh rob_${FAM}_claude "$HS" $LAB "Follow the brief in $H/BRIEF.md exactly. Inputs, in order: 1-4 the base head views $HB/01_front.png, $HB/02_back.png, $HB/03_left.png, $HB/04_right.png (the images to edit for 01_front, 02_back, 03_left, 04_right: keep every outline pixel, repaint only); 5 the tier's body master $T/01_front.png and 6 $H/raw/input_front_head.png (Claude's 3x crop of its head on grey: the paint authority for the face and head); 7 Maestro's $C/rise_of_baa/native/$SET/standing_views.png (transparent PNG; identity only). Make 01_front.png first, then the other three with it as the paint authority. Raw returns in $H/raw/ named ${LAB}_*. Write $H/generation_runs.json and $H/selected_views_review.png, and stop." \
        $HB/01_front.png $HB/02_back.png $HB/03_left.png $HB/04_right.png $T/01_front.png $H/raw/input_front_head.png \
        $C/rise_of_baa/native/$SET/standing_views.png
}
one servant . xm1094 mm7_m274_claude &
one devotee . xm1019 mm6_sor1_codex &
one prophet . xm1021 mm7_m174_claude &
one recruit . xm1059 mm7_m226_claude &
one recruit tier_b xm1058 mm7_m226_claude &
one recruit tier_c xm1060 mm7_m226_claude &
one crossbowman . xm1004 mm7_m154_claude &
one crossbowman tier_b xm1005 mm7_m154_claude &
one crossbowman tier_c xm1006 mm7_m154_claude &
wait
echo "head17 codex done"
