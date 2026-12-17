#!/bin/bash
# Lane L1, 2026-12-11 (coordinator item 19): 1K head views of one tier of rob_plate_woman_n from its selected body
# masters (brief: <tier>/head/BRIEF.md by l1_plate_n_briefs.py). Head crop boxes (x0 y0 x1 y1) are read by hand
# from the masters, because the raised sword can enter the top band.
#     l1_plate_n_head.sh <. | tier_b | tier_c> "<front box>" "<three-quarter box>" "<left box>"
set -u
C=level_generation/creatures
R=/home/pjasicek/github/OpenYAMM
S=$R/$C/rise_of_baa/scripts
SUB=$1
case $SUB in
    .) SET=xm1055; D=$C/rob_plate_woman_n_claude/references_hd; HS=head ;;
    tier_b) SET=xm1056; D=$C/rob_plate_woman_n_claude/references_hd/tier_b; HS=tier_b/head ;;
    tier_c) SET=xm1057; D=$C/rob_plate_woman_n_claude/references_hd/tier_c; HS=tier_c/head ;;
    *) echo "unknown tier $SUB"; exit 2 ;;
esac
H=$D/head
mkdir -p $R/$H/raw
python3 $S/l1_crop.py $R/$H/raw/input_front_head.png $2 3.0 $R/$D/01_front.png > /dev/null
python3 $S/l1_crop.py $R/$H/raw/input_three_quarter_head.png $3 3.0 $R/$D/00_three_quarter.png > /dev/null
python3 $S/l1_crop.py $R/$H/raw/input_left_head.png $4 3.0 $R/$D/03_left.png > /dev/null
exec bash $S/l1_codex.sh rob_plate_woman_n_claude $HS head1 "Follow the brief in $H/BRIEF.md exactly (inputs in the order it lists; inputs 1-3 are Claude's 3x crops of the accepted body masters' heads on grey: read the face, hair and helmet from them, but deliver true transparency). Render the head at full head-set resolution with fine skin, hair and metal detail while keeping it the same woman. Write the four views (01_front, 02_back, 03_left, 04_right; 1024x1024), raw returns in $H/raw/ named head1_*, $H/generation_runs.json and $H/selected_views_review.png, and stop." \
    $H/raw/input_front_head.png $H/raw/input_three_quarter_head.png $H/raw/input_left_head.png $D/01_front.png \
    $C/rise_of_baa/native/$SET/standing_views.png
