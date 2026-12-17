#!/bin/bash
# Lane L1, 2026-12-11 (coordinator item 22): Corrupted Elf tier A bare head masters (Maestro xm1049), edits of the
# helmet-less base head views. Brief by L7: rob_corrupted_elf_claude/references_hd/heads/BRIEF.md. The three-quarter
# base (masters/a/base/00_three_quarter.png) is rendered by l1_elf_a_base_3q.sh with L7's renderer and framing.
#     l1_elf_a_head_run.sh prep | run1
set -u
C=level_generation/creatures
REPO=/home/pjasicek/github/OpenYAMM
S=$REPO/$C/rise_of_baa/scripts
P=$C/rob_corrupted_elf_claude/references_hd
H=$P/heads
M=$H/masters/a/head
B=$H/masters/a/base
N=$C/rise_of_baa/native/xm1049/standing_views.png
case $1 in
    prep)
        mkdir -p $REPO/$M/raw
        python3 $S/l1_crop.py $REPO/$M/raw/maestro_xm1049_heads_x3.png 0 0 815 120 3.0 $REPO/$N
        ;;
    run1)
        exec bash $S/l1_codex.sh rob_corrupted_elf_claude heads/masters/a/head run1 "Follow the brief in $H/BRIEF.md exactly, section Tier A (Corrupted Elf, xm1049, bareheaded), and its common rules. Inputs, in order: 1 $B/00_three_quarter.png (the three-quarter base view, rendered with the same renderer, centre and scale as the other four: the image to edit for 00_three_quarter.png); 2-5 $H/base_views/a/head/01_front.png, 02_back.png, 03_left.png, 04_right.png (the images to edit for 01_front.png, 02_back.png, 03_left.png (he faces IMAGE LEFT), 04_right.png (he faces IMAGE RIGHT)); 6 Maestro's sheet $N (transparent PNG, palette index 0 is background; views 0 front, 1 front three-quarter, 2 his right side, 3 rear three-quarter, 4 back): the hair and identity authority; 7 its heads enlarged 3x; 8 $P/00_three_quarter.png and 9 $P/01_front.png (the accepted body masters: the face authority, ignore their horned helmet and old hair). Every view is the same canvas, scale and position as its base: the face, eyes, nose, mouth, pointed ears, neck and the leather collar stay exactly where the base has them (repaint the face cleanly as the same face: no dark patch on the nose, no stubble remnant, no old hairline or helmet edge). Replace the base's flat-topped hair with Maestro's: long straight pale golden-blond hair parted at the centre, lying close to the skull on top (a natural round crown, not the flat top), two thin braids from the temples meeting at the back of the crown (Maestro views 3 and 4), the rest falling straight behind the ears to the shoulders, and one front lock each side falling before the shoulders. The pointed ear tips show through the hair. Above and beside the skull the hair stays within about 55 px of the base outline (1.5 cm at this scale); below the head it may run down to the shoulders on the canvas. Make 00_three_quarter.png first and select it; then make 01, 02, 03 and 04 with exactly its hair (colour, parting, braids, lengths, front locks). At most one corrective regeneration per view. Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha. Raw returns in $M/raw/ named run1_<view>_<n>.png; selected outputs as $M/00_three_quarter.png, 01_front.png, 02_back.png, 03_left.png, 04_right.png. Write $M/generation_runs.json and $M/selected_views_review.png of the five, and stop." \
            $B/00_three_quarter.png $H/base_views/a/head/01_front.png $H/base_views/a/head/02_back.png \
            $H/base_views/a/head/03_left.png $H/base_views/a/head/04_right.png $N $M/raw/maestro_xm1049_heads_x3.png \
            $P/00_three_quarter.png $P/01_front.png
        ;;
    *)
        echo "usage: l1_elf_a_head_run.sh prep | run1"
        exit 2
        ;;
esac
