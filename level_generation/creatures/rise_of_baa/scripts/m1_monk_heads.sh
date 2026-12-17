#!/bin/bash
# Lane M1 (2026-12-12): the monk's head-master Codex jobs (A and C) on B1's hood renders with the grafted face
# (rise_of_baa/work_l1/head_bases/rob_monk_hood/). The body masters have a black void in the hood, so the face
# reference (input 6) is Maestro's front-view head, upscaled (m1_maestro_face.py), not a body-master crop.
# Then finish with m1_heads_finish.sh monk.
set -u
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
C=level_generation/creatures
W=/home/pjasicek/github/OpenYAMM/$C/rise_of_baa/work_m1
HB=$C/rise_of_baa/work_l1/head_bases/rob_monk_hood
B=$C/rob_monk_claude/references_hd
SHAPE="B1's renders of the monk's deep cowl hood with a man's face mask recessed inside the opening (untextured grey clay; in the side and back views only the hood shows)"
COMMON="Paint the hood's outside exactly as this tier's body master paints its hood (same cloth, colours, piping), the hood's inside lining as the same cloth in deep shadow tones, and the face evenly lit (albedo, no baked hood shadow on the skin; the renderer adds the shadow): a weathered man of about forty with short dark-brown hair at the brow, a short full dark-brown beard and moustache, natural fair skin, brown eyes, calm stern expression. The face is painted on the mask's sculpted features exactly where the render has them (eyes on its eyes, nose on its nose, mouth on its mouth): do not move or enlarge them"
run() {
    local sub=$1 set=$2 label=$3 look=$4 box=$5
    local tag=$sub H=$B/head/$sub T=$B/$sub LAB=head_${sub#tier_}
    [ "$sub" = "." ] && { tag=a; H=$B/head; T=$B; LAB=head_a; }
    python3 $S/m1_head_prep.py monk "$sub" "$set" rob_monk_hood 300,0,724,400 "$label" "$SHAPE" "$COMMON; $look" || return 2
    python3 $S/m1_maestro_face.py "$set" "$box" 8 /home/pjasicek/github/OpenYAMM/$H
    local HS=head; [ "$sub" != "." ] && HS=head/$sub
    bash $S/l1_codex.sh rob_monk_claude "$HS" $LAB "Follow the brief in $H/BRIEF.md exactly. Inputs, in order: 1-4 the base head renders $HB/01_front.png, $HB/02_back.png, $HB/03_left.png, $HB/04_right.png (untextured clay: the images to edit for 01_front, 02_back, 03_left, 04_right; keep every outline pixel and every facial feature position, repaint only); 5 the tier's body master $T/01_front.png (the hood's cloth and colours; its hood opening is a black void, ignore that); 6 $H/raw/input_front_head.png (Maestro's front view of the head, upscaled: the identity of the face, beard and hood; it is framed differently, take no positions from it); 7 Maestro's $C/rise_of_baa/native/$set/standing_views.png (identity only). Make 01_front.png first, then the other three with it as the paint authority. Raw returns in $H/raw/ named ${LAB}_*. Write $H/generation_runs.json and $H/selected_views_review.png, and stop." \
        $HB/01_front.png $HB/02_back.png $HB/03_left.png $HB/04_right.png $T/01_front.png $H/raw/input_front_head.png \
        $C/rise_of_baa/native/$set/standing_views.png > "$W/monk_head_${tag}.log" 2>&1
}
run . xm1106 "A, Monk of Baa (781)" "tier A: plain dark-brown homespun hood (#4a3426 to #2e2018), no trim" 28,0,100,72 &
run tier_c xm1108 "C, Flagellant of Baa (783)" "tier C: gold-ochre hood shading to crimson at the shoulders with gold piping on the opening's edge, as the body master; over the eyes a tight white cloth blindfold band wrapped around the face mask at eye level (painted on the mask, following its surface), with a small red mark at its centre; the beard and mouth below it as above" 28,0,104,76 &
wait
echo "monk heads done"
