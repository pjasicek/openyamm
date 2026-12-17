#!/bin/bash
# Lane L1, 2026-12-10: Soldier round-2 review corrections (reviews/round2/r1-r3.md). One targeted Codex edit per
# failing view: A 01 (sleeves to the wrist, tall boots), B 01 (fists in the base fist outline, plain skirt, clean
# helmet/hood/pauldron edges), B 02 (tall boots, plain sash band at the back), B 04 (griffin edge-on at the front,
# button row at the front edge, as 03). The current views are backed up to raw/round2/<view> first; the edits go to
# raw/round3/<view> and Claude conforms them afterwards (conform_to_base.py, texture fill).
#     l1_soldier_round3.sh a|b
set -u
C=level_generation/creatures
A=/home/pjasicek/github/OpenYAMM/$C
S=$A/rise_of_baa/scripts
G=$C/mm6_gua_rebuild_claude/references_hd
R=$C/rob_soldier_claude/references_hd
KEEP="Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha."
COMMON="Each edit keeps the canvas (1024x1536), the scale, the position and the outline of its input exactly: the figure's outline must stay inside the base master's outline (the same-named base view given as an input), repaint only. Use your built-in image generation, one edit per view and at most one corrective regeneration per view; before selecting, compare each draft's alpha with the base view (alpha IoU) and pick the closer draft that has the correction. $KEEP Write the selected results ONLY as raw/round3/<view name> in the tier folder (do not touch the selected masters 00-04 in the tier folder), raw returns as raw/run4_*, append to generation_runs.json, and stop."
case "$1" in
    a)
        mkdir -p $A/rob_soldier_claude/references_hd/raw/round2 $A/rob_soldier_claude/references_hd/raw/round3
        cp -n $A/rob_soldier_claude/references_hd/01_front.png $A/rob_soldier_claude/references_hd/raw/round2/01_front.png
        exec bash $S/l1_codex.sh rob_soldier_claude . run4_a "Follow the brief in $R/CODEX_BRIEF.md (tier A, Soldier of Baa, xm1205). Reviewers failed ONE view: 01_front.png. Input 1 is the current $R/01_front.png: EDIT it. Its forearms are bare skin and its trousers run to low shoes, while every other view (input 3 is the back view 02, input 4 the side view 03, input 5 the three-quarter 00) and Maestro (input 6, transparent PNG, palette index 0 is background; views 0 front .. 4 back) show: royal-blue sleeves with thin white pinstripes reaching the WRIST, ending in a narrow grey cuff, the fists bare; and TALL dark red-brown leather BOOTS from just below the knee down, with a turned-down cuff at the top, over the feet. Repaint the forearms as those sleeves down to the wrist (fists stay skin), and the lower legs and shoes as those boots. The boots and sleeves stay inside the outline of input 2 (the base 01_front.png): no wider boot tops or cuffs than the trouser and arm outline. Keep everything else in input 1 unchanged: helmet, hood, quilted grey gambeson, blue griffin, red sash, blue trousers with the orange stripe above the boots, hands. $COMMON" \
            "$R/01_front.png" "$G/01_front.png" "$R/02_back.png" "$R/03_left.png" "$R/00_three_quarter.png" "$C/rise_of_baa/native/xm1205/standing_views.png"
        ;;
    b)
        mkdir -p $A/rob_soldier_claude/references_hd/tier_b/raw/round2 $A/rob_soldier_claude/references_hd/tier_b/raw/round3
        for v in 01_front.png 02_back.png 04_right.png; do
            cp -n $A/rob_soldier_claude/references_hd/tier_b/$v $A/rob_soldier_claude/references_hd/tier_b/raw/round2/$v
        done
        exec bash $S/l1_codex.sh rob_soldier_claude tier_b run4_b "Follow the brief in $R/CODEX_BRIEF.md (tier B, Guard of Baa, xm1206). Reviewers failed THREE views of tier B; edit each. Inputs: 1 the current $R/tier_b/01_front.png, 2 the current $R/tier_b/02_back.png, 3 the current $R/tier_b/04_right.png, 4-6 the base masters $G/01_front.png, 02_back.png, 04_right.png (the outlines to keep), 7 the tier's 03_left.png (correct, the paint reference for the side view), 8 the tier's 00_three_quarter.png, 9 Maestro's sheet (transparent PNG, palette index 0 is background; views 0 front .. 4 back).
(a) 01_front (edit input 1): the fists are drawn about 35 px too high, and below them are flat skin-coloured blobs where the base's fists are: repaint BOTH fists as real clenched fists with knuckles filling exactly the base fist outline of input 4 (the sleeve cuff ends at the base wrist); the skirt of the tunic below the red sash is diamond-quilted: make it PLAIN royal-blue cloth like the other views; the helmet dome, the mail coif and the tops of the pauldrons have a grey haze/smear at their outer edges: paint the whole steel dome as clean polished steel to its outline, the coif as steel mail to its outline, and the pauldrons as clean steel, no haze. Keep the rest: buttons, white griffin, red sash and knot, trousers, boots.
(b) 02_back (edit input 2): the lower legs are blue trousers to low shoes: repaint them as TALL dark red-brown leather BOOTS from just below the knee down with a turned-down cuff, as in 01, 03 and 00, inside the base leg outline of input 5; the red sash has a second knot at the centre of the back: make it a PLAIN red band all round at the back (no knot, no hanging ends). Keep the rest.
(c) 04_right (edit input 3): this side view paints a full, flat, unforeshortened white griffin on the flank and has no front button row. 04 is the mirror of 03 (input 7): the chest faces IMAGE RIGHT; show the griffin only as a thin edge-on sliver at the very front of the chest (or not at all), and the row of small buttons along the front edge of the tunic, as 03 shows on its front edge; the flank is plain royal-blue cloth. Keep the rest.
$COMMON" \
            "$R/tier_b/01_front.png" "$R/tier_b/02_back.png" "$R/tier_b/04_right.png" "$G/01_front.png" "$G/02_back.png" "$G/04_right.png" "$R/tier_b/03_left.png" "$R/tier_b/00_three_quarter.png" "$C/rise_of_baa/native/xm1206/standing_views.png"
        ;;
esac
