#!/bin/bash
# Lane L1: winged priest review round 1 corrections. One job per call:
#     l1_priest_round1.sh b | c | prop
set -u
C=level_generation/creatures
W=$C/rob_winged_priest_claude/references_hd
BASE=$C/mm6_cle_claude/references_hd
RUN=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/l1_codex.sh
KEEP="Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha. At most one corrective regeneration per image."
case "$1" in
b)
    exec bash $RUN rob_winged_priest_claude tier_b run2c "Follow the brief in $W/CODEX_BRIEF.md exactly. This is RUN 2c, tier B (Harbinger, xm1017), of section 'Review round 1 correction': regenerate ONLY $W/tier_b/02_back.png as an EDIT of input 1, the base Cleric's 02_back.png: keep every outline pixel of the body, cape, mantle, arms and fists; repaint only, plus the back part. One unbroken BLACK cape from the collar to the hem, the short shoulder mantle kept as in the base, NO belt visible from behind; the silver crescent, two rods and two black banners with the silver sun-ring emblems as in tier B's other views (inputs 2-4), the banners hanging on the back side of the arms so that from behind they cover the arms where they overlap (no sleeve or forearm drawn over a banner). Inputs in order: 1 base 02_back (image to edit), 2 tier B 00_three_quarter, 3 tier B 01_front, 4 tier B 04_right, 5 tier B's first 02_back (paint design only; its belt, missing mantle and arms over the banners are the faults), 6 Maestro's xm1017 standing_views.png (transparent PNG, palette index 0 is background; views 0 front .. 4 back). $KEEP Raw returns in tier_b/raw/ named run2c_*. Append to tier_b/generation_runs.json (first-selection records stay, marked superseded), rebuild tier_b/selected_views_review.png, and stop." \
        $BASE/02_back.png $W/tier_b/00_three_quarter.png $W/tier_b/01_front.png $W/tier_b/04_right.png \
        $W/tier_b/raw/selection1/02_back.png $C/rise_of_baa/native/xm1017/standing_views.png
    ;;
c)
    exec bash $RUN rob_winged_priest_claude tier_c run2c "Follow the brief in $W/CODEX_BRIEF.md exactly. This is RUN 2c, tier C (Ritualist, xm1018), of section 'Review round 1 correction'. Three images into $W/tier_c/: (a) 02_back.png as an EDIT of input 1, the base Cleric's 02_back.png: keep every outline pixel of the body, cape, mantle, arms and fists; repaint only, plus the back part: one unbroken BLUE-INDIGO cape (Maestro's colour, not reddish purple) from the collar to the hem, not split, the mantle kept, NO belt visible from behind; the gold crescent, two gold rods with tassels and two navy star banners as in tier C's other views, the banners hanging on the back side of the arms so that from behind they cover the arms where they overlap; a visible gap of background between the gold crescent and the gold collar. (b) 00_three_quarter.png and (c) 01_front.png as EDITS of the current tier C 00 and 01 (inputs 2 and 3): change ONLY one thing, open a clear visible GAP of background between the gold crescent and the gold collar (the crescent is a separate rigid part mounted on the back, not grown out of the collar); everything else unchanged. Inputs in order: 1 base 02_back, 2 tier C 00 (current), 3 tier C 01 (current), 4 tier C 04_right, 5 tier C's first 02_back (paint design only; its belt, split cape and arms over the banners are the faults), 6 Maestro's xm1018 standing_views.png (transparent PNG, palette index 0 is background; views 0 front .. 4 back). $KEEP Raw returns in tier_c/raw/ named run2c_*. Append to tier_c/generation_runs.json (first-selection records stay, marked superseded), rebuild tier_c/selected_views_review.png, and stop." \
        $BASE/02_back.png $W/tier_c/raw/selection1/00_three_quarter.png $W/tier_c/raw/selection1/01_front.png \
        $W/tier_c/04_right.png $W/tier_c/raw/selection1/02_back.png $C/rise_of_baa/native/xm1018/standing_views.png
    ;;
prop)
    exec bash $RUN rob_winged_priest_claude prop_wings propc "Follow the brief in $W/CODEX_BRIEF.md exactly. This is PROP RUN c of section 'Review round 1 correction': regenerate ONLY $W/prop_wings/00_three_quarter.png (1536 x 1024 landscape, transparent background): the crescent-wing part ALONE (no priest), the same part as inputs 1-2, turned 35-45 degrees to a front-right three-quarter view so the plates' thickness and edges clearly show; the small crescents as tall relative to the large ones as in tier A's master (input 3); four crescents and the mount plate as in input 2. Inputs in order: 1 the first prop 00 (barely turned: the fault), 2 prop 01_front, 3 tier A 00_three_quarter (the part on the priest), 4 Maestro's xm1016 standing_views.png (transparent PNG, palette index 0 is background; views 0 front .. 4 back). $KEEP Raw returns in prop_wings/raw/ named propc_*. Append to prop_wings/generation_runs.json (the first 00 record stays, marked superseded), rebuild prop_wings/selected_views_review.png, and stop." \
        $W/prop_wings/raw/selection1/00_three_quarter.png $W/prop_wings/01_front.png $W/00_three_quarter.png \
        $C/rise_of_baa/native/xm1016/standing_views.png
    ;;
esac
