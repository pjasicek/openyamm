#!/bin/bash
# Lane L1, 2026-12-11 (Outlaw no-cloak review r1): targeted paint fix of tier B (Cutthroat, xm1209), all five views.
#     l1_outlaw_b_fix1.sh prep   back up the current masters to raw/before_fix1/, move raw/preconform/ aside (the
#                                conform restarts from it otherwise), copy the gate sheet and Maestro's torso strip
#     l1_outlaw_b_fix1.sh run    the Codex edit (brief nocloak_b/FIX1_BRIEF.md)
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
O=$C/rob_outlaw_claude/references_hd
R=$O/nocloak_b
N=$C/rise_of_baa/native/xm1209/standing_views.png
V="00_three_quarter.png 01_front.png 02_back.png 03_left.png 04_right.png"
case $1 in
    prep)
        mkdir -p $R/raw/before_fix1 $R/review1
        if [ -e $R/raw/before_fix1/00_three_quarter.png ]; then
            echo "before_fix1 exists; not overwriting"
            exit 1
        fi
        for v in $V; do
            cp $R/$v $R/raw/before_fix1/$v
        done
        mv $R/raw/preconform $R/raw/preconform_run2
        cp $R/gate_sheet.png $R/review1/gate_sheet_before.png
        python3 $S/l1_crop.py $R/raw/maestro_xm1209_torsos_x1.7.png 0 60 929 330 1.7 $N
        ls $R/raw $R/raw/before_fix1
        ;;
    run)
        P=$R/raw/before_fix1
        exec bash $S/l1_codex.sh rob_outlaw_claude nocloak_b fix1 "Follow the brief in $R/FIX1_BRIEF.md exactly. This is a targeted EDIT of the five current tier B (Cutthroat, xm1209) masters, inputs 1-5 in the order 00_three_quarter, 01_front, 02_back, 03_left, 04_right: keep every outline pixel, canvas, scale and position; change only the skirt below the belt (all mail), the arm wrap (figure's RIGHT upper arm only: image-left arm in 00 and 01, image-right arm in 02, none in 03, kept in 04), the mail colour (dark slate grey-teal), the leggings (violet) and, mildly, the hood's embossed texture. Input 6 is Maestro's sheet (transparent PNG, palette index 0 is background; views 0 front .. 4 back; in view 0 the figure's right hand is on the IMAGE LEFT); input 7 is its upper bodies enlarged. Make 00 first, then 01-04 matching the new 00. Use your built-in image generation; one generation per view, no correctives. Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha. Raw returns in $R/raw/ named fix1_*; the selected outputs overwrite $R/<view>. Append to $R/generation_runs.json, build $R/selected_views_review.png of the five views, and stop." \
            "$P/00_three_quarter.png" "$P/01_front.png" "$P/02_back.png" "$P/03_left.png" "$P/04_right.png" "$N" \
            "$R/raw/maestro_xm1209_torsos_x1.7.png"
        ;;
    *)
        echo "usage: l1_outlaw_b_fix1.sh prep | run"
        exit 2
        ;;
esac
