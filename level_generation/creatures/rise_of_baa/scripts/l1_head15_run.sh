#!/bin/bash
# Lane L1, 2026-12-11 (coordinator item 15, for L9): per-tier head masters as edits of each base's head views, as the
# Soldier's (l1_soldier_head_run.sh). One Codex job per tier.
#     l1_head15_run.sh outlaw|troglodyte|ancient_vampire <. | tier_b | tier_c> <maestro set>
set -u
FAM=$1
SUB=$2
SET=$3
C=level_generation/creatures
REPO=/home/pjasicek/github/OpenYAMM
S=$REPO/$C/rise_of_baa/scripts
B=$C/rob_${FAM}_claude/references_hd
case $FAM in
outlaw)
    G=$C/mm6_thf_rebuild_claude/references_head
    BF=$G/00_front.png; BB=$G/03_back.png; BL=$G/02_left.png; BR=$G/04_right.png
    BOX="370 20 660 300"; SC=3.0 ;;
troglodyte)
    G=$C/mm9_troglodyte_claude/references_head
    BF=$G/01_front_clean.png; BB=$G/03_back_clean.png; BL=$G/02_left_clean.png; BR=$G/04_right_clean.png
    BOX="300 330 730 640"; SC=2.5 ;;
ancient_vampire)
    G=$C/mm9_nosferatu_claude/references_head
    BF=$G/b_01_front_clean.png; BB=$G/b_02_back_clean.png; BL=$G/b_03_left_clean.png; BR=$G/b_04_right_clean.png
    BOX="400 0 640 250"; SC=3.0 ;;
esac
if [ "$SUB" = "." ]; then H=$B/head; T=$B; LAB=head_a; HS=head; else H=$B/head/$SUB; T=$B/$SUB; LAB=head_${SUB#tier_}; HS=head/$SUB; fi
mkdir -p $REPO/$H/raw
python3 $S/l1_crop.py $REPO/$H/raw/input_front_head.png $BOX $SC $REPO/$T/01_front.png > /dev/null
EXTRA=()
NOTE=""
if [ "$FAM" = "ancient_vampire" ]; then
    python3 $S/l1_native_frames.py $REPO/$H/raw/input_maestro_face.png 4 $REPO/$C/rise_of_baa/native/$SET/stand/${SET}sa0.png \
        $REPO/$C/rise_of_baa/native/$SET/stand/${SET}sa2.png > /dev/null
    EXTRA=($H/raw/input_maestro_face.png)
    NOTE=" 8 $H/raw/input_maestro_face.png: Maestro's front and side stand frames at 4x (nearest): the face to follow (pale gaunt skin, dark sunken eye sockets)."
fi
exec bash $S/l1_codex.sh rob_${FAM}_claude "$HS" $LAB "Follow the brief in $B/head/BRIEF.md exactly, for tier folder $H (the tier row of the brief's table for $SET). Inputs, in order: 1-4 the base head views $BF, $BB, $BL, $BR (the images to edit for 01_front, 02_back, 03_left, 04_right: keep every outline pixel, repaint only); 5 the tier's body master $T/01_front.png and 6 $H/raw/input_front_head.png (Claude's crop of its head on grey: the paint authority for the head); 7 Maestro's $C/rise_of_baa/native/$SET/standing_views.png (transparent PNG; identity and colours only).$NOTE Make 01_front.png first, then the other three with it as the paint authority. Raw returns in $H/raw/ named ${LAB}_*. Write $H/generation_runs.json and $H/selected_views_review.png, and stop." \
    $BF $BB $BL $BR $T/01_front.png $H/raw/input_front_head.png $C/rise_of_baa/native/$SET/standing_views.png "${EXTRA[@]}"
