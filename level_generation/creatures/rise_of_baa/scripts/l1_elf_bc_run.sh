#!/bin/bash
# Lane L1, 2026-12-11 (coordinator item 22): Corrupted Elf tiers B and C hood (and C cloak) masters: paint-only edits
# of L7's shell renders in rob_corrupted_elf_claude/references_hd/heads/shell_views_v4/ (brief heads/BRIEF.md by L7).
#     l1_elf_bc_run.sh prep   Maestro crops for the inputs
#     l1_elf_bc_run.sh b      tier B head + bust (8 views)
#     l1_elf_bc_run.sh c1     tier C head + bust (8 views)
#     l1_elf_bc_run.sh c2     tier C body (4 views), after c1 passed the gate (its bust is the paint authority)
set -u
C=level_generation/creatures
REPO=/home/pjasicek/github/OpenYAMM
S=$REPO/$C/rise_of_baa/scripts
P=$C/rob_corrupted_elf_claude/references_hd
H=$P/heads
V=$H/shell_views_v4
NB=$C/rise_of_baa/native/xm1050/standing_views.png
NC=$C/rise_of_baa/native/xm1051/standing_views.png
KEEP="Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha."
RULES="Every view is a PAINT-ONLY edit of its shell render: keep every outline pixel, the canvas, scale and position; paint over the flat placeholder red or green completely. The strips of cloth along the bottom edge of the head views are the capelet cut by the render: paint them as the hood cloth carrying on. Face: the same elf face as the render (and as the tier's body master), refined: clean skin, no black dot on the nose, same features and placement. Orthographic, even soft neutral light, no cast shadows, no text. 03_left: he faces IMAGE LEFT; 04_right: he faces IMAGE RIGHT. The views of a set are one object turned: the same cloth colour, fold shading and ornament scale in every view; the bust views show the same hood as the head views at a smaller scale. At most one corrective regeneration per view; before selecting, compare each draft's alpha with its render's (alpha IoU) and pick the closer draft that has the paint. $KEEP"
case $1 in
    prep)
        mkdir -p $REPO/$H/masters/b/raw $REPO/$H/masters/c/raw
        python3 $S/l1_crop.py $REPO/$H/masters/b/raw/maestro_xm1050_tops_x2.png 0 0 803 170 2.0 $REPO/$NB
        python3 $S/l1_crop.py $REPO/$H/masters/c/raw/maestro_xm1051_x2.png 0 0 865 340 2.0 $REPO/$NC
        ;;
    b)
        M=$H/masters/b
        exec bash $S/l1_codex.sh rob_corrupted_elf_claude heads/masters/b b_run1 "Follow the brief in $H/BRIEF.md exactly, section Tier B (Corrupted Marksman, xm1050), and its common rules. Inputs, in order: 1-4 $V/b/head/01_front.png, 02_back.png, 03_left.png, 04_right.png (the images to edit for $M/head/<same name>); 5-8 $V/b/bust/01_front.png, 02_back.png, 03_left.png, 04_right.png (the images to edit for $M/bust/<same name>); 9 Maestro's sheet $NB (transparent PNG, palette index 0 is background; views 0 front, 1 front three-quarter, 2 his right side, 3 rear three-quarter, 4 back); 10 its upper bodies enlarged 2x; 11 $P/tier_b/01_front.png (the tier's accepted body master: the face authority). Paint: the hood and capelet are deep crimson wool as Maestro's (mid-tone about RGB (120, 28, 30), shadows about (60, 12, 14), soft fold shading), with Maestro's scattered gold ornaments: open gold spiral rings (each about a fifth of the hood's width in the head views) and small gold dots between them, spread evenly over the hood and capelet, front and back. The hood's rim round the face opening is a darker red (the lining shows there), and inside the opening, round the face, the hood's lining is dark red in shadow: no hair, no coif pattern. Below the capelet the body stays as rendered (breastplate, mail, straps). $RULES Make head/01_front.png first and select it; then the other three head views; then the four bust views, all with exactly its cloth, ornaments and face. Raw returns in $M/raw/ named b_<set>_<view>_<n>.png; selected outputs as $M/head/<view>.png and $M/bust/<view>.png. Write $M/generation_runs.json and $M/selected_views_review.png of the eight, and stop." \
            $V/b/head/01_front.png $V/b/head/02_back.png $V/b/head/03_left.png $V/b/head/04_right.png \
            $V/b/bust/01_front.png $V/b/bust/02_back.png $V/b/bust/03_left.png $V/b/bust/04_right.png \
            $NB $M/raw/maestro_xm1050_tops_x2.png $P/tier_b/01_front.png
        ;;
    c1)
        M=$H/masters/c
        exec bash $S/l1_codex.sh rob_corrupted_elf_claude heads/masters/c c_run1 "Follow the brief in $H/BRIEF.md exactly, section Tier C (Corrupted Sharpshooter, xm1051), and its common rules. This run makes the head and bust views only (the body views come in a later run). Inputs, in order: 1-4 $V/c/head/01_front.png, 02_back.png, 03_left.png, 04_right.png (the images to edit for $M/head/<same name>); 5-8 $V/c/bust/01_front.png, 02_back.png, 03_left.png, 04_right.png (the images to edit for $M/bust/<same name>); 9 Maestro's sheet $NC (transparent PNG, palette index 0 is background; views 0 front, 1 front three-quarter, 2 his right side, 3 rear three-quarter, 4 back); 10 the sheet enlarged 2x; 11 $P/tier_c/01_front.png (the tier's accepted body master: the face authority). Paint: the hood and its shoulder cape are dark forest-green wool as Maestro's (mid-tone about RGB (30, 52, 26), shadows about (12, 22, 10), soft fold shading), darker green at the hems and front edges, and a darker lining where the inside shows at the face opening. Inside the opening, as Maestro shows, pale golden-blond hair frames the face: the dark band across the forehead and the dark pieces beside the cheeks in the render are that hair (parted at the centre, falling straight beside the cheeks); keep it inside the opening, on those pieces. Below the cape the body stays as rendered (coat, straps). $RULES Make head/01_front.png first and select it; then the other three head views; then the four bust views, all with exactly its cloth, hair and face. Raw returns in $M/raw/ named c_<set>_<view>_<n>.png; selected outputs as $M/head/<view>.png and $M/bust/<view>.png. Write $M/generation_runs.json and $M/selected_views_review.png of the eight, and stop." \
            $V/c/head/01_front.png $V/c/head/02_back.png $V/c/head/03_left.png $V/c/head/04_right.png \
            $V/c/bust/01_front.png $V/c/bust/02_back.png $V/c/bust/03_left.png $V/c/bust/04_right.png \
            $NC $M/raw/maestro_xm1051_x2.png $P/tier_c/01_front.png
        ;;
    c2)
        M=$H/masters/c
        exec bash $S/l1_codex.sh rob_corrupted_elf_claude heads/masters/c c_run2 "Follow the brief in $H/BRIEF.md exactly, section Tier C (Corrupted Sharpshooter, xm1051), the body views, and its common rules. The tier's head and bust masters passed Claude's gate and are frozen: inputs 5-8 are the bust masters, the paint authority for the hood, cape, hair and face. Inputs, in order: 1-4 $V/c/body/01_front.png, 02_back.png, 03_left.png, 04_right.png (2048x2048, the images to edit for $M/body/<same name>); 5-8 $M/bust/01_front.png, 02_back.png, 03_left.png, 04_right.png; 9 Maestro's sheet $NC (transparent PNG, palette index 0 is background; views 0 front .. 4 back); 10 the sheet enlarged 2x. Paint the hood and the long cloak (shoulders to calves) as the bust masters' dark forest-green wool: soft long vertical folds (the shell already has seven shallow folds; paint their shading to match), darker green at the hems and the front edges, a darker lining where the inside shows. On the body views ONLY the hood and cloak change: the coat, legs, boots, the bow and the quiver with its arrows (which lie over the cloak on the back) stay exactly as rendered. $RULES Raw returns in $M/raw/ named c_body_<view>_<n>.png; selected outputs as $M/body/<view>.png. Append to $M/generation_runs.json, build $M/selected_views_review_body.png of the four, and stop." \
            $V/c/body/01_front.png $V/c/body/02_back.png $V/c/body/03_left.png $V/c/body/04_right.png \
            $M/bust/01_front.png $M/bust/02_back.png $M/bust/03_left.png $M/bust/04_right.png \
            $NC $M/raw/maestro_xm1051_x2.png
        ;;
    c2b)
        # run c2 stopped: the generator returns 1254x1254 for these 2048x2048 canvases. That size is accepted; Claude
        # scales the returns to 2048, conforms them and composites the frozen bust paint over the hood and head.
        M=$H/masters/c
        exec bash $S/l1_codex.sh rob_corrupted_elf_claude heads/masters/c c_run3 "Follow the brief in $H/BRIEF.md exactly, section Tier C (Corrupted Sharpshooter, xm1051), the body views, and its common rules. Run c_run2 generated the front (raw/c_body_01_front_1.png and _2.png, keep them; the front is done) and stopped because the generator returns 1254x1254 for these 2048x2048 canvases. That size is EXPECTED and ACCEPTED for this task: save each return as it comes (1254x1254), do not resize it and do not ask about another tool; Claude scales the selected returns to 2048 and conforms them to the render. Compare alphas at 1254 (scale the render's alpha down). Generate the three remaining views only: 02_back, 03_left, 04_right. Inputs, in order: 1-3 $V/c/body/02_back.png, 03_left.png, 04_right.png (the images to edit for $M/body/<same name>); 4-6 $M/bust/02_back.png, 03_left.png, 04_right.png (frozen bust masters, the paint authority for the hood and cape); 7 $M/raw/c_body_01_front_1.png (the front already generated: match its cloak green and fold shading); 8 Maestro's sheet $NC (transparent PNG, palette index 0 is background; views 0 front .. 4 back); 9 the sheet enlarged 2x. Paint the hood and the long cloak (shoulders to calves) as the bust masters' dark forest-green wool: soft long vertical folds (the shell already has seven shallow folds; paint their shading to match), darker green at the hems and the front edges, a darker lining where the inside shows. On the body views ONLY the hood and cloak change: the coat, legs, boots, the bow and the quiver with its arrows (which lie over the cloak on the back) stay exactly as rendered. The head inside the hood is replaced by Claude from the bust masters afterwards, so do not spend a corrective on the face or hair. $RULES Raw returns in $M/raw/ named c_body_<view>_<n>.png; selected outputs as $M/body/<view>.png (still 1254x1254); also copy raw/c_body_01_front_1.png to $M/body/01_front.png. Append to $M/generation_runs.json, build $M/selected_views_review_body.png of the four, and stop." \
            $V/c/body/02_back.png $V/c/body/03_left.png $V/c/body/04_right.png \
            $M/bust/02_back.png $M/bust/03_left.png $M/bust/04_right.png \
            $M/raw/c_body_01_front_1.png $NC $M/raw/maestro_xm1051_x2.png
        ;;
    *)
        echo "usage: l1_elf_bc_run.sh prep | b | c1 | c2 | c2b"
        exit 2
        ;;
esac
