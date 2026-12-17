#!/bin/bash
# Lane L1, 2026-12-10: head turnarounds (ORCHESTRATOR.md §4.1) for the Archpriest (brief by L4) and the devil
# (brief by L1). The input head crops (3x, Claude's crops of the accepted body masters) go to head/raw/input_*.
#     l1_head_run.sh archpriest | devil
set -u
C=level_generation/creatures
R=/home/pjasicek/github/OpenYAMM
S=$R/$C/rise_of_baa/scripts
case $1 in
archpriest)
    H=$C/rob_archpriest_claude/references_hd/head
    A=$C/rob_archpriest_claude/references_hd/clean
    mkdir -p $R/$H/raw
    python3 $S/l1_crop.py $R/$H/raw/input_front_head.png 680 150 870 400 3.0 $R/$A/01_front.png > /dev/null
    python3 $S/l1_crop.py $R/$H/raw/input_three_quarter_head.png 790 110 1000 400 3.0 $R/$A/00_three_quarter.png > /dev/null
    exec bash $S/l1_codex.sh rob_archpriest_claude head head1 "Follow the brief in $H/BRIEF.md exactly. Inputs, in order: 1 $A/01_front.png, 2 $A/00_three_quarter.png, 3 Maestro's standing views, 4 Maestro's attack frames (identity only), then 5 $H/raw/input_front_head.png and 6 $H/raw/input_three_quarter_head.png: Claude's 3x crops of the masters' heads (the face is small in the body masters, so read it from these). The orchestrator notes that her face is the weakest part of the body masters: render it as a refined, finely detailed, beautiful adult face at full head-set resolution, clean symmetric features and believable skin, while keeping her identity from inputs 1, 2, 5, 6 (deep brown skin, softly glowing WHITE eyes, full lips, centre-parted voluminous wavy ash-blonde hair over both shoulders). Write the four views, raw returns in $H/raw/ named head1_*, $H/generation_runs.json and $H/selected_views_review.png, and stop." \
        $A/01_front.png $A/00_three_quarter.png $C/rise_of_baa/native/xm1003/standing_views.png \
        $C/rise_of_baa/native/xm1003/attack_front.png $H/raw/input_front_head.png $H/raw/input_three_quarter_head.png
    ;;
devil)
    H=$C/rob_devil_claude/references_hd/head
    D=$C/rob_devil_claude/references_hd
    mkdir -p $R/$H/raw
    python3 $S/l1_crop.py $R/$H/raw/input_front_head.png 290 20 740 330 3.0 $R/$D/01_front.png > /dev/null
    python3 $S/l1_crop.py $R/$H/raw/input_three_quarter_head.png 330 40 700 340 3.0 $R/$D/00_three_quarter.png > /dev/null
    python3 $S/l1_crop.py $R/$H/raw/input_left_head.png 380 40 640 340 3.0 $R/$D/03_left.png > /dev/null
    exec bash $S/l1_codex.sh rob_devil_claude head head1 "Follow the brief in $H/BRIEF.md exactly (inputs in the order it lists; inputs 1-3 are Claude's 3x crops of the accepted masters' heads on grey: read the face from them, but deliver true transparency). Render the face at full head-set resolution with fine skin, brow and teeth detail while keeping it the same devil. Write the five views, raw returns in $H/raw/ named head1_*, $H/generation_runs.json and $H/selected_views_review.png, and stop." \
        $H/raw/input_front_head.png $H/raw/input_three_quarter_head.png $H/raw/input_left_head.png $D/01_front.png \
        $C/rise_of_baa/native/xm1023/standing_views.png
    ;;
archdevil)
    # 2026-12-11: crops from l1_head_bbox.py (top 15 % of the silhouette) plus the goatee
    H=$C/rob_archdevil_claude/references_hd/head
    D=$C/rob_archdevil_claude/references_hd
    mkdir -p $R/$H/raw
    python3 $S/l1_crop.py $R/$H/raw/input_front_head.png 300 30 720 380 3.0 $R/$D/01_front.png > /dev/null
    python3 $S/l1_crop.py $R/$H/raw/input_three_quarter_head.png 300 70 680 400 3.0 $R/$D/00_three_quarter.png > /dev/null
    python3 $S/l1_crop.py $R/$H/raw/input_left_head.png 360 50 660 390 3.0 $R/$D/03_left.png > /dev/null
    exec bash $S/l1_codex.sh rob_archdevil_claude head head1 "Follow the brief in $H/BRIEF.md exactly (inputs in the order it lists; inputs 1-3 are Claude's 3x crops of the body masters' heads on grey: read the face from them, but deliver true transparency). Render the face at full head-set resolution with fine skin, brow, beard and horn-ridge detail while keeping it the same Archdevil. Write the five views, raw returns in $H/raw/ named head1_*, $H/generation_runs.json and $H/selected_views_review.png, and stop." \
        $H/raw/input_front_head.png $H/raw/input_three_quarter_head.png $H/raw/input_left_head.png $D/01_front.png \
        $C/rise_of_baa/native/xm1430/standing_views.png
    ;;
esac
