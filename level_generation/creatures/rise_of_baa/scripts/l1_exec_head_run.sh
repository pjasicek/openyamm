#!/bin/bash
# Lane L1, 2026-12-11 (L2's request, coordinator's head round): Archdevil Executioner head masters painted on L2's
# head renders (rob_executioner_claude/references_hd/head/BRIEF.md).
#     l1_exec_head_run.sh front     01_front first
#     l1_exec_head_run.sh rest      00, 03, 02, 04 with the selected front as the paint authority
set -u
C=level_generation/creatures
REPO=/home/pjasicek/github/OpenYAMM
S=$REPO/$C/rise_of_baa/scripts
P=$REPO/$C/rob_executioner_claude/references_hd
H=$P/head
I=$H/input_renders
MA=$H/raw/maestro_xm1024_heads_x4.png
KEEP="Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha."
RULES="Every view is a PAINT-ONLY edit of its input render: keep the outline, canvas, scale and position exactly (the horns, ears, hair cap, face and jaw stay where they are; the silhouette must stay within a few pixels of the input's); transparent background. Glossy crimson skin as the body masters; the scowl; the ivory ridged horns with dark tips exactly as rendered; the bust cut (the back view's empty neck opening stays transparent). Eyes: burning orange, cores about RGB (254,172,54), flames about (245,139,21): from each eye two tongues of fire lick up over the brow onto the forehead toward the hairline, brightest at the eye and fading orange-red upward, inside a clear shape with NO glow haze over the skin around it (they go into an emission map). Ears: the long pointed ears painted as skin, the same crimson as the face with a darker inner ear; no earring, no white or gold ring anywhere. Hair: the cap painted as short black hair with a raised crest along the top centre, front to back (paint inside the cap's outline, not a new silhouette). Beard: a full black goatee from the lower lip and chin joining a short trimmed beard along the jaw line up to below the ears; moustache thin or absent. Orthographic, even neutral light, no cast shadows, no text, no floor. 03_left: he faces IMAGE LEFT (his left side); 04_right: he faces IMAGE RIGHT; 00_three_quarter: turned 45 degrees toward image right. The five views are one head turned: crest, beard length and flame shapes agree (mirrored left/right). The generator may return a size other than 1024x1024: that is accepted, save it as it comes; Claude scales it and conforms the alpha to the input render. At most one corrective regeneration per view; before selecting, compare each draft's alpha with its input's (scale to compare) and pick the closer draft that has the paint. $KEEP"
case $1 in
    front)
        exec bash $S/l1_codex.sh rob_executioner_claude head run_h1 "Follow the brief in $H/BRIEF.md exactly. Make ONE image now: 01_front. Inputs, in order: 1 $I/01_front.png (the image to edit: L2's head render, front); 2 $MA (Maestro's xm1024 head enlarged 4x: front, 3/4, profile; identity only); 3 $P/01_front.png (the accepted body master: skin red and horn colour). $RULES Raw returns in $H/raw/ named h_01_front_<n>.png; the selected output as $H/01_front.png. Write $H/generation_runs.json (prompt, inputs, raw file hashes, selection and alpha IoU) and stop." \
            $I/01_front.png $MA $P/01_front.png
        ;;
    rest)
        exec bash $S/l1_codex.sh rob_executioner_claude head run_h2 "Follow the brief in $H/BRIEF.md exactly. 01_front is done and frozen: $H/01_front.png is the paint authority for the eyes and flames, ears, crest and beard. Make the four other views: 00_three_quarter, 03_left, 02_back, 04_right. Inputs, in order: 1-4 $I/00_three_quarter.png, $I/03_left.png, $I/02_back.png, $I/04_right.png (the images to edit, one each, for $H/<same name>); 5 $H/01_front.png (the frozen front master); 6 $MA (Maestro's xm1024 head enlarged 4x: front, 3/4, profile; identity only); 7 $P/00_three_quarter.png (the accepted body master's 3/4). In 02_back the face is not seen: the crest runs down the back of the head, the hair is short black, the ears' backs are crimson skin, and the beard shows only at the jaw's edges if at all. $RULES Raw returns in $H/raw/ named h_<view>_<n>.png; selected outputs as $H/<view>.png. Append to $H/generation_runs.json, build $H/selected_views_review.png of all five views in the order 01, 00, 03, 02, 04, and stop." \
            $I/00_three_quarter.png $I/03_left.png $I/02_back.png $I/04_right.png $H/01_front.png $MA \
            $P/00_three_quarter.png
        ;;
    *)
        echo "usage: l1_exec_head_run.sh front | rest"
        exit 2
        ;;
esac
